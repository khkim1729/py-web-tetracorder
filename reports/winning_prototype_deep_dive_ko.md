# Winning Prototype 상세 해설

탐색 링크:

- [README.md로 돌아가기](../README.md)
- [README_ko.md로 돌아가기](../README_ko.md)
- [영문판 Winning Prototype 해설](winning_prototype_deep_dive.md)
- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)
- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

이 문서는 `py-tetracorder`에서 `Winning prototype`이 무엇인지, historical legacy Tetracorder와 어떤 차이가 있는지, 그리고 클릭한 픽셀의 스펙트럼이 `Winning prototype` 및 `Top library matches`와 어떻게 비교되는지를 구현 관점에서 더 자세히 설명합니다.

## 한눈에 보기

![Winning prototype comparison](assets/winning_prototype_comparison.svg)

주황색 선은 클릭한 픽셀의 실제 스펙트럼입니다.

파란색 점선은 winning prototype입니다.

중요한 점은, winning prototype이 단순한 class 이름이 아니라 현재 실행에서 내부 prototype library 안에 저장된 여러 기준 스펙트럼 중 최고 점수를 받은 하나의 구체적인 스펙트럼이라는 점입니다.

## 1. Winning prototype이 정확히 무엇인가?

`py-tetracorder`는 labelled scene pixel들로부터 내부 reference set을 만듭니다.

이 internal reference set은 class마다 평균 벡터 하나만 두는 방식이 아닙니다. 대신 각 class에 대해 실제로 샘플링된 여러 스펙트럼을 따로 저장하고, 이들을 독립적인 reference entry로 유지합니다.

실제 흐름은 다음과 같습니다.

1. 백엔드가 scene cube를 `(pixels x bands)` 형태로 펼칩니다
2. 각 class에 속한 labelled pixel을 찾습니다
3. class마다 최대 `max_train_per_class`개의 실제 스펙트럼을 샘플링합니다
4. 샘플링된 스펙트럼을 평균 반사도 순으로 정렬합니다
5. 평균 하나로 뭉개지 않고, 각각을 별도의 저장 스펙트럼으로 유지합니다
6. 장면의 모든 픽셀을 이 저장된 기준 스펙트럼 전체와 비교합니다
7. 가장 높은 blended score를 얻은 저장 스펙트럼이 `winning prototype`이 됩니다

즉 UI가 `Winning prototype`이라고 부르는 것은:

- 하나의 구체적인 저장 스펙트럼이고
- 하나의 구체적인 labelled pixel 집합에서 뽑힌 것이며
- 현재 클릭 픽셀에 대해 blended similarity가 가장 높았기 때문에 선택된 것입니다

## 2. 왜 class 평균 하나만 쓰지 않나?

한 class 내부에도 스펙트럼 변동성이 크기 때문입니다.

예를 들어 `Wheat`, `Asphalt` 같은 class 안에서도:

- 더 밝은 인스턴스와 더 어두운 인스턴스
- 주변 물질과의 혼합
- 조명 차이
- 수분 차이
- class 내부의 미세한 조성 차이

가 존재할 수 있습니다.

만약 class를 평균 곡선 하나로만 줄이면:

- reference가 지나치게 매끈해질 수 있고
- 좁은 흡수 특징이 약해질 수 있으며
- 실제 픽셀에 대해 훨씬 더 취약한 class 표현이 됩니다

class마다 여러 개의 실제 저장 스펙트럼을 유지하면:

- 국소적 shape 차이
- feature depth 차이
- 현실적인 within-class diversity

를 유지할 수 있습니다.

즉 earlier README의 `representative spectrum을 유지한다`는 표현을 더 정확히 풀면:

- 백엔드가 각 class에서 실제 스펙트럼 여러 개를 샘플링하고
- 그 각각을 독립적인 stored reference entry로 남겨 두며
- matching 시 이 entry들이 서로 경쟁하도록 한다

는 뜻입니다.

## 3. 클릭한 픽셀은 winning prototype과 어떻게 비교되나?

비교는 숫자 하나로 끝나지 않습니다.

현재 Python 파이프라인은 두 종류의 점수를 결합합니다.

1. `spectral-angle similarity`
2. `feature similarity`

최종 blended score는:

```text
blended_similarity = 0.6 * spectral_angle_similarity + 0.4 * feature_similarity
```

### 3.1 Spectral-angle similarity

이 점수는 클릭한 스펙트럼과 reference 스펙트럼의 전체적인 곡선 모양을 비교합니다.

구현 아이디어:

- 두 스펙트럼을 정규화
- cosine similarity 계산
- angle을 `[0, 1]` 범위 점수로 변환

의미:

- 높은 점수: 전체 curve shape가 전반적으로 비슷함
- 낮은 점수: 전체 스펙트럴 경향이 다름

### 3.2 Feature similarity

이 점수는 진단적 흡수 특징이 맞는지를 비교합니다.

구현 아이디어:

1. reference spectrum에서 중요한 local minimum을 찾음
2. 가장 강한 `feature window`를 선택
3. 각 window에서 continuum-style absorption depth 계산
4. 클릭한 픽셀의 depth와 reference depth를 비교
5. depth 차이를 similarity score로 변환

의미:

- 높은 점수: 클릭한 스펙트럼이 중요한 흡수 특징을 비슷한 강도로 표현함
- 낮은 점수: 전체 shape는 비슷해 보여도 핵심 diagnostic feature는 충분히 재현되지 않음

### 3.3 최종 winner 선택

모든 candidate stored spectrum은:

- 하나의 global shape score
- 하나의 diagnostic feature score
- 하나의 blended score

를 받습니다.

이 중 blended score가 가장 높은 스펙트럼이:

- spectrum panel의 `winning prototype`
- 그 픽셀의 winning class assignment source
- `Fit`, `Depth`, `FD`, `Confidence` 해석의 기준

가 됩니다.

## 4. 이것은 old legacy Tetracorder와 어떻게 다른가?

old legacy `spectroscopy-tetracorder`는 주로 다음 위에 세워져 있었습니다.

- 외부에서 준비한 spectral library
- 센서별 convolution library
- expert-system command file
- group과 case
- diagnostic / must-have feature logic

현재 Python 구현은 한 가지 큰 차이가 있습니다.

- main classifier source를 외부 convolved library file에서 직접 가져오는 대신, scene-local prototype/reference set을 labelled pixel로부터 구성합니다

즉:

- legacy Tetracorder는 external-library and rule driven
- current `py-tetracorder`는 prototype-library and score driven이며, 그 위에 rule-style filtering을 얹은 구조

따라서 현재의 winning prototype은 기본적으로 legacy `specpr` library record와 1:1 대응하는 것이 아닙니다.

### 새 `Reference source` UI 토글의 의미

현재 UI는 두 가지 사고방식을 보여 줍니다.

- `Scene-local`
  현재 Python에서 실제로 실행되는 기본 경로입니다. labelled scene pixel로 active reference set을 만들고, 그 기준 스펙트럼으로 장면 전체를 매칭합니다.
- `Legacy external`
  historical Tetracorder처럼 외부 spectral library와 sensor-convolved library를 주 reference source로 보는 해석 프레임으로 전환합니다.

중요한 제한:

- 현재 Python UI는 historical catalog, group, case, instrument-library command inventory를 노출할 수 있습니다
- 하지만 scene-wide numeric engine 자체는 여전히 기본적으로 Python vectorized matcher입니다
- 즉 legacy `specpr` convolved library vector를 장면 분류기의 주 입력으로 직접 넣는 경로는 문서화되고 UI에 드러나지만, 아직 legacy compiled path를 바이트 단위로 대체한 상태는 아닙니다

그 대신, modernized pipeline 안에서 비슷한 operational role을 수행하는 Python-native stored reference spectrum입니다.

## 5. `Top library matches`와 winning prototype의 관계

`Top library matches`는 가장 높은 점수를 받은 stored reference spectrum들의 순위 리스트입니다.

핵심 구분:

- `Top library matches`는 여러 강한 후보를 보여 줌
- `Winning prototype`은 그중 1위 후보 하나만 가리킴

예를 들어 상위 4개가:

- `#1 Wheat 1.000`
- `#2 Wheat 0.981`
- `#3 Wheat 0.980`
- `#4 Wheat 0.963`

라면:

- 네 개 모두 유효한 강한 candidate spectrum이고
- 네 개 모두 서로 다른 stored reference entry이며
- 그중 첫 번째가 blended score가 가장 높아서 winning prototype이 됩니다

## 6. 그래프는 사용자에게 무엇을 말해 주나?

UI의 spectrum graph는 다음 질문에 답합니다.

- 클릭한 픽셀이 선택된 reference와 전반적으로 가까운가?
- 어디서 두 곡선이 벌어지는가?
- 흡수 dip가 서로 맞는가?
- shape만 맞는가, 아니면 diagnostic feature도 맞는가?

그래프를 읽는 법:

- orange = measured pixel
- blue = chosen reference
- 거의 전체 구간에서 차이가 작음 = 강한 whole-spectrum agreement
- diagnostic band 부근 dip가 정렬됨 = 강한 feature agreement
- 전체는 비슷하지만 dip가 어긋남 = 대체로 높은 `Fit`, 더 약한 `Depth` 가능성

## 7. Fit, Depth, FD, Confidence

![Fit depth FD explainer](assets/fit_depth_fd_explainer.svg)

이 산출물들은 모두 클릭한 픽셀과 winning prototype의 관계에서 파생됩니다.

### Fit

`Fit`은 winning prototype에 대한 전체 스펙트럼 유사도입니다.

장면 전체에서 spectral-angle style comparison으로 얻은 per-pixel winner score라고 생각하면 됩니다.

답하는 질문:

- 전체 curve shape가 winning reference와 닮았는가?

### Depth

`Depth`는 winning prototype에 대한 diagnostic absorption similarity입니다.

reference의 strongest window들에서 feature-depth comparison으로 얻은 per-pixel winner score입니다.

답하는 질문:

- 중요한 absorption feature가 기대한 강도로 나타나는가?

### FD

`FD`는:

```text
FD = Fit * Depth
```

답하는 질문:

- 전체 모양과 핵심 feature 둘 다 강한 위치는 어디인가?

### Confidence

`Confidence`는 최종 winning blended score입니다.

```text
Confidence = 0.6 * Fit_like_component + 0.4 * Depth_like_component
```

답하는 질문:

- 두 종류 점수를 결합한 뒤 최종 winner가 얼마나 강한가?

## 8. 사용자가 실제로 읽는 순서

사용자가 한 픽셀을 클릭했다면, 해석 순서는 보통 다음이 가장 좋습니다.

1. predicted class와 GT class 읽기
2. spectrum graph에서 `Clicked pixel`과 `Winning prototype` 비교
3. `Top library matches`를 보고 1위가 나머지와 얼마나 벌어져 있는지 확인
4. `Fit`, `Depth`, `FD` 확인
5. `Confidence` 확인
6. rule interpretation과 feature window 확인
7. 혼합이 의심되면 mixture component 확인

이 순서는 사용자가:

- clean match인지
- ambiguous한지
- 2위 후보도 거의 비슷한지
- 문제의 원인이 global curve mismatch인지 feature mismatch인지

를 파악하는 데 도움이 됩니다.

## 9. 사용자가 기억해야 할 핵심

Winning prototype은:

- 저장된 reference spectrum이고
- 여러 candidate stored spectrum 중 하나이며
- blended scoring으로 선택되고
- 단순 class 이름이 아니며
- 평균 signature 하나도 아닙니다

그래서 해석에 유용합니다. 사용자는 단지 categorical label만 보는 것이 아니라, 클릭한 픽셀을 실제로 어떤 기준 스펙트럼이 설명하고 있는지 구체적으로 비교할 수 있습니다.

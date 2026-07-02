# 무라벨 장면과 외부 라이브러리 워크플로

탐색 링크:

- [README.md](../README.md)
- [README_ko.md](../README_ko.md)
- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)
- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)
- [영문판 이 문서](unlabelled_external_library_workflow.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

이 문서는 어노테이션이 없는 장면이 입력으로 들어왔을 때 old legacy `spectroscopy-tetracorder`와 현재 `py-tetracorder`가 각각 어떻게 동작하는지, historical external spectral library와 sensor-convolved library가 무엇인지, 그리고 관련 코드가 어디에 있는지를 아주 구체적으로 설명합니다.

## 한눈에 보기

![Unlabelled scene and external library workflow](assets/unlabelled_external_library_workflow.svg)

## 1. 먼저 답: 레거시 규칙집은 R 언어인가?

아닙니다.

- 현대적인 R 통계 언어가 아닙니다
- 웹 API도 아닙니다
- 대부분 RATFOR/Fortran/C와 텍스트 command file, specpr library 자산으로 이루어진 구조입니다

`spectroscopy-tetracorder/tetracorder5.27/` 아래의 `.r` 파일은 RATFOR 계열 소스입니다. 예:

- `getlibrecs.r`
- `getifeat.r`
- `getnotfeat.r`
- `readforcedisable.r`
- `wrtgcsetup.r`

즉 레거시 규칙 시스템은:

- 컴파일된 소스
- plain-text command file
- 외부 spectral library record
- convolved instrument-library record
- group/case catalog
- diagnostic / must-have / not-feature 선언

으로 조립됩니다. API 중심 구조가 아닙니다. API는 Python 포트 쪽입니다.

## 2. 입력 장면에 annotation이 없으면 어떻게 되나?

### 2.1 old legacy Tetracorder

레거시 시스템은 원래 이 상황을 처리하도록 설계되었습니다.

정상적인 사고 흐름은:

1. 외부 reference spectral library를 준비
2. 그 library를 센서의 bandpass와 wavelength grid에 맞춰 convolution
3. expert-system command file 로드
4. group/case logic과 feature constraint 정의
5. convolved library를 상대로 spectral matching 수행
6. diagnostic / must-have feature logic 적용
7. case/group/material 출력 작성

즉 old legacy는 새로운 hyperspectral cube를 분류하기 위해 scene GT label을 요구하지 않았습니다.

### 2.2 현재 `py-tetracorder`

이제는 실제로 두 가지 실행 경로가 있습니다.

#### 경로 A. `Scene-local`

이 경로는 여전히 기본 Python classifier 경로입니다. working reference set을 labelled scene pixel로부터 만들기 때문에 label이 필요합니다.

가드는 여전히 다음에 있습니다.

- [`backend/app/engine.py`](../backend/app/engine.py)

여기서는 `bundle.gt`가 없고 `reference_source`가 `legacy_external_convolved`가 아니면 다음 에러를 냅니다.

```text
This initial Python port requires ground truth for prototype construction.
```

따라서 NASA EO-1 장면이나 라벨이 없는 Pavia 계열 cube가 `scene_local_prototype` 모드로 들어오면:

- full-scene classification을 완료하지 못합니다
- 내부 prototype library를 만들 labelled support set이 없기 때문입니다

#### 경로 B. `Legacy external` + `Force unlabeled legacy execution`

이 경로가 이번에 추가된 old legacy unlabeled external-library workflow에 가장 가까운 Python 근사 경로입니다.

실행 로직은 다음 파일들에 들어 있습니다.

- [`backend/app/engine.py`](../backend/app/engine.py)
- [`backend/app/legacy_external.py`](../backend/app/legacy_external.py)

단계별로 보면:

1. run을 `unlabelled_execution`으로 표시
2. labelled prototype construction을 건너뜀
3. `MiniBatchKMeans`로 scene-wide unsupervised candidate library를 생성
4. `Legacy candidate cluster 1` 같은 임시 candidate ID를 부여
5. scene 전체를 그 unsupervised candidate에 대해 scoring
6. 사용자가 픽셀을 클릭하면 historical convolved-library list file에서 external-library entry를 다시 순위화

즉 이제는 사용자가 다음을 선택하면:

- `Reference source = Legacy external`
- `Force unlabeled legacy execution = On`

GT가 없어도 **강제 unlabeled legacy-style run**을 실제로 실행할 수 있습니다.

물론 이것이 compiled historical stack의 byte-for-byte 복제는 아닙니다. 하지만 문서만 있는 설명이 아니라 실제 실행 경로입니다.

### 2.3 새 UI의 `Reference source` 토글은 이 상황에서 무슨 뜻인가?

UI는 이제 다음 두 경로를 보여 줍니다.

- `Scene-local`
- `Legacy external`

`Scene-local`은:

- 현재 실제 실행되는 엔진 경로
- labelled support pixel 기반

`Legacy external`은:

- historical Tetracorder처럼 external spectral library와 sensor-convolved library를 authoritative reference source로 보는 해석 틀
- 그 경로에 필요한 catalog와 command inventory를 UI에서 강조

이제 `Legacy external`은 UI workflow card와 강제 unlabeled 실행 옵션도 함께 엽니다.

실제로는:

- 좌측 패널에서 historical step order를 설명하고
- run이 GT를 무시한 채 reference construction을 진행할 수 있으며
- `Pixel Analysis` 패널에 `Legacy external candidates`가 추가되고
- 그 후보들은 historical repository 안의 `s06*.list`, `s06*.list.txt`, `s06*.list.ref.txt`에서 파싱된 항목을 기준으로 정렬됩니다

다만 old compiled Tetracorder와 다른 지점은 가장 안쪽 numeric engine입니다.

- old Tetracorder는 external convolved spectral record를 직접 상대로 매칭했습니다
- 현재 Python 경로는 먼저 unsupervised scene candidate를 만든 뒤, 클릭된 픽셀을 external catalog entry로 다시 매핑합니다

즉 현재 포트는 이제 **UI 차원**, **문서 차원**, 그리고 **강제 unlabeled legacy-style 실행 차원**에서는 동작하지만, arbitrary unlabeled cube에 대해 **direct specpr spectral-vector execution path**를 갖춘 상태는 아직 아닙니다.

## 3. historical external spectral library의 예시

레거시 저장소는 강한 단서를 줍니다.

다음 setup 문서:

- `spectroscopy-tetracorder/AAAA-README-spectroscopy-setup.txt`

에서는 다음을 언급합니다.

- `library06`
- `library06.conv`
- `rlib06`

그리고 convolved-library 디렉터리:

- `spectroscopy-tetracorder/sl1/usgs/library06.conv/`

에는 USGS spectral library 계열 convolved product와 지원 파일이 들어 있습니다. 대표 항목:

| 유형 | 예시 경로 | 의미 |
| --- | --- | --- |
| 메인 library family | `sl1/usgs/library06.conv/` | USGS spectral library convolved product와 helper file |
| base spectral library reference | `AAAA-README-spectroscopy-setup.txt`의 `library06`, `rlib06` | convolution 이전에 존재해야 하는 외부 spectral library |
| specpr support file | `r1`, `r1.main`, `r1.splib06b` | library workflow에서 쓰이는 specpr record file |
| metadata / manual | `AAA.README.splib06b.txt`, `AAA.README.the.manual.specpr.way.txt` | base library와 manual specpr 조작 설명 |

핵심은:

- old system의 주 reference source는 장면 내부가 아니라 외부 material library였고
- 그 library를 센서별로 convolve 해서 사용했다는 점입니다

## 4. sensor-specific convolved library의 예시

다음 문서:

- `spectroscopy-tetracorder/sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt`

는 새 convolved instrument library를 어떻게 만드는지 직접 설명합니다. 여기에는 많은 sensor/library code가 나옵니다.

대표 예시:

| 코드 | 예시 파일 | 센서 / 의미 |
| --- | --- | --- |
| `s06av95a` | `conv.s06av95a.cmds` | AVIRIS 1995 스타일 convolved library |
| `s06a525a` | `conv.s06a525a.cmds` | AVIRIS 5 2025 스타일 |
| `s06pr01a` | `conv.s06pr01a.cmds` | PRISMA 스타일 |
| `s06crj3a` | `conv.s06crj3a.cmds` | CRISM merged V+IR 스타일 |
| `s06mm09c` | `conv.s06mm09c.cmds` | Moon Mineralogy Mapper global wavelengths |
| `s06vm07a` | `conv.s06vm07a.cmds` | Cassini VIMS |
| `s06emita` / `s06emitc` | `conv.s06emita.cmds`, `conv.s06emitc.cmds` | EMIT 스타일 |
| `s06an14a` / `s06an15a` | `conv.s06an14a.cmds`, `conv.s06an15a.cmds` | AVIRIS-NG variant |
| `s06hy07a` | `conv.s06hy07a.cmds` | HyMap 스타일 |
| `s06gn20a` / `s06gn30a` | `conv.s06gn20a.cmds`, `conv.s06gn30a.cmds` | generic bandpass library |

이것이 old legacy의 핵심 아이디어입니다.

- 외부 library를 raw 그대로 쓰는 것이 아니라
- 센서의 wavelength/bandpass에 맞춘 convolved library를 사용한다

## 5. old legacy stack은 무라벨 cube를 어떻게 처리하나?

다음은 레거시 파일 구조와 코드 코멘트로부터 재구성한 practical flow입니다.

### 5.1 Catalog와 command entry point

중요한 legacy 파일:

- `tetracorder5.27/group.names.txt`
- `tetracorder5.27/readforcedisable.r`
- `tetracorder5.27/getlibrecs.r`
- `tetracorder5.27/getifeat.r`
- `tetracorder5.27/getnotfeat.r`
- `tetracorder5.27/wrtgcsetup.r`
- `tetracorder5.27/wrtspcrdrout.r`
- `tetracorder5.27/wrtcrdrout.r`

역할 요약:

| 파일 | 역할 |
| --- | --- |
| `group.names.txt` | legacy group / case 이름 선언 |
| `readforcedisable.r` | group/case 강제 disable 읽기 |
| `getlibrecs.r` | command workflow에서 library-record 정의 읽기 |
| `getifeat.r` | 일반 diagnostic feature 정의 파싱 |
| `getnotfeat.r` | `NOT` feature와 제약 조건 파싱 |
| `wrtgcsetup.r` | group/case setup 요약 출력 |
| `wrtspcrdrout.r` / `wrtcrdrout.r` | spectrum/cube workflow용 diagnostic output 작성 |

### 5.2 Group과 case 처리

Legacy group/case 이름은:

- [`spectroscopy-tetracorder/tetracorder5.27/group.names.txt`](../../spectroscopy-tetracorder/tetracorder5.27/group.names.txt)

에 있습니다.

현재 Python parser는:

- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) 34-47행
- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) 52-84행
- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) 88-130행

에서 이 catalog를 읽습니다.

레거시 compiled workflow는 추가로:

- [`spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r`](../../spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r)

에서 group/case enable/disable mask를 읽습니다.

### 5.3 Library record 정의

Legacy library-record setup은:

- [`spectroscopy-tetracorder/tetracorder5.27/getlibrecs.r`](../../spectroscopy-tetracorder/tetracorder5.27/getlibrecs.r)

에서 처리됩니다.

여기서 어떤 library data file을 쓸지, alternate library entry를 어떻게 다룰지 등이 설정됩니다.

### 5.4 Diagnostic / must-have / optional / weak feature

가장 직접적인 증거는:

- [`spectroscopy-tetracorder/tetracorder5.27/getifeat.r`](../../spectroscopy-tetracorder/tetracorder5.27/getifeat.r)

에 있습니다.

이 파일은 명시적으로 다음을 다룹니다.

- diagnostic feature
- must-be-present diagnostic feature
- optional feature
- weak feature

그리고 이후 개별 feature enable/disable logic까지 포함합니다.

`NOT` feature logic은:

- [`spectroscopy-tetracorder/tetracorder5.27/getnotfeat.r`](../../spectroscopy-tetracorder/tetracorder5.27/getnotfeat.r)

에 분리되어 있습니다.

즉 old legacy는 단순히:

- 타깃 feature가 있는가?

만 보는 것이 아니라:

- 모순되는 feature가 있는가?
- must-have feature가 빠졌는가?
- 잘못된 보조 feature 때문에 candidate를 억제해야 하는가?

까지 물었습니다.

## 6. 현재 Python stack은 같은 아이디어를 어떻게 처리하나?

### 6.1 Scene-wide scene-local prototype 경로

현재 메인 scene pipeline:

- [`backend/app/engine.py`](../backend/app/engine.py) 146-282행

중요 단계:

| 파일 / 행 | 동작 |
| --- | --- |
| `engine.py` 155-166 | cube 로드, scene flatten, GT 읽기, labelled set 추출 |
| `engine.py` 167-180 | `legacy` vs `modern_eval` split 동작 결정 |
| `engine.py` 182-188 | labelled pixel로 prototype library 생성 |
| `engine.py` 191-199 | disabled group/case filtering 적용 |
| `engine.py` 200-203 | 모든 픽셀을 scoring하고 winner 선택 |
| `engine.py` 248-253 | confidence, fit/depth/fd 산출물 기록 |
| `engine.py` 264-279 | metadata와 run manifest 기록 |

핵심 numeric classifier는:

- `_prototype_library()` in `engine.py` 57-78행
- `_score_pixels()` in `engine.py` 81-101행

알고리즘적으로는:

1. labelled pixel에서 stored reference spectrum 샘플링
2. 모든 픽셀을 모든 stored reference spectrum과 비교
3. 전체 스펙트럼 shape agreement 계산
4. diagnostic feature-depth agreement 계산
5. 둘을 blend
6. 최고 점수 선택

### 6.2 Pixel-level library search 경로

픽셀 수준 해석은 더 확장됩니다.

- [`backend/app/advanced.py`](../backend/app/advanced.py) 99-140행
- [`backend/app/library.py`](../backend/app/library.py) 52-79행
- [`backend/app/library.py`](../backend/app/library.py) 86-110행
- [`backend/app/rules.py`](../backend/app/rules.py) 21-56행
- [`backend/app/unmixing.py`](../backend/app/unmixing.py)

순서는:

1. `advanced_pixel_analysis()`가 searchable reference library 생성
2. `search_library()`가 blended similarity로 top match ranking
3. `evaluate_rules()`가 disabled group/case를 이유와 함께 reject 보고
4. `unmix_spectrum()`이 NNLS mixture analysis 수행

### 6.3 `Fit`, `Depth`, `FD`, `Confidence`는 어떻게 계산되나?

현재 Python 구현은:

- [`backend/app/spectral.py`](../backend/app/spectral.py) 16-71행
- [`backend/app/advanced.py`](../backend/app/advanced.py) 71-96행

을 사용합니다.

해석:

| 산출물 | 현재 Python 의미 |
| --- | --- |
| `Fit` | winning prototype에 대한 spectral-angle similarity |
| `Depth` | winning prototype에 대한 continuum-style feature-depth similarity |
| `FD` | `Fit * Depth` |
| `Confidence` | 현재 `0.6 * fit + 0.4 * feature_similarity` 형태의 winning blended score |

legacy system은 훨씬 richer한 compiled feature logic과 external convolved record를 사용했지만, 개념적으로 이 네 장은 브라우저에서 보는 다음의 Python analogue입니다.

- global agreement
- diagnostic feature agreement
- joint confidence
- scene-wide match quality

## 7. 현재 UI의 `legacy_external_convolved`는 무슨 뜻인가?

사용자가 run을 historical external-library lens로 해석하겠다는 뜻입니다.

현재 이 선택은 다음에 영향을 줍니다.

- UI wording
- run metadata
- parsed legacy catalog의 가시성
- documentation pathway와 user guidance

현재 이 선택이 아직 의미하지 않는 것은:

- backend가 binary `specpr` convolved spectral vector를 직접 읽어 와서 main scene classifier에 그대로 넣는 것

즉 arbitrary unlabeled scene을 historical sense로 완전히 실행하려면 이 연결 고리가 추가로 필요합니다.

## 8. 왜 unlabeled EO-1이나 unlabeled Pavia가 어려운가?

현재 기본 classifier는 다음을 가정하기 때문입니다.

- labelled support pixel이 존재한다
- 그 label로 active reference library를 만들 수 있다

label이 없으면:

- scene-local prototype construction source가 없고
- `modern_eval`의 train/test split source도 없으며
- scene 자체만으로 class name을 붙일 수 없습니다

바로 그래서 historical external convolved-library workflow가 중요합니다. 그 구조가 원래 이 문제를 풀기 위해 존재했기 때문입니다.

## 9. 오늘 기준 사용자 가이드

오늘 기준으로 unlabeled cube를 다루려면:

1. UI를 `Legacy external` 관점으로 전환
2. `Legacy Catalog` 패널 확인
3. 이 문서와 winning-prototype 문서를 참고해서 intended historical path 이해
4. backend가 external convolved vector를 직접 ingest 하도록 확장되기 전까지는, 현재 Python scene-wide run은 labelled-scene workflow로 이해

## 10. full legacy-style unlabeled support를 위해 다음에 필요한 것

구체적인 다음 엔지니어링 단계:

1. legacy external convolved spectrum을 Python array로 import/parse
2. material id, group, case, feature definition과 연결
3. user-uploaded cube의 sensor wavelength를 chosen convolved library와 맞춤
4. legacy command system의 diagnostic / must-have / not-feature execution semantics를 더 많이 port
5. scene label이 전혀 없어도 scene-wide matching 가능하게 확장

## 11. 결론

Old legacy Tetracorder는 primary reference source가 external sensor-convolved spectral library와 expert-system rule이었기 때문에 unlabeled scene에서도 동작할 수 있었습니다.

현재 `py-tetracorder`는 full-scene 실행에서는 여전히 labelled-scene prototype workflow가 기본입니다.

이번 UI/문서 보강으로 이 차이가 분명해졌습니다.

- `Scene-local` = 현재 실행 가능한 labelled-scene 경로
- `Legacy external` = historical external-library 해석 경로, catalog는 UI에 노출, direct numeric scene execution은 아직 추가 구현 필요

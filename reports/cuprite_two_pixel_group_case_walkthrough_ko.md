# Cuprite 두 픽셀 Group/Case Walkthrough

빠른 링크:

- [README](../README.md)
- [README_ko](../README_ko.md)
- [English version](cuprite_two_pixel_group_case_walkthrough.md)
- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)

이 문서는 실제 Cuprite 1995 픽셀 두 개를 기준으로, 현재 `py-tetracorder`가 어떤 해석 경로를 타는지 설명하고 이를 shipped legacy `spectroscopy-tetracorder/cuprite95` 예제와 연결합니다.

선택한 두 픽셀은 다음입니다.

- `Pixel A`: `(x=91, y=343)`
- `Pixel B`: `(x=381, y=313)`

두 픽셀 모두 실제 Cuprite 장면:

- [data/cuprite1995/cuprite.95.cal.rtgc.v](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/data/cuprite1995/cuprite.95.cal.rtgc.v)
- [data/cuprite1995/cuprite.95.cal.rtgc.v.hdr](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/data/cuprite1995/cuprite.95.cal.rtgc.v.hdr)

에서 가져왔습니다.

## 이 문서가 답하는 질문

1. legacy Tetracorder와 `py-tetracorder`에서 각각 어떤 명령을 치면 되는가
2. 어떤 코드 파일의 몇 번째 줄이 Cuprite 입력, 분석, 출력 생성에 관여하는가
3. 실제 Cuprite 픽셀 두 개에 대해 `group -> case -> fit/depth/fd`가 어떻게 전개되는가
4. legacy Cuprite output과 Python Cuprite output이 실제로 같은가

## 실행 명령

### legacy Tetracorder

shipped legacy 예제는 다음 파일에 설치용 명령 스텁을 가지고 있습니다.

- [spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1:1)

핵심 명령은:

```bash
/t1/tetracorder.cmds/tetracorder5.26e.cmds/cmd-setup-tetrun  test5.26e1  aviris_1995 \
                cube ../cube/cuprite.95.cal.rtgc.v  0.00005  \
                -T 10 50 C  -P  0.8 1.1 bar image png  shortcubeid cuprite95
```

실행 스크립트는:

- [spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:1)

실전 호출 예:

```bash
cd /data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1
./cmd.runtet cube
```

중요:

- 이건 원래 legacy executable인 `/usr/local/bin/tetracorder5.26` 등이 있어야 재실행됩니다
- 하지만 저장소에는 historical Cuprite output tree가 이미 들어 있으므로, binary를 다시 돌리지 않아도 결과 구조 자체는 충분히 분석할 수 있습니다

### py-tetracorder

스택 실행:

```bash
cd /data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder
docker compose up -d --build
```

Cuprite 분석 실행:

```bash
curl -s http://127.0.0.1:25023/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{
    "dataset_name": "cuprite1995",
    "scene_name": "Cuprite 1995",
    "analysis_mode": "legacy",
    "reference_source": "legacy_external_convolved",
    "force_unlabelled": true,
    "disabled_groups": [],
    "disabled_cases": []
  }'
```

두 픽셀 질의:

```bash
curl -s "http://127.0.0.1:25023/api/results/<RUN_ID>/pixel?x=91&y=343"
curl -s "http://127.0.0.1:25023/api/results/<RUN_ID>/pixel?x=381&y=313"
```

## Flow Chart

논문 그림 [src/0005_paper_fig1.png](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/src/0005_paper_fig1.png)가 generalized legacy Tetracorder logic을 보여 줍니다. 아래 mermaid 두 개는 그 논리 구조를 현재 프로젝트 기준으로 다시 쓴 것입니다.

### Legacy Cuprite Flow

```mermaid
flowchart TD
    A[Cuprite 1995 cube<br/>cuprite.95.cal.rtgc.v] --> B[cmd-setup-tetrun<br/>aviris_1995 setup]
    B --> C[cmd.runtet cube]
    C --> D[cmds.start.t5.26a]
    E[Instrument-convolved library<br/>AVIRIS 1995 family] --> D
    D --> F[범위 밖 reference 제거<br/>deleted channels and physical constraints]
    F --> G[group search 실행<br/>group.1um group.2um group.veg ...]
    G --> H[reference별 fit depth fd 계산]
    H --> I{group answer가 살아남는가}
    I -- No --> J[non-detect / zero output]
    I -- Yes --> K[group output 기록]
    K --> L{추가 case가 필요한가}
    L -- No --> M[다음 group으로]
    L -- Yes --> N[case branch 실행<br/>case.ep-cal-chl 또는 case.carbonate-2feat ...]
    N --> O[case fit depth fd 계산]
    O --> P[case output 기록<br/>fit.gz depth.gz fd.gz browse overlay]
    P --> M
    M --> Q{남은 group이 있는가}
    Q -- Yes --> G
    Q -- No --> R[results.group.*<br/>results.case.* color.results* 조합]
```

이 세 개의 decision diamond를 실전적으로 어떻게 읽어야 하는지도 중요합니다.

- `group answer가 살아남는가`
  현재 group에서 어떤 material/reference 결과가 feature fitting, physical constraint, deleted-channel handling, post-fit result constraint를 모두 통과해 유효 답으로 남는가를 뜻합니다. legacy Tetracorder는 이걸 README 한 줄의 `score > X` 같은 단일 기준으로 공개하지 않습니다. 실제로는 group command 정의, feature constraint, result filtering이 함께 작동한 결과입니다. shipped Cuprite tree에서는 그 흔적이 [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1)에 `zero`, `none`, `maybe`, `Great`, `WOW` 같은 질적 판정으로 남습니다.
- `추가 case가 필요한가`
  살아남은 group 결과가 더 좁은 후속 expert-system analysis를 호출하는 family인가를 뜻합니다. 2024 논문 flowchart도 어떤 answer는 further action을 호출하고, 그 action을 위한 case가 정의된다고 설명합니다. Cuprite에서 `case.ep-cal-chl`, `case.carbonate-2feat` 같은 디렉터리가 실제로 존재한다는 점이, 일부 first-pass group answer가 여기로 이어진다는 강한 근거입니다.
- `남은 group이 있는가`
  이건 단순히 command file에 아직 실행하지 않은 configured group이 남아 있는가를 뜻합니다. [cmds.start.t5.26a](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54)에 Cuprite용 group 목록이 순서대로 적혀 있고, engine은 그 active list를 다 소진할 때까지 반복합니다. 즉 이 질문의 기준은 spectral success/failure가 아니라 “아직 다음 group branch가 남아 있느냐”입니다.

### py-tetracorder Cuprite Flow

```mermaid
flowchart TD
    A[Cuprite ENVI cube<br/>data/cuprite1995] --> B[presets.py dataset 등록]
    B --> C[data.py load_dataset]
    C --> D[main.py POST api/analyze]
    D --> E[engine.py cached_analysis_run]
    E --> F[run_analysis]
    F --> G[unlabelled legacy-external path]
    G --> H[scene-local unsupervised cluster 생성]
    H --> I[모든 픽셀을 prototype에 대해 scoring]
    I --> J[quicklook classification confidence 쓰기]
    I --> K[advanced.py scene_feature_products<br/>fit depth fd PNG 생성]
    J --> L[analysis_arrays.npz + metadata.json]
    K --> L
    L --> M[GET api/results/run_id/pixel]
    M --> N[pixel_report가 fit depth fd 계산]
    N --> O[advanced_pixel_analysis가 legacy title ranking]
    O --> P[UI가 title group case cluster 표시]
```

현재 Python 포트에서 같은 세 질문은 이렇게 대응됩니다.

- `group answer가 살아남는가`
  `py-tetracorder`에서는 clicked pixel이 충분히 강한 winning prototype / feature profile을 가져서 legacy-external ranking이 top group bucket을 하나 줄 수 있는가로 근사합니다. 현재 코드는 먼저 scene-local winner를 계산하고, 그 다음 external title을 group bucket에 랭크합니다. 즉 survival은 original binary의 exact branch state가 아니라, 가장 그럴듯한 pixel-level spectral match를 바탕으로 재구성됩니다.
- `추가 case가 필요한가`
  현재 포트에서는 같은 legacy-external ranking이 strongest case bucket도 하나 줄 수 있는가로 근사합니다. 이 보고서의 두 Cuprite 픽셀은 broad group이 `2 to 2.5-micron region narrow`이고, strongest follow-on case bucket이 `ep-chlor-cal`입니다.
- `남은 group이 있는가`
  현재 포트에서는 parsed historical group catalog를 순회하며 clicked pixel을 각 active bucket에 대해 점수화하는 과정에 해당합니다. 아직 방문하지 않은 group entry가 남아 있으면 ranking을 계속하고, 다 돌았으면 breakdown이 끝납니다.

## Decision Criteria: 이 세 가지 질문이 실제로 뜻하는 바

가장 중요한 뉘앙스는 legacy 시스템이 modern scalar confidence threshold 하나로 돌아간 것이 아니라는 점입니다.

### `group answer가 살아남는가`

legacy Tetracorder에서 이 결정은 여러 층이 함께 만든 결과입니다.

1. 해당 material/reference가 현재 group의 spectral family에 속해야 함
2. required diagnostic feature가 실제로 관측 가능해야 하고, deleted channel이나 physical constraint 때문에 무효화되지 않아야 함
3. `fit`, `depth`, `fd` 계열 계산 결과가 그 group의 constraint logic을 통과해야 함
4. post-fit result filtering이 non-detect인지, weak candidate인지, usable answer인지 가름함

shipped Cuprite 파일은 이 결정을 픽셀별 boolean log 한 줄로 노출하지 않습니다. 대신 결과 family에 그 여파가 보입니다.

- nonzero signal이 있는 scene product
- `results.cluster`에서 cluster된 output
- `zero`, `none`, `maybe`, `Great`, `WOW` 같은 질적 판정

그래서 정확한 읽는 법은:

- “보편적인 단일 threshold”가 아니라
- “현재 group 안에서의 feature fit + rule/constraint filtering”

입니다.

### `추가 case가 필요한가`

이 질문은 다음 뜻입니다.

- 현재 group 결과가 해석의 끝이 아니고
- expert system이 더 좁은 후속 analysis가 relevant하다고 본다

왜 이런 구조가 필요한가:

- broad group은 spectral family를 잡아주지만, exact subtype이나 mixture logic까지는 못 정할 수 있음
- case는 그때만 의미가 있는 specialized interpretation recipe를 추가로 적용함

Cuprite 예:

- `group 2 -> case.ep-cal-chl`
- `group 2 -> case.carbonate-2feat`
- vegetation-oriented group -> `case.red-edge`, `case.veg.type`

즉 기준은 random branching이 아니라, expert-system command 구조 안에 들어 있는 follow-up analysis 설계입니다.

### `남은 group이 있는가`

이건 세 질문 중 가장 단순합니다.

그냥:

- active configured group list를 아직 다 돌지 않았는가

를 뜻합니다.

Cuprite에서는 [cmds.start.t5.26a](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54)에 group들이 순서대로 정의되어 있습니다.

중요한 결과:

- 어떤 group이 fail해도 시스템은 다음 group으로 넘어감
- 어떤 group이 succeed하고 case를 호출해도, 그 다음에는 다시 다음 group으로 넘어감

즉 `남은 group이 있는가`는 material-fit question이 아니라 iteration-control question입니다.

## 용어를 아주 쉽게 다시 풀어쓰기

아래는 위에서 나온 어려운 말들을 고등학생도 읽을 수 있게 다시 푼 버전임.

### `material/reference`가 뭔지

- `material`
  찾고 싶은 물질 또는 물질 후보를 뜻함
  예: calcite, dolomite, chlorite, vegetation 같은 것들임
- `reference`
  비교 기준으로 미리 저장해 둔 표준 스펙트럼임
  쉽게 말하면 “정답 후보 예시 카드” 같은 것임

즉 `material/reference`는:

- “이 픽셀 스펙트럼이 어떤 표준 물질 스펙트럼과 닮았는가”

를 보기 위한 비교 대상임.

legacy 코드에서 이 reference를 읽고 feature를 세팅하는 흔적:

- [getlibrecs.r:10](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/getlibrecs.r:10)
  reference library feature를 세팅한다고 직접 적혀 있음
- [getifeat.r:10](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/getifeat.r:10)
  reference library features를 세팅한다고 적혀 있음

쉽게 비유하면:

- 시험 문제의 학생 답안 = 실제 픽셀 스펙트럼
- 답지 예시 카드 = reference spectrum

### `feature fitting`이 뭔지

이건 스펙트럼 전체를 그냥 얼핏 보는 게 아니라, 중요한 모양을 골라서 맞춰 보는 과정임.

여기서 `feature`는 보통:

- 특정 파장에서 푹 꺼지는 흡수 모양
- 또는 어떤 물질에서 자주 나오는 특징적인 스펙트럼 모양

을 뜻함.

`feature fitting`은:

1. reference가 “이 물질은 2.3 마이크론 근처에 이런 모양의 흡수 feature가 있어야 함”이라고 알려 줌
2. 실제 픽셀 스펙트럼에서 그 부근 모양을 봄
3. 모양이 얼마나 닮았는지, 깊이가 얼마나 비슷한지 계산함

legacy 코드 흔적:

- [tp1all.r:12](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/tp1all.r:12)
  여러 feature에 대해 full spectral analysis를 한다고 적혀 있음
- [getifeat.r:94-121](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/getifeat.r:94)
  feature 개수와 구간을 정의하는 부분임

쉽게 비유하면:

- 사람 얼굴 전체를 보는 게 아니라
- 눈, 코, 입 모양을 따로 보고 “얼마나 닮았는가”를 따지는 것과 비슷함

### `fit`, `depth`, `fd`가 뭔지

이건 legacy Tetracorder가 reference와 실제 픽셀을 비교할 때 쓰는 대표적인 3종 점수임.

- `fit`
  모양이 얼마나 닮았는지 보는 값임
- `depth`
  흡수 feature의 깊이가 얼마나 비슷한지 보는 값임
- `fd`
  위 두 개를 같이 반영한 결합 값임

쉽게 풀면:

- `fit` = 선 모양 닮음 정도
- `depth` = 패인 정도 닮음 정도
- `fd` = 둘 다 동시에 잘 맞는가

legacy 코드/문서 흔적:

- [README.md:102-105](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/README.md:102)
  feature strength와 상대적 abundance 관련 설명이 있음
- [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1)
  실제로 `*.fd.gz` 결과가 정리되어 있음
- [case.ep-cal-chl](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/case.ep-cal-chl)
  안에 같은 후보에 대해 `.fit.gz`, `.depth.gz`, `.fd.gz`가 세트로 존재함
- [backend/app/engine.py:452-454](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:452)
  현재 Python 포트도 clicked pixel 기준 `fit_value`, `depth_value`, `fd_value`를 직접 계산함

### `fit / depth / fd 라이브러리`라는 말은 정확히는 뭔지

정확히 말하면 `fit`, `depth`, `fd`는 라이브러리 이름이 아님.

라이브러리는:

- 비교 대상 표준 스펙트럼 모음

이고,

`fit`, `depth`, `fd`는:

- 그 라이브러리 후보 각각에 대해 계산해서 나오는 결과 종류

임.

즉:

- 라이브러리 = 문제집/답지 카드 묶음
- fit/depth/fd = 그 답지 카드마다 채점해서 나온 점수표 3종

### 그러면 `fit / depth / fd`는 몇 개가 생기는가

원칙적으로는:

- reference 후보 1개당 `fit`, `depth`, `fd` 3개가 한 세트로 따라붙음

legacy 논문/README 문맥에서는:

- `653` reference spectra
- `1929` standard outputs

라고 설명하는데, 이건 거의:

- `653 x 3 = 1959`처럼 “reference마다 3종 산출물 family를 만든다”는 구조를 보여 주려는 맥락으로 읽으면 됨

실제 shipped Cuprite tree를 보면:

- group branch마다 `.fit.gz`, `.depth.gz`, `.fd.gz`
- case branch마다 `.fit.gz`, `.depth.gz`, `.fd.gz`

가 반복적으로 생성됨.

예:

- `case.ep-cal-chl/calcite.fit.gz`
- `case.ep-cal-chl/calcite.depth.gz`
- `case.ep-cal-chl/calcite.fd.gz`

즉 “라이브러리 3개”가 아니라:

- 후보마다 3종 결과를 뽑는 구조

라고 이해해야 맞음.

### flow chart에서 `fit / depth / fd`를 어떻게 쓰는지

flow chart에서 중요한 부분은 여기임.

1. `For each group (or case)` 단계에서
   각 reference에 대해 feature fit 계산함
2. 그 결과로
   `fit`, `depth`, `fd` 같은 비교 결과가 생김
3. `Compare results` 단계에서
   그 결과를 비교해서 누가 살아남는지 봄
4. 살아남으면
   output으로 저장함
5. 필요하면
   다음 case로 넘김

즉 흐름은:

- reference 불러옴
- fit/depth/fd 계산함
- 결과 비교함
- 통과/탈락 정함
- 필요하면 case로 넘김

임.

한 줄로 요약하면:

- `fit / depth / fd`는 flow chart의 중간 계산 점수표이자, 다음 branch로 넘길지 말지 판단하는 핵심 재료임

### `physical constraint`이 뭔지

이건 “스펙트럼 모양만 비슷하다고 무조건 같은 물질이라고 하면 안 됨”이라는 안전장치임.

예를 들어:

- 장면 온도가 너무 높은데 눈/얼음 같은 후보가 나오면 이상함
- 압력 범위가 특정 물질이 존재하기 어려운 조건일 수 있음

그래서 legacy command file에는:

- [cmds.start.t5.26a:131](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:131)
  `temperature 10 50 C`
- [cmds.start.t5.26a:132](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:132)
  `pressure 0.8 1.1 bar`

같은 조건이 들어 있음.

즉 physical constraint는:

- “이 물질이 이 환경에서 말이 되는가”

를 같이 보는 장치임.

### `deleted-channel handling`이 뭔지

센서 밴드 중에는:

- 고장난 채널
- 잡음이 심한 채널
- 원래 쓰면 안 되는 채널

이 있을 수 있음.

그런 채널을 그냥 쓰면 잘못된 판정이 나옴.

그래서 legacy command file에는:

- [cmds.start.t5.26a:52](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:52)
  `==[DELETPTS] ...`

처럼 삭제할 채널 목록이 들어 있음.

legacy 코드 흔적:

- [getifeat.r:394-403](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/getifeat.r:394)
  feature가 disabled 되었다는 경고가 나오는 부분
- [readforcedisable.r:43](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r:43)
  feature가 disabled 되는 경우를 다루는 설명이 있음

즉 deleted-channel handling은:

- “믿을 수 없는 센서 채널은 판정에서 빼기”

라고 보면 됨.

### `post-fit result constraint`이 뭔지

이건 먼저 fit 계산을 해 본 다음,

- 계산 결과가 너무 약하면 버리고
- 모양은 맞지만 핵심 진단 feature가 빠졌으면 탈락시키고
- 조건을 더 통과한 것만 다음 단계로 넘기는 것

을 뜻함.

쉽게 말하면:

1. 1차로 점수 계산함
2. 그다음 “그래도 이건 진짜 후보라고 부를 수 있나?”를 다시 걸러 봄

legacy 결과에서 그 흔적은 [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1) 같은 파일에 남음.

- `zero`
- `none`
- `maybe`
- `Great`
- `WOW`

이런 말이 나오는 이유가, 단순 계산 뒤에 결과를 다시 걸러서 등급처럼 읽히게 만들기 때문임.

### `group command 정의`가 뭔지

이건 “어떤 spectral family를 어떤 순서로 볼 것인가”를 적어 놓은 규칙표임.

Cuprite에서는:

- [cmds.start.t5.26a:58-89](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:58)
  에 group strategy가 적혀 있고
- [cmds.start.t5.26a:94-110](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:94)
  에 각 group 디렉터리가 연결되어 있음

예:

- `group 1` = 1 마이크론 쪽 전자전이 흡수
- `group 2` = 2~2.5 마이크론 narrow feature
- `group 3` = vegetation detection

즉 group command 정의는:

- “이 장면을 어떤 종류의 물질 family들로 나눠서 차례대로 찾을지 정한 계획표”

라고 보면 됨.

### `feature constraint`가 뭔지

이건 각 feature에 대해:

- 꼭 있어야 하는지
- 없어도 되는지
- 약하게만 있어도 되는지
- 있으면 오히려 안 되는지

같은 조건을 붙이는 것임.

legacy 코드 흔적:

- [getifeat.r:229-238](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/getifeat.r:229)
  여기서 `D`, `M`, `O`, `W` 같은 feature 중요도를 읽음
  - `D` = diagnostic
  - `M` = must have diagnostic
  - `O` = optional
  - `W` = weak
- [wrtspcrdrout.r:253-257](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder5.27/wrtspcrdrout.r:253)
  `NOT feature` 처리 흔적이 있음

즉 feature constraint는:

- “이 물질이라면 어떤 feature는 꼭 있어야 하고, 어떤 건 없어도 되고, 어떤 건 있으면 오히려 이상함”

을 적어 둔 규칙임.

### `result filtering`이 뭔지

이건 계산이 끝난 뒤 결과를 정리하는 마지막 걸러내기임.

예를 들어:

- score가 너무 약하면 버림
- disabled feature 때문에 신뢰가 낮으면 버림
- nonzero 결과만 따로 모아 보기 좋게 정리함

legacy 흔적:

- [gen.fd.jpg.overlay+base-dual.images-notzero:25](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27c.cmds/cmds.all.support-pre-env8.30/gen.fd.jpg.overlay+base-dual.images-notzero:25)
  `grep -v ' zero' results.cluster.sorted | grep 'fd.gz'`
  즉 zero 결과를 제외하고 정리함
- [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1)
  자체가 이미 result filtering 뒤 사람이 읽기 쉽게 모아진 표로 볼 수 있음

### `expert-system analysis`가 뭔지

이건 “데이터만 보고 자동으로 nearest neighbor 하나 찍는 것”보다 더 규칙이 많은 방식임.

쉽게 말하면:

- 라이브러리 카드랑 비교하고
- 중요한 feature를 보고
- 환경 조건도 보고
- 어떤 family를 먼저 볼지 순서도 정하고
- 결과가 애매하면 후속 case도 타고
- 마지막에 합격/불합격을 또 판단하는 방식

즉 expert-system analysis는:

- 사람이 분광전문가로서 하던 판단 순서를 규칙으로 옮겨 놓은 분석 방식

이라고 보면 됨.

### `family`가 뭔지

여기서 family는 “정확히 같은 물질 1개”보다 넓은 묶음임.

예:

- carbonate family
- vegetation family
- water/ice family

즉 family는:

- “비슷한 spectral behavior를 보이는 큰 물질 묶음”

이라고 생각하면 됨.

### `2024 논문 flowchart도 어떤 answer는 further action을 호출하고, 그 action을 위한 case가 정의된다`가 무슨 뜻인지

쉽게 풀면 이 말임.

1. 먼저 group 단계에서 “어느 정도 후보가 보임”
2. 그런데 그걸로 끝내기에는 아직 애매함
3. 그래서 “좋아, 그럼 이제 더 전문적인 추가 검사 해보자”라는 다음 행동을 부름
4. 그 추가 검사를 담당하는 게 case임

즉 `further action`은:

- “한 번 더 자세히 검사하자”

라는 뜻이고,

`case가 정의된다`는:

- “그 자세한 검사를 수행하는 별도 규칙 묶음이 있다”

는 뜻임.

예를 들어:

- broad하게는 carbonate 쪽 같음
- 그러면 `case.carbonate-2feat`로 들어가서 더 구체적인 carbonate feature 조합을 봄

### `command file`이 뭔지

이건 프로그램에게 “어떻게 돌릴지”를 지시하는 설정 파일임.

코드 그 자체는 아니고, 실행 계획표에 가까움.

Cuprite에서 대표 예:

- [cmds.start.t5.26a](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:1)

이 파일 안에는:

- 어떤 cube를 읽을지
- 어떤 group를 돌릴지
- 어떤 case를 쓸지
- 삭제 채널이 뭔지
- temperature / pressure 조건이 뭔지

같은 실행 계획이 적혀 있음.

즉 command file은:

- “프로그램 실행용 레시피 카드”

라고 보면 됨.

### `configured group`이 뭔지

이건 command file에 등록되어서 이번 실행에서 실제로 순회 대상이 되는 group를 뜻함.

쉽게 말하면:

- group라는 개념이 세상에 무한히 많은 게 아니라
- 이번 Cuprite 실행에서 실제로 켜 둔 group 목록이 따로 있음

그게 configured group임.

Cuprite에서는 [cmds.start.t5.26a:94-110](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:94) 에 적힌 것들이 대표적인 configured group들임.

### 한 줄 요약

- `material/reference` = 비교 대상 표준 카드
- `feature fitting` = 중요한 스펙트럼 모양 맞춰 보기
- `physical constraint` = 환경상 말이 되는지 보기
- `deleted-channel handling` = 못 믿을 채널 빼기
- `post-fit result constraint` = 계산 뒤 최종 합격/불합격 거르기
- `group command 정의` = 어떤 family를 어떤 순서로 볼지 정한 계획표
- `feature constraint` = 어떤 feature가 꼭 필요한지 정한 규칙
- `result filtering` = 계산 결과 정리 및 탈락 처리
- `expert-system analysis` = 전문가 판단 순서를 규칙으로 구현한 방식
- `family` = 비슷한 스펙트럼 행동을 보이는 큰 물질 묶음
- `further action -> case` = 1차 판정 뒤 더 정밀한 2차 검사로 넘어감
- `command file` = 실행 레시피 카드
- `configured group` = 이번 실행에서 실제로 켜 둔 group 목록

## 두 픽셀 예제를 더 쉽게 다시 설명

위에서 숫자를 많이 적었는데, 감으로 이해하려면 이렇게 보면 됨.

### Pixel A `(91, 343)`를 아주 쉽게 보면

1. Cuprite 장면에서 픽셀 하나를 고름
2. 그 픽셀 스펙트럼을 많은 reference 카드와 비교함
3. 그중 `2~2.5 um narrow mineral family` 쪽 카드들이 제일 잘 맞는 편으로 나옴
4. 그래서 `group 2` 쪽이 유력하다고 봄
5. 그다음 “그러면 carbonate / epidote / chlorite / calcite 쪽을 더 자세히 보자”는 후속 검사로 넘어감
6. 그 후속 검사가 `case.ep-cal-chl`임
7. 그 case 안에서도 여러 후보를 놓고 `fit / depth / fd`를 계산함
8. 현재 Python 포트에서는 그 결과를 가장 잘 설명하는 title로 `Calcite+Dolomite.5 ...`를 띄움

즉:

- 1차: broad family 고르기
- 2차: 그 family 안에서 더 자세히 보기
- 3차: fit/depth/fd를 보고 어느 후보가 가장 설득력 있는지 정하기

구조임.

### Pixel B `(381, 313)`도 쉽게 보면

Pixel B도 큰 흐름은 거의 같음.

1. broad family는 역시 `group 2`
2. 후속 정밀 분기는 역시 `case.ep-cal-chl`
3. top title도 역시 `Calcite+Dolomite.5 ...`

그런데 숫자가 Pixel A와 완전히 같지는 않음.

왜냐하면:

- 전체 모양은 비슷하게 잘 맞아도
- feature 깊이까지 똑같이 맞는 건 아니기 때문임

그래서:

- `fit`는 둘 다 높게 나올 수 있음
- `depth`는 차이가 날 수 있음
- `fd`는 그 차이를 반영해서 Pixel A와 Pixel B를 다르게 보여 줌

즉 같은 family / 같은 case로 들어가도:

- 픽셀마다 세부 점수는 달라질 수 있음

### 두 픽셀에서 `fit / depth / fd`를 어떻게 쓰는지

이 두 픽셀에서 `fit / depth / fd`는 이렇게 쓰임.

- `fit`
  “전체 곡선 모양이 reference와 닮았나?”
- `depth`
  “중요한 흡수 feature가 충분히 비슷한 깊이로 나타나나?”
- `fd`
  “둘 다 같이 만족하나?”

그래서 실전 해석 순서는:

1. 먼저 broad group이 뭔지 봄
2. 그다음 case가 뭔지 봄
3. 그 다음 `fit`, `depth`, `fd`를 봄
4. 마지막에 top title이 그 숫자들과 논리적으로 잘 맞는지 봄

### 왜 `fit / depth / fd`가 중요한가

만약 title만 보면:

- “Calcite+Dolomite.5니까 무조건 이 물질이네?”

라고 오해할 수 있음.

하지만 실제로는:

- `fit`가 낮으면 전체 모양이 별로 안 닮은 것
- `depth`가 낮으면 핵심 흡수 feature가 약한 것
- `fd`가 낮으면 둘을 동시에 만족하지 못한 것

이므로, title만 보고 바로 결론 내리면 안 됨.

즉 `fit / depth / fd`는:

- title을 믿어도 되는지 점검하는 핵심 근거

라고 보면 됨.

## `zero / none / maybe / Great / WOW`는 어떻게 읽어야 하나

legacy Cuprite 결과를 보다 보면 [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1) 같은 파일 끝에:

- `zero`
- `none`
- `maybe`
- `Great`
- `WOW`

같은 말이 붙어 있음.

이건 학생 성적표처럼 “대충 좋은가 나쁜가”를 사람이 빨리 읽게 해 주는 질적 꼬리표라고 보면 됨.

중요한 점:

- modern probability class 아님
- calibrated confidence도 아님
- legacy 결과를 빠르게 훑어보라고 붙여 놓은 사람이 읽기 쉬운 강도 표현에 가까움

### 아주 쉽게 읽는 표

| 표현 | 아주 쉽게 풀면 | 실전 해석 |
| :--- | :--- | :--- |
| `zero` | 사실상 안 잡힘 | 해당 후보는 그 위치에서 거의 신호가 없다고 보면 됨 |
| `none` | 거의 설득력 없음 | 수치가 조금 있어도 좋은 검출로 보기 어려움 |
| `maybe` | 약하게 의심됨 | 뭔가 비슷한 건 있는데 강하게 믿기엔 부족함 |
| `Great` | 꽤 강함 | 꽤 설득력 있는 후보로 읽을 수 있음 |
| `WOW` | 아주 강함 | legacy 표 기준으로 매우 눈에 띄는 강한 후보로 읽으면 됨 |

### 왜 이런 말이 붙는가

legacy 시스템은 숫자만 잔뜩 뿌리는 대신,

- 사람이 큰 장면 결과를 빠르게 훑고
- 어디가 강한 후보인지
- 어디가 약하거나 무시해도 되는지

를 빨리 읽게 하려고 이런 꼬리표를 같이 붙임.

쉽게 말하면:

- `zero` = 거의 탈락
- `none` = 탈락에 가까움
- `maybe` = 애매함
- `Great` = 꽤 좋음
- `WOW` = 정말 강함

### 실제 Cuprite 파일에서 보면

예를 들어 [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1) 앞부분에는:

- `case.carbonate-2feat/carbonate_calcite.2.3+2.5um.fd.gz ... zero`
- `case.ep-cal-chl/calcite.fd.gz ... Great`
- `case.red-edge/red.edge.shift.2.fd.gz ... WOW`
- `case.veg.type/vegetation.type4.fd.gz ... maybe`

같은 줄이 실제로 있음.

이걸 아주 단순하게 읽으면:

- `carbonate_calcite... zero`
  그 결과는 거의 안 잡혔다고 보면 됨
- `calcite.fd.gz ... Great`
  calcite 쪽은 꽤 강한 결과라고 보면 됨
- `red.edge.shift.2 ... WOW`
  이 결과는 매우 강하게 나타났다고 보면 됨
- `vegetation.type4 ... maybe`
  아예 0은 아니지만 강한 판정이라고 부르긴 애매하다고 보면 됨

### 주의할 점

이 꼬리표는 편리하지만, 이것만 보면 안 됨.

왜냐하면:

- 어느 group / case 안에서 나온 결과인지도 중요하고
- fit / depth / fd 값 자체도 중요하고
- deleted channel이나 feature disable 같은 조건도 영향을 주기 때문임

즉 `WOW` 하나만 보고 무조건 정답이라고 보면 안 되고,

1. 어느 group/case에서 나온 것인지 보고
2. fit/depth/fd도 보고
3. 실제 스펙트럼 shape도 같이 보고
4. 그 다음에 해석해야 함

### Python 포트에서는 이걸 어떻게 생각하면 되나

현재 `py-tetracorder` UI는 legacy `zero / none / maybe / Great / WOW` 꼬리표를 그대로 메인 화면에 재현하지는 않음.

대신 비슷한 역할을 아래 조합으로 나눠서 보여 줌.

- `confidence`
- `fit`
- `depth`
- `fd`
- top title / group / case

즉 legacy 쪽이:

- `WOW`

같은 짧은 말로 빠르게 읽게 했다면,

현재 Python 포트는:

- 숫자와 맵을 더 자세히 보여 주는 방식

으로 바뀐 것임.

### 한 줄 요약

- `zero / none / maybe / Great / WOW` = legacy 사람이 읽기 쉬운 강도 꼬리표임
- 확률값 아님
- 해석할 때는 group/case와 fit/depth/fd를 같이 봐야 함

## legacy 꼬리표와 현재 Python UI를 어떻게 감각적으로 대응해서 읽으면 되나

중요한 전제부터 적음.

- 이건 `정확한 1:1 변환표` 아님
- legacy의 `zero / none / maybe / Great / WOW`와
  Python UI의 `confidence / fit / depth / fd`
  는 계산 방식이 같지 않음
- 따라서 “대충 이런 느낌으로 읽으면 된다”는 감각적 대응표로 봐야 함

왜 1:1이 아니냐면:

- legacy 쪽 꼬리표는 사람이 큰 결과표를 빠르게 읽으라고 붙인 질적 요약임
- Python 쪽은 scene-local prototype match와 pixel-level spectral diagnostics를 수치로 보여 줌
- 즉 입력도 다르고, 내부 판단 구조도 다름

그래도 사용자가 실전에서 감을 잡는 데는 아래 표가 도움 됨.

### 감각적 대응표

| legacy 꼬리표 | Python UI에서 대충 이런 느낌으로 읽기 | 실전 감각 |
| :--- | :--- | :--- |
| `zero` | `confidence`도 낮고 `fit / depth / fd`도 전반적으로 낮음 | 거의 신호가 없거나, 후보로 보기 어려운 상태 |
| `none` | `fit`나 `depth` 중 하나는 조금 보일 수 있어도 `fd`가 약하고 전체적으로 설득력이 낮음 | 뭔가 비슷한 조각은 있지만 좋은 검출로 보기 어려움 |
| `maybe` | `fit`는 어느 정도 있는데 `depth`나 `fd`가 애매함 | shape는 닮았는데 핵심 feature가 약하거나 불안정한 상태 |
| `Great` | `fit`도 좋고 `depth`도 괜찮아서 `fd`가 꽤 밝게 나옴 | 꽤 강한 후보로 읽을 만한 상태 |
| `WOW` | `fit`, `depth`, `fd`가 다 같이 높고 local feature window도 설득력 있음 | 매우 강하게 눈에 띄는 후보 |

### 더 쉽게 말하면

이렇게 생각하면 됨.

- `zero`
  Python에서도 대체로 맵이 어둡고, 픽셀 숫자도 약함
- `none`
  아예 0은 아닌데 믿기엔 약함
- `maybe`
  “오, 뭔가 있어 보이는데 확신은 못 하겠음”
- `Great`
  “꽤 좋음. 진지하게 후보로 볼 만함”
- `WOW`
  “이건 정말 강하게 튀어나옴”

### Python UI에서는 어떤 순서로 보면 되나

legacy 꼬리표 감각을 현재 UI에서 흉내 내고 싶으면 아래 순서로 보면 됨.

1. `confidence`
   먼저 대충 밝은지 어두운지 봄
2. `fit`
   전체 shape가 닮았는지 봄
3. `depth`
   핵심 흡수 feature 깊이가 닮았는지 봄
4. `fd`
   shape와 depth가 동시에 좋은지 봄
5. 클릭 픽셀의 `feature_diagnostics`
   어떤 파장대에서 진짜로 잘 맞았는지 확인함

즉 legacy 꼬리표 한 단어를 Python UI에서는:

- `confidence`
- `fit`
- `depth`
- `fd`
- local feature window

를 묶어서 읽어야 비슷한 감각이 생김.

### 예시로 보면

이 문서의 두 Cuprite 픽셀을 예로 들면:

- Pixel A
  - `fit = 0.9611`
  - `depth = 0.6869`
  - `fd = 0.6602`
  이 조합이면 대충 legacy 감각으로는 `Great` 쪽에 더 가까운 해석으로 읽기 쉬움
- Pixel B
  - `fit = 0.9627`
  - `depth = 0.5852`
  - `fd = 0.5634`
  이것도 약한 건 아니지만, Pixel A보다 depth와 fd가 떨어지므로 `Great` 안에서도 덜 강한 쪽 느낌으로 읽을 수 있음

여기서 중요한 점:

- 이건 어디까지나 해석 감각을 돕기 위한 비교임
- Python UI가 실제로 `Great`나 `WOW`를 계산해서 보여 주는 건 아님

### 절대로 이렇게 읽으면 안 됨

다음처럼 읽으면 안 됨.

- `fd 0.66면 무조건 legacy WOW다`
- `confidence 0.8이면 legacy Great 확정이다`

이건 틀린 읽기임.

왜냐하면:

- legacy 꼬리표는 original result table에서의 질적 요약이고
- Python 수치는 다른 계산 경로에서 온 값이기 때문임

그래서 맞는 읽는 법은:

- “이 Python 수치 조합은 legacy에서 강한 후보라고 부르던 상황과 감각적으로 비슷해 보인다”

정도까지임.

### 가장 안전한 결론

- legacy 꼬리표 = 빠른 사람용 강도 메모
- Python UI 수치 = 더 자세한 현재형 진단 수치

즉:

- legacy는 `한 단어로 빠르게 보기`
- Python은 `여러 수치와 맵으로 자세히 보기`

라고 이해하면 됨.

## 코드 경로와 line reference

### legacy Cuprite 경로

legacy Cuprite flow는 HTTP/API가 아니라 shell script와 command file 중심입니다.

주요 진입점:

- [CMD.example.install-5.26e1:9-11](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1:9)
  가 `cmd-setup-tetrun` 설정 명령을 보여 줍니다
- [cmd.runtet:21-25](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:21)
  에서 legacy executable 경로를 잡습니다
- [cmd.runtet:37-53](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:37)
  에서 cube mode용 `cmds.start.t5.26a`를 선택합니다
- [cmd.runtet:95-109](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:95)
  에서 Cuprite cube 경로를 바인딩합니다
- [cmds.start.t5.26a:54-89](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54)
  에서 legacy group strategy를 정의합니다
- [cmds.start.t5.26a:94-117](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:94)
  에서 group/case 디렉터리를 바인딩합니다
- [cmds.start.t5.26a:129-136](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:129)
  에서 `mode cube`와 `../cube/cuprite.95.cal.rtgc.v`를 지정합니다

### Python Cuprite 경로

주요 Python entry point:

- [backend/app/presets.py:107-114](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/presets.py:107)
  가 Cuprite dataset과 ENVI 경로를 등록합니다
- [backend/app/data.py:139-187](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/data.py:139)
  가 ENVI header parse, memmap load, invalid-pixel sanitize를 담당합니다
- [backend/app/data.py:238-260](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/data.py:238)
  가 실제 `DatasetBundle`을 로드합니다
- [backend/app/main.py:49-67](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/main.py:49)
  가 `POST /api/analyze`를 노출합니다
- [backend/app/engine.py:176-228](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:176)
  에서 `run_analysis`가 unlabeled + `legacy_external_convolved` branch로 들어갑니다
- [backend/app/engine.py:238-255](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:238)
  에서 disabled group/case filter와 전 픽셀 scoring을 수행합니다
- [backend/app/engine.py:323-335](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:323)
  에서 `quicklook.png`, `classification.png`, `confidence.png`, `analysis_arrays.npz`를 씁니다
- [backend/app/advanced.py:74-104](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/advanced.py:74)
  에서 `fit.png`, `depth.png`, `fd.png`를 씁니다
- [backend/app/engine.py:337-369](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:337)
  에서 `metadata.json`을 쓰고 캐시를 warm-up 합니다
- [backend/app/engine.py:431-507](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:431)
  에서 pixel-level `fit_value`, `depth_value`, `fd_value`, `feature_diagnostics`를 계산합니다
- [backend/app/advanced.py:107-212](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/advanced.py:107)
  에서 legacy title ranking, inferred group/case, interactive pixel interpretation을 만듭니다

## 실제 Cuprite 픽셀 두 개

이 값들은 실제 로컬 Cuprite run에서 다음 설정으로 뽑았습니다.

- `dataset_name = cuprite1995`
- `scene_name = Cuprite 1995`
- `analysis_mode = legacy`
- `reference_source = legacy_external_convolved`
- `force_unlabelled = true`

### 요약 표

| 픽셀 | Top title | Inferred group | Inferred case | Confidence | Fit | Depth | FD |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `(91, 343)` | `Calcite+Dolomite.5 AMX8 s06av18a=b` | `2 to 2.5-micron region narrow` | `ep-chlor-cal` | `0.8514` | `0.9611` | `0.6869` | `0.6602` |
| `(381, 313)` | `Calcite+Dolomite.5 AMX8 s06av18a=b` | `2 to 2.5-micron region narrow` | `ep-chlor-cal` | `0.8117` | `0.9627` | `0.5852` | `0.5634` |

### Pixel A: `(91, 343)`

현재 Python output:

- top title: `Calcite+Dolomite.5 AMX8 s06av18a=b`
- expected group: `2 to 2.5-micron region narrow`
- expected case: `ep-chlor-cal`
- `fit = 0.9611`
- `depth = 0.6869`
- `fd = 0.6602`

가장 중요한 feature window:

| Window | Reference depth | Observed depth | Local fit | Local FD |
| :--- | ---: | ---: | ---: | ---: |
| `1332.06 - 1361.94 - 1391.82 nm` | `3.0670` | `2.2656` | `0.9291` | `0.7155` |
| `1869.60 - 1889.95 - 1920.09 nm` | `0.1309` | `0.0717` | `0.8721` | `0.5549` |
| `1391.82 - 1421.70 - 1451.58 nm` | `0.0886` | `0.1051` | `0.9740` | `0.8087` |
| `2170.38 - 2200.31 - 2230.22 nm` | `0.0510` | `0.0621` | `0.9977` | `0.8024` |
| `1910.05 - 1940.18 - 1970.28 nm` | `0.0485` | `0.0000` | `0.9327` | `0.3438` |

해석:

- 전체 스펙트럼 shape는 winning prototype과 매우 잘 맞습니다
- depth score가 fit보다 낮으므로, shape 적합도에 비해 absorption-strength 적합도는 덜 강합니다
- 가장 강한 local evidence는 `1.33-1.45 um`, `2.17-2.23 um` 부근입니다
- 그 내부 spectral evidence를 바탕으로 Python legacy-external ranking이 `group 2`, `case 6`으로 매핑합니다

### Pixel B: `(381, 313)`

현재 Python output:

- top title: `Calcite+Dolomite.5 AMX8 s06av18a=b`
- expected group: `2 to 2.5-micron region narrow`
- expected case: `ep-chlor-cal`
- `fit = 0.9627`
- `depth = 0.5852`
- `fd = 0.5634`

가장 중요한 feature window:

| Window | Reference depth | Observed depth | Local fit | Local FD |
| :--- | ---: | ---: | ---: | ---: |
| `1332.06 - 1361.94 - 1391.82 nm` | `2.9453` | `3.3811` | `0.9638` | `0.8313` |
| `1879.90 - 1910.05 - 1940.18 nm` | `0.3649` | `0.5198` | `0.7922` | `0.5184` |
| `402.54 - 431.71 - 460.99 nm` | `0.0801` | `0.0411` | `0.9912` | `0.6098` |
| `1401.78 - 1431.66 - 1461.54 nm` | `0.0475` | `0.1050` | `0.9802` | `0.2929` |
| `2170.38 - 2200.31 - 2230.22 nm` | `0.0376` | `0.0236` | `0.9979` | `0.6885` |

해석:

- overall shape fit은 다시 강합니다
- depth agreement는 Pixel A보다 약하므로 `FD`도 `0.6602 -> 0.5634`로 떨어집니다
- broad `group 2 -> case 6` 경로는 동일하게 살아남지만, feature-level strength는 동일하지 않습니다
- 즉 같은 legacy explanation으로 들어가더라도 픽셀마다 local feature balance가 다를 수 있음을 보여 줍니다

## 이 두 픽셀에서 `group 통과 -> case 진입`을 어떻게 읽어야 하나

현재 Python 경로 기준으로 두 픽셀 모두:

1. 가장 강한 legacy external bucket이 `group 2`
2. case bucket 중 가장 강한 것이 `case 6 = ep-chlor-cal`
3. 그 bucket 안의 top historical title이 `Calcite+Dolomite.5 AMX8 s06av18a=b`

입니다.

이게 곧 legacy binary가 “Pixel A가 case 6으로 들어갔다”고 per-pixel branch trace를 남겼다는 뜻은 아닙니다.

정확히는:

- 현재 Python 포트가 clicked pixel에 대해 가장 plausible한 legacy-style branch를 재구성하고
- 그 재구성 결과가 shipped legacy Cuprite output의 material family와 잘 맞는다는 뜻입니다

특히 아래 디렉터리와 잘 연결됩니다.

- [results.group.2um](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.group.2um)
- [results.case.ep-cal-chl](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.case.ep-cal-chl)

## 이 두 픽셀과 가장 가까운 legacy 파일 family는 무엇인가

shipped legacy 예제는 “pixel `(91, 343)`은 파일 X를 골랐다” 같은 browser-ready JSON을 주지 않습니다.

대신 scene-level product family를 줍니다.

- group-level browse/result family인 `results.group.2um`
- case-level browse/result family인 `results.case.ep-cal-chl`
- summary table인 [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1)

현재 두 픽셀에 가장 가까운 legacy family는 다음과 같습니다.

| Python 추론 | 가장 가까운 shipped legacy family | 이유 |
| :--- | :--- | :--- |
| `group = 2 to 2.5-micron region narrow` | `results.group.2um` | narrow `2-2.5 um` mineral-family output이 모여 있는 디렉터리이기 때문 |
| `case = ep-chlor-cal` | `results.case.ep-cal-chl` | epidote-chlorite-calcite follow-on output이 모여 있는 디렉터리이기 때문 |
| top title `Calcite+Dolomite.5 ...` | `case.ep-cal-chl/calcite.fd.gz`와 carbonate 계열 `results.group.2um` overlay | legacy Cuprite tree 안에 calcite/carbonate 스타일 output이 정확히 그 branch에 존재하기 때문 |

## 두 픽셀의 Fit/Depth/FD는 어떻게 읽어야 하나

현재 Python 해석 기준으로:

- 두 픽셀 모두 `Fit`이 높아서 overall shape는 winning prototype과 잘 맞습니다
- `Depth`는 `Fit`보다 낮아서 absorption-feature strength match는 덜 완벽합니다
- `FD`는 둘을 동시에 요구하는 gate입니다. Pixel A가 Pixel B보다 더 강한 이유는 depth agreement가 더 낫기 때문입니다

이 문서가 한 픽셀이 아니라 두 픽셀을 쓰는 이유도 여기 있습니다.

- 두 픽셀은 같은 broad group/case branch를 공유하지만
- feature level에서는 동일하지 않습니다

## legacy Cuprite output과 Python Cuprite output이 실제로 같은가

짧게 말하면:

- `질적으로 연관됨`: 예
- `바이트 단위 / 파일 단위로 동일함`: 아니오

### 비슷한 점

- 같은 Cuprite scene family
- 같은 broad legacy interpretation vocabulary
- `group`, `case`, `fit`, `depth`, `fd`라는 개념 자체
- 두 픽셀 모두 carbonate / epidote-chlorite-calcite search neighborhood로 들어간다는 점

### 다른 점

- legacy Tetracorder는 큰 hierarchical output tree를 만듭니다
- `py-tetracorder`는 compact scene-oriented output folder를 만듭니다
- legacy output은 material-map family와 browse product 중심입니다
- Python output은 interactive scene map과 on-demand pixel diagnostics 중심입니다
- 현재 Python 경로는 scene-local clustering + legacy-title ranking layer를 사용합니다
- 현재 Python 경로는 original legacy binary와 command stream을 byte-equivalent하게 재생하지는 않습니다

### 실전 결론

현재 Python 포트는 이 두 Cuprite 픽셀에 대해:

- broad legacy interpretation path는 유지하고
- 그것을 modern interactive form으로 노출하지만
- original legacy Cuprite run의 exact output tree나 exact numeric internals를 그대로 복제한 상태는 아닙니다

즉 분석 도구로는 충분히 유용하지만, 아직 strict one-to-one recreation이라고 쓰면 과장입니다.

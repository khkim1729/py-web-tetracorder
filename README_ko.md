# py-tetracorder

빠른 문서 이동:

- [README](README.md)
- [Winning Prototype 상세 해설 (English)](reports/winning_prototype_deep_dive.md)
- [Winning Prototype 상세 해설 (Korean)](reports/winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (English)](reports/unlabelled_external_library_workflow.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (Korean)](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary (English)](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary (Korean)](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough (English)](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough (Korean)](reports/legacy_benchmark_58class_walkthrough_ko.md)
- [Cuprite 두 픽셀 Group/Case Walkthrough (English)](reports/cuprite_two_pixel_group_case_walkthrough.md)
- [Cuprite 두 픽셀 Group/Case Walkthrough (Korean)](reports/cuprite_two_pixel_group_case_walkthrough_ko.md)
- [Legacy Tetracorder 명세서 CSV](reports/specs/legacy_tetracorder_spec.csv)
- [py-tetracorder 명세서 CSV](reports/specs/py_tetracorder_spec.csv)
- [Legacy vs py 비교 CSV](reports/specs/legacy_vs_py_comparison.csv)
- [Legacy vs py 비교 요약](reports/specs/legacy_vs_py_comparison.md)

`py-tetracorder`는 레거시 `spectroscopy-tetracorder` 시스템을 Python과 웹 UI 중심으로 다시 구성한 프로젝트입니다.

레거시 코드베이스는 RATFOR/Fortran/C 기반의 대규모 전문가 시스템(expert system)입니다. 이 저장소는 그 구현을 바이트 단위로 그대로 복제하는 것이 아니라, 실제 사용자가 가장 필요로 하는 워크플로를 현대적인 Python 서비스와 브라우저 UI로 옮기는 것을 목표로 합니다.

현재 이 저장소는 다음을 제공합니다.

- 장면 로딩, 분석, 메트릭 계산, 픽셀 질의를 위한 FastAPI 백엔드
- 데이터셋 선택, 결과 시각화, GT 비교, 스펙트럼 비교를 위한 React UI
- 외부 포트 `25023` 기반 Docker Compose 배포
- 스크립트 자동화를 위한 CLI/API
- 반복 분석과 픽셀 클릭을 빠르게 하기 위한 RAM 기반 데이터셋 캐시
- `Run analysis` 직후 결과 배열과 legacy library 캐시를 미리 데워 첫 픽셀 클릭 지연을 줄이는 구조
- 레거시 `.r`/command/setup 파일을 이 저장소 안에서 바로 열어볼 수 있게 하는 `legacy_reference/` mirror

현재 호스트의 공개 URL:

- `http://gnew-office.tplinkdns.com:25023/`
- GitHub 저장소: `https://github.com/khkim1729/py-web-tetracorder.git`

## 목차

- [현재 UI 레이아웃](#현재-ui-레이아웃)
- [추가된 Mars external-source scenes](#추가된-mars-external-source-scenes)
- [UI 스크린샷](#ui-스크린샷)
- [저장소 역할](#저장소-역할)
- [레거시 `spectroscopy-tetracorder`가 하는 일](#레거시-spectroscopy-tetracorder가-하는-일)
- [기능 매트릭스: legacy vs current `py-tetracorder`](#기능-매트릭스-legacy-vs-current-py-tetracorder)
- [`py-tetracorder` 동작 방식](#py-tetracorder-동작-방식)
- [`Legacy-style predictions` 읽는 법](#legacy-style-predictions-읽는-법)
- [Cuprite 1995: legacy group/case 워크플로와 산출물](#cuprite-1995-legacy-groupcase-워크플로와-산출물)
- [논문 기준 Tetracorder의 group/case/score 해석](#논문-기준-tetracorder의-groupcasescore-해석)
- [입력과 출력 차이](#입력과-출력-차이)
- [Winning Prototype 상세 해설 (English)](reports/winning_prototype_deep_dive.md)
- [Winning Prototype 상세 해설 (Korean)](reports/winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (English)](reports/unlabelled_external_library_workflow.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (Korean)](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary (English)](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary (Korean)](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough (English)](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough (Korean)](reports/legacy_benchmark_58class_walkthrough_ko.md)
- [Cuprite 두 픽셀 Group/Case Walkthrough (English)](reports/cuprite_two_pixel_group_case_walkthrough.md)
- [Cuprite 두 픽셀 Group/Case Walkthrough (Korean)](reports/cuprite_two_pixel_group_case_walkthrough_ko.md)
- [Legacy Tetracorder 명세서 CSV](reports/specs/legacy_tetracorder_spec.csv)
- [py-tetracorder 명세서 CSV](reports/specs/py_tetracorder_spec.csv)
- [Legacy vs py 비교 CSV](reports/specs/legacy_vs_py_comparison.csv)
- [Legacy vs py 비교 요약](reports/specs/legacy_vs_py_comparison.md)
- [웹 앱](#웹-앱)
- [포트 참고](#포트-참고)

## 현재 UI 레이아웃

현재 UI는 단일 정적 맵 페이지가 아니라, 전체 분석 워크스페이스 형태로 구성되어 있습니다.

- 상단 네비게이션 바: 라이브 앱과 저장소로 빠르게 이동
- 왼쪽 제어 레일: 데이터셋 선택, 장면 선택, 쉬운 모드/레거시 모드, 처리 필터
- 중앙 분석 영역: classification map과 장면 산출물
- 오른쪽 해석 레일: 실행 메트릭과 픽셀 단위 해석
- 좌측 상단에 dataset / scene / `Run analysis`가 바로 보이는 `Run Setup` 패널
- `Classification Map` 위로 끌어올린 `Quicklook` 패널과, 그 오른쪽에 고정된 `Spectrum + Ratio` 패널
- `Confidence`, `Fit`, `Depth`, `FD`를 더 크게 비교할 수 있는 `Scene products` spotlight 패널
- `0007_everest_rededge_shift_position.png` 스타일을 참고한 `Red-edge Shift` 장면 산출물 패널
- 같은 픽셀 마커를 유지한 채 `Fit`, `Depth`, `FD`를 나란히 보는 `Compare mode`

이 구조의 목적은 사용자가 화면을 계속 바꾸지 않고도 분석 실행, 장면 확인, 픽셀 해석을 한 번에 수행하게 하는 것입니다.

현재 legacy source mirror 상태:

- `legacy_reference/spectroscopy-tetracorder/` 아래에 레거시 저장소의 text/command/header 파일 `4,354개`를 mirror함
- mirror 전체 크기는 약 `83 MB`
- 무거운 binary result raster와 대형 비소스 산출물은 의도적으로 제외함
- 그래서 레거시 `.r`/RATFOR 로직, command file, Cuprite setup tree, convolved-library setup 파일을 이 저장소 안에서 직접 추적 가능함

최근 UI 단순화 항목:

- `Legacy default`가 이제 기본 분석 경로
- `Modern evaluation`은 labelled benchmark scoring을 위한 선택형 버튼 모드
- `Simple` 모드: 빠르게 보기 위한 4-group / 4-case 제어
- `Legacy` 모드: historical group/case catalog 전체 노출
- `Disable groups`, `Disable cases` 각각에 show/hide 토글 추가
- 필터 체크박스 클릭 시 매번 `Run analysis`를 누르지 않아도 자동 반영 가능
- 같은 요청 조합은 RAM 기반 데이터셋 캐시와 분석 결과 재사용으로 더 빠르게 처리
- 분석이 끝나면 결과 배열과 parsed legacy external-library catalog를 미리 warm-up 해서 첫 픽셀 클릭도 더 빠르게 처리
- `Fit`, `Depth`, `FD`는 이제 더 큰 탭형 spotlight view와 해석 설명을 통해 직접 비교 가능
- 클릭한 픽셀 marker가 Classification, GT Segmentation, Quicklook, Confidence, Fit, Depth, FD에 동시에 연동
- `Panel size` 제어로 주요 맵/산출물 패널을 더 작게 줄일 수 있음
- `Legacy external`에는 workflow 설명 카드와 `Force unlabeled legacy execution` 옵션이 추가되어 old external-library-first 경로에 가장 가까운 현재 Python 실행 경로를 선택할 수 있음
- `Ctrl + Click`으로 여러 픽셀을 누적 선택하고, 색상별로 스펙트럼과 group/case breakdown을 나란히 비교할 수 있음
- `Shift + Click`으로 두 번째 2-pixel ratio pair를 만들 수 있어, 지구과학 해석 관점에서 ratio 두 개를 같은 `Spectrum` 패널에서 비교할 수 있음
- `Spectrum` 패널 아래에 wavelength 기준 `Pixel 2 / Pixel 1` ratio chart가 추가됨
- `Spectrum` / `Ratio` 차트는 이제 wheel zoom이 차트 내부에서만 동작하고, 선이 도화지 밖으로 튀어나오지 않으며, 좌클릭 drag pan과 double-click reset도 지원
- `Classification Map` 오른쪽에 `Color Guide` 패널이 추가되어, reference pixel 색과 현재 분류 맵의 categorical class / cluster 색을 함께 읽을 수 있음
- Mars source scene에는 `Mars Scene Atlas` 미니맵이 추가되어 각 CRISM scene이 Mars의 어디쯤인지 대략적으로 확인 가능
- Mars 픽셀 클릭 시 `MRO CRISM Type Spectra Library` 기반 ratio 해석 reference도 추천되어, denominator-aware follow-up 해석이 가능
- `Group / Case Breakdown` 패널은 이제 internal scene class 대신 각 active legacy group / case bucket에서 가장 높은 historical external-library title을 보여 주도록 정리됨
- score 설명 토글에서 현재 legacy-external UI가 쓰는 휴리스틱 수식 자체를 볼 수 있음
- 최상단 hero card는 이제 기본적으로 `Tetracorder-style interpretation`으로 보이며, `fit / depth / fd`를 먼저 보여 주고 Python 휴리스틱 rank는 버튼을 눌렀을 때만 병기됨

최근 크리티컬 수정 사항:

- container 재생성 뒤 public `25023` 서비스가 `502`를 내던 문제는 nginx가 stale Docker IP를 들고 있던 것이 원인이었고, proxy upstream resolution 변경으로 해결
- 클릭 픽셀이 바뀌어도 `Legacy external candidates`가 고정되어 보이던 문제는 clicked-pixel feature cue와 current top internal scene match hint를 함께 쓰도록 바꿔 해결
- legacy group/case row가 benchmark dataset class와 섞여 보여서 헷갈리던 문제는 historical external-library title 우선 구조와 empty-bucket 설명 추가로 정리

## 추가된 Mars external-source scenes

이제 앱에는 `Mars CRISM External Sources`라는 Mars 전용 데이터셋 묶음도 추가되어 있습니다.

이 묶음에는 legacy-style external-library-first 경로를 시험하기 위한 무라벨 CRISM MTRDR sample scene 7개가 현재 로컬에서 사용 가능하게 들어 있습니다.

| UI scene 이름 | UI에 표시되는 source portal | Product ID | 로컬 폴더 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| `PDS \| HRS00002847 IF173J` | `PDS Geosciences` | `hrs00002847_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00002847_if173j_mtr3` | PDS Geosciences archive에서 직접 가져온 CRISM MTRDR hyperspectral cube |
| `PDS \| HRS00003B3C IF173J` | `PDS Geosciences` | `hrs00003b3c_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00003b3c_if173j_mtr3` | UI에서 더 넓은 Mars 지역을 보기 위해 추가로 미러링한 PDS scene |
| `ODE \| HRS00002F45 IF174J` | `Mars ODE` | `hrs00002f45_07_if174j_mtr3` | `data/mars_crism_sources/ode_hrs00002f45_if174j_mtr3` | ODE catalog에서 고른 뒤 linked public CRISM file을 로컬에 미러링한 scene |
| `ODE \| HRS00003CBC IF173J` | `Mars ODE` | `hrs00003cbc_07_if173j_mtr3` | `data/mars_crism_sources/ode_hrs00003cbc_if173j_mtr3` | 다른 Mars 지역 비교를 위해 추가한 ODE 그룹 scene |
| `JHU \| HRS00002F4D IF174J` | `Johns Hopkins CRISM` | `hrs00002f4d_07_if174j_mtr3` | `data/mars_crism_sources/jhu_hrs00002f4d_if174j_mtr3` | JHU reference를 따라 로컬에 미러링한 sample scene |
| `JHU \| HRS00003E82 IF177J` | `Johns Hopkins CRISM` | `hrs00003e82_07_if177j_mtr3` | `data/mars_crism_sources/jhu_hrs00003e82_if177j_mtr3` | 더 넓은 Mars browse를 위한 추가 JHU-referenced scene |
| `PDS \| HRS00003E89 IF173J` | `PDS Geosciences` | `hrs00003e89_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00003e89_if173j_mtr3` | Mars coverage를 넓히기 위해 추가한 PDS targeted scene |

중요한 점:

- 사용자가 준 `HiRISE PDS` 페이지는 broad archive portal이며, 주로 HiRISE JP2 RDR 같은 image product를 노출합니다
- `py-tetracorder`는 의미 있는 spectral matching을 하려면 hyperspectral cube가 필요합니다
- 그래서 이번 `PDS` sample은 3-band HiRISE browse image가 아니라 PDS Geosciences에 공개된 CRISM MTRDR hyperspectral cube를 사용합니다

이 scene들이 UI에서 보이는 방식:

- 기본적으로 무라벨 장면이므로 앱은 자동으로 `Legacy default`를 우선 사용합니다
- `Reference source`는 `Legacy external`로 강제됩니다
- `Force unlabeled legacy execution`도 켜집니다
- scene selector는 `PDS | ...`, `ODE | ...`, `JHU | ...`처럼 source prefix가 보이게 정리되었습니다
- `Mars Scene Atlas` 미니맵은 현재 로컬에 있는 CRISM scene들의 대략적 중심 좌표를 Mars 위에 찍어 보여 줍니다
- atlas의 점과 오른쪽 scene list는 클릭 가능해서, 미니맵 자체가 scene selector 역할도 합니다
- ENVI `data ignore value` 픽셀은 quicklook stretch, clustering, confidence, scene-product 생성 전에 마스킹하여 맵이 거의 검정색이나 binary image처럼 무너지는 문제를 줄였습니다
- `Real pixel label`은 보통 `없음`으로 나타납니다
- 사용자가 집중해서 볼 핵심 산출물은 `Classification Map`, `Quicklook`, `Confidence`, `Fit`, `Depth`, `FD`, 그리고 `Legacy-style predictions` 카드입니다
- Mars pixel을 클릭하면 `MRO CRISM Type Spectra Library` 기반 follow-up reference도 함께 추천되며, 여기서는 CRISM ratioed I/F가 “같은 observation, 같은 detector column 안의 spectrally bland local denominator”를 쓴다는 점을 UI에서 바로 설명합니다

실전적으로는:

- 이 Mars scene들은 Python 포트가 실제 public CRISM cube를 로드하고, quicklook을 만들고, scene-local cluster를 만들고, 클릭한 픽셀에 legacy-style external-library title을 붙일 수 있는지를 시험하는 데 유용합니다
- GT 기반 accuracy scorecard를 보는 benchmark scene이라기보다 exploratory spectral-interpretation scene으로 읽는 것이 맞습니다
- 세 entry 모두 무라벨 public CRISM cube이므로, labelled benchmark path가 아니라 legacy external path를 시험하는 데 적합합니다

## Fit / Depth / FD의 의미

- `Fit`
  전체 스펙트럼 적합도입니다. 모든 밴드에 걸쳐 픽셀 스펙트럼이 winning prototype의 전체적인 모양을 얼마나 잘 따르는지를 봅니다.
- `Depth`
  진단 흡수 특징 적합도입니다. continuum-style absorption feature가 기대한 강도로 나타나는지를 더 강조합니다.
- `FD`
  결합 적합도입니다. fit과 depth를 곱한 값으로, 전체 모양과 핵심 흡수 특징이 모두 잘 맞는 픽셀을 밝게 보여 줍니다.

함께 읽는 법:

- `Fit`은 밝고 `Depth`는 약함: 전체 곡선 모양은 비슷하지만 핵심 흡수 특징이 충분히 강하지 않음
- `Depth`는 밝고 `Fit`은 약함: 일부 국소 흡수 특징은 비슷하지만 전체 스펙트럼은 덜 맞음
- `FD`가 밝음: 두 조건이 동시에 잘 맞는 가장 깔끔한 매칭 후보

## Winning prototype의 의미

`py-tetracorder`에서 `winning prototype`은 현재 분석 실행이 내부적으로 만든 prototype library 안에서, 클릭한 픽셀에 대해 가장 높은 점수를 받은 단일 기준 스펙트럼을 뜻합니다.

도식과 그래프 읽는 법까지 포함한 더 자세한 문서는 다음을 참고하십시오.

- [Winning Prototype 상세 해설 (English)](reports/winning_prototype_deep_dive.md)
- [Winning Prototype 상세 해설 (Korean)](reports/winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (English)](reports/unlabelled_external_library_workflow.md)
- [무라벨 장면과 외부 라이브러리 워크플로 (Korean)](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary (English)](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary (Korean)](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough (English)](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough (Korean)](reports/legacy_benchmark_58class_walkthrough_ko.md)

더 구체적으로 말하면:

- 백엔드는 선택된 데이터셋의 labelled support pixel들에서 시작합니다
- 각 class를 하나의 평균 곡선으로만 줄이지 않고, labelled pixel들에서 실제 스펙트럼 여러 개를 샘플링합니다
- 샘플링된 각 스펙트럼은 독립적인 reference entry로 따로 저장됩니다
- 이 저장된 reference entry 집합이 내부 prototype library를 이룹니다
- 장면의 모든 픽셀은 이 prototype library와 비교됩니다
- 그중 blended score가 가장 높은 prototype이 그 픽셀의 `winning prototype`이 됩니다

즉 winning prototype은:

- 클릭한 픽셀 자체가 아니고
- 단순 class 평균도 아니며
- class 이름만 가리키는 것도 아니고
- 현재 실행에서 실제로 최고 점수를 낸 기준 스펙트럼 그 자체입니다

왜 중요한가:

- 주황색 `Clicked pixel` 곡선은 그 위치에서 실제로 측정된 장면 스펙트럼입니다
- 파란색 `Winning prototype` 곡선은 모델이 그 측정을 가장 잘 설명한다고 판단한 내부 기준 스펙트럼입니다
- 두 곡선의 차이를 보면 예측이 설득력 있는지, 대충만 비슷한지, 아니면 어긋나는지 사용자가 직접 판단할 수 있습니다

같은 class에 prototype이 여러 개 있을 수 있는 이유:

- `Wheat`, `Soybean`, `Asphalt`, `Trees` 같은 class도 스펙트럼이 완전히 균일하지 않습니다
- 조명, 혼합, 지역적 화학 조성, 수분, class 내부 변동성 때문에 곡선이 달라질 수 있습니다
- class마다 실제 stored spectrum을 여러 개 유지하면, class당 평균 하나만 쓰는 방식보다 훨씬 덜 취약합니다

이 때문에 `Top library matches`에 같은 class 이름이 여러 번 나올 수도 있습니다. 같은 class에 속한 서로 다른 reference spectrum들이 모두 높은 점수를 받을 수 있고, 그중 최고 점수를 받은 것이 해당 픽셀의 winning prototype이 됩니다.

## `Legacy-style predictions` 읽는 법

UI를 `Legacy external` 모드로 두면, 최상단 hero 카드에 클릭한 픽셀별 legacy 스타일 요약이 나옵니다. 현재 기본 UI에서는 이 카드가 `Tetracorder-style interpretation` 형태로 먼저 보이고, Python 휴리스틱 rank는 사용자가 `Show Python heuristic` 버튼을 눌렀을 때만 추가로 펼쳐집니다. 예시는 아래와 같습니다.

```text
Pixel 1 (91, 343) 5.000
Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=1

Real pixel label 없음 | Legacy cluster Legacy candidate cluster 1 | Internal winning cluster 1
```

이 카드는 사실 서로 다른 세 가지 이름 체계를 한 줄에 묶어서 보여줍니다.

1. old legacy 외부 spectral library의 material title
2. 현재 Python run이 scene 내부에서 만든 cluster 이름
3. benchmark 데이터셋이 갖고 있는 실제 GT label

### 각 항목의 의미

| UI 항목 | 예시 | 의미 |
| :--- | :--- | :--- |
| `Pixel 1 (91, 343)` | `Pixel 1 (91, 343)` | 현재 비교 세트에서 첫 번째로 선택된 픽셀이고, 좌표는 `(x=91, y=343)`입니다. `Ctrl + Click`을 하면 여러 픽셀이 색깔별로 추가됩니다. |
| 점수 | `5.000` | 현재 Python `legacy external` 경로가 계산한 최고 호환 점수입니다. 확률이 아니라 휴리스틱 점수입니다. |
| legacy title | `Calcite+Dolomite.5 AMX8 s06av18a=b` | 파싱된 historical convolved external library 안에서 이 픽셀에 대해 가장 그럴듯하다고 판단된 material title입니다. |
| `group=...` | `2 to 2.5-micron region narrow` | 해당 title이 속한 legacy spectral group입니다. vegetation, water/ice, carbonate/clay 같은 큰 expert-system 계열을 뜻합니다. |
| `case=...` | `ep-chlor-cal` | 해당 title이 속한 legacy case입니다. group보다 더 좁은 해석 템플릿입니다. |
| `cluster=1` | `cluster=1` | 현재 run이 scene 내부에서 비지도 clustering으로 만든 internal cluster ID입니다. |
| `Real pixel label ...` | `Real pixel label Soybean-notill` 또는 `없음` | benchmark 데이터셋이 해당 픽셀에 실제로 부여한 GT class 이름입니다. Cuprite처럼 무라벨 장면은 `없음`으로 나옵니다. |
| `Legacy cluster ...` | `Legacy candidate cluster 1` | backend가 internal unlabeled cluster에 붙여준 문자열 이름입니다. |
| `Internal winning cluster ...` | `Internal winning cluster 1` | 같은 cluster를 숫자로 표현한 것입니다. 현재 구현에서는 `Legacy cluster`와 같은 대상을 문자열/숫자 두 형식으로 보여줍니다. |

### cluster는 어떻게 만들어지나

`Legacy external` 경로에서는 GT 기반 prototype을 만들지 않고도 분석을 돌릴 수 있습니다. 이때는 먼저 scene 내부에서 비지도 reference set을 만들고, 그 위에 legacy external title을 해석용으로 얹습니다.

현재 구현은 [backend/app/engine.py](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:78) 에서 다음 순서로 진행합니다.

- image cube를 `pixel x band` 2D 행렬로 펼침
- scene에서 최대 `8000`개 스펙트럼을 샘플링
- `MiniBatchKMeans` 실행
- 기본값으로 `12`개 cluster 사용
- 각 cluster center를 internal prototype으로 저장
- cluster ID를 `1, 2, ..., N`으로 부여
- UI에서는 `Legacy candidate cluster 1`, `Legacy candidate cluster 2`처럼 이름을 붙임

이 말은 곧 다음을 의미합니다.

- `cluster`는 scene-local 개념이지 전역 물질 class가 아닙니다
- 기본 run에서는 대체로 `12`개 cluster가 생기지만, 유효 스펙트럼 수가 적으면 더 적게 생길 수 있습니다
- 서로 다른 픽셀이 같은 cluster에 들어갈 수 있습니다
- 서로 다른 benchmark GT class도 스펙트럼이 비슷하면 같은 internal cluster로 묶일 수 있습니다

즉 `cluster=4`는 "legacy library의 4번 물질"이 아니라 "이번 Python run이 만든 네 번째 scene cluster"라는 뜻입니다.

### 왜 `Real pixel label`과 legacy title이 다를 수 있나

benchmark GT ontology와 legacy Tetracorder external-library ontology는 다릅니다.

예를 들면:

- benchmark GT는 `Soybean-notill`, `Painted metal sheets`, `Water` 같은 land-cover 계열 이름을 씁니다
- legacy title은 `Fir_Tree IH91-2`, `Calcite+Dolomite.5 AMX8`, `Red_Coated_Algea_Water RCAW1` 같은 spectroscopy 중심 이름을 씁니다

그래서:

- GT label은 "이 픽셀이 benchmark에서 무엇으로 주석되었는가"를 말하고
- legacy title은 "현재 legacy external 휴리스틱 ranking에서 어떤 historical library title이 가장 그럴듯한가"를 말합니다

둘은 일치할 수도 있고, 부분적으로만 맞을 수도 있고, 꽤 다를 수도 있습니다.

### 점수는 어떻게 계산되나

화면에 보이는 점수는 [backend/app/legacy_external.py](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/legacy_external.py:184) 에서 아래 식으로 계산됩니다.

```text
score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus
```

각 항의 의미:

- `token_hits`
  클릭한 픽셀의 주요 feature window에서 추정한 diagnostic token이 historical title 문자열 안에 몇 개 들어있는지
- `hint_hits`
  현재 internal scene-match 힌트에서 뽑은 keyword가 title 문자열과 얼마나 겹치는지
- `group_bonus`
  candidate title의 group이 현재 픽셀의 inferred group과 같으면 `+2`
- `case_bonus`
  candidate title의 case가 현재 픽셀의 inferred case와 같으면 `+1`

읽는 법:

- `0.000`
  해당 bucket 안에서는 1등이지만 token/hint overlap도 없고 group/case bonus도 없다는 뜻입니다
- `3.000`
  흔히 `group_bonus = 2`, `case_bonus = 1`만 들어간 경우입니다
- `5.000`, `5.500`, `6.000`
  group/case bonus에 더해 token 또는 hint overlap이 일부 들어간 경우가 많습니다

따라서 이 점수는 `확률`이 아니라 `legacy-style heuristic compatibility score`로 읽어야 합니다.

### 그러면 최상단 `Legacy-style predictions`는 Fit / Depth를 반영하나

짧게 답하면:

- `직접적으로는 아니다`
- `완전히 무관한 것도 아니다`

정확히는 아래처럼 읽어야 합니다.

#### 1. 최상단 카드의 title / group / case / score

예를 들어:

```text
Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=11

Real pixel label 없음 | Legacy cluster Legacy candidate cluster 11 | Internal winning cluster 11
```

여기서:

- `Calcite+Dolomite.5 ...`
- `group=...`
- `case=...`
- 카드에 같이 보이는 `5.000` 같은 점수

는 `legacy external` 경로의 Python 휴리스틱 ranking 결과입니다.

즉 이 카드는 기본적으로:

- historical external-library title 후보를 뽑고
- 그 title을 group/case 문맥에 넣어 설명하고
- `score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus`

로 정렬한 결과를 보여 줍니다.

따라서 최상단 카드의 `score`는:

- 원 논문 `fit`이 아니고
- 원 논문 `depth`도 아니며
- `fd`도 아닙니다.

#### 2. 그럼 Fit / Depth / FD는 어디에 반영되나

`Fit`, `Depth`, `FD`는 scene product와 pixel-level spectral matching 쪽에 반영됩니다.

- `Fit` 패널:
  clicked pixel과 winning prototype의 전체 스펙트럼 모양이 얼마나 맞는지
- `Depth` 패널:
  핵심 흡수 특징의 세기가 얼마나 맞는지
- `FD` 패널:
  fit와 depth를 결합한 결과

즉:

- `Fit / Depth / FD`는 `scene-local spectral match quality`
- 최상단 `Legacy-style predictions`는 `legacy external title explanation`

에 더 가깝습니다.

#### 3. 그럼 완전히 분리된 건가

완전히 독립된 것도 아닙니다.

현재 구현에서는 pixel 분석 과정에서:

- scene 내부 cluster / winning prototype / top internal match
- clicked pixel의 주요 feature window

를 먼저 보고,

그 다음 그 결과를 힌트로 써서:

- 어떤 historical legacy title이 제일 그럴듯한지

를 외부 라이브러리 쪽에서 다시 ranking 합니다.

그래서 간접적으로는:

- clicked pixel의 실제 spectral behavior
- internal winning cluster
- 내부 spectral interpretation 결과

가 legacy title ranking에 영향을 줍니다.

하지만 최종적으로 최상단 카드에 보이는 `5.000` 자체는:

- `Fit` 수치 그 자체가 아니고
- `Depth` 수치 그 자체도 아니며
- 외부 title 설명용 Python 휴리스틱 점수입니다.

#### 4. 실전적으로 어떻게 읽어야 하나

가장 안전한 읽는 순서는 다음과 같습니다.

1. `Spectrum`, `Fit`, `Depth`, `FD`로
   그 픽셀이 내부적으로 얼마나 잘 맞는지 본다.
2. 그 다음 최상단 `Legacy-style predictions`로
   "이 스펙트럼을 legacy external title로 설명하면 어떤 historical material title이 제일 그럴듯한가"를 본다.
3. 두 결과가 같이 설득력 있으면 해석 신뢰도가 올라간다.
4. 둘이 어긋나면:
   internal spectral match는 강하지만 historical title mapping은 약한 경우일 수 있다.

즉 최상단 카드는:

- `정답 판정 점수판`이라기보다
- `legacy external naming explanation card`

로 읽는 것이 가장 정확합니다.

## Cuprite 1995: legacy group/case 워크플로와 산출물

Cuprite 1995 AVIRIS는 이 프로젝트에서 가장 좋은 변환 검증 예제입니다. 이유는 legacy `spectroscopy-tetracorder` 저장소가 이 장면에 대한 실제 historical Tetracorder 실행 결과를 함께 싣고 있기 때문입니다.

가장 직접적인 근거는 legacy 저장소 안에 이미 들어 있습니다.

- `spectroscopy-tetracorder/README.md`는 `cuprite95`가 NASA AVIRIS Cuprite 1995 apparent-surface-reflectance 데이터에 Tetracorder를 실행한 결과를 담고 있다고 설명합니다
- `spectroscopy-tetracorder/cuprite95/README-image-cube.txt`는 원본 image cube가 너무 커서 번들하지 않았고, historical USGS 배포 경로에서 `cuprite.95.cal.rtgc.intel.v`와 `.hdr`를 받으라고 안내합니다
- `spectroscopy-tetracorder/cuprite95/test5.26e1/AAAAA.readme.txt`는 그 디렉터리가 Cuprite 실행에 사용된 Tetracorder expert system과 support program을 담고 있다고 밝힙니다
- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a`가 Cuprite 실행의 top-level command file입니다

### 왜 Cuprite 1995가 가장 좋은 검증 장면인가

Cuprite는 단순히 광물 장면이라서 좋은 것이 아닙니다. legacy 저장소에서는 imaging-mode Tetracorder를 실제로 어떻게 운용했는지를 보여 주는 worked example입니다.

1. AVIRIS용 convolved spectral library 준비
2. Cuprite image cube를 Tetracorder에 연결
3. 장면 전체에 대해 broad first-pass spectral group 실행
4. 그 검색 결과에 대해 `fit`, `depth`, `fd` 산출물 생성
5. group 결과가 더 구체적인 판정을 요구하는 경우 follow-on `case` 분석 실행
6. browse product, group 결과, case 결과, combined result 디렉터리를 대량 생성

그래서 Cuprite는 legacy 시스템이 실제로 어떻게 돌아갔는지, 그리고 현재 Python 포트가 어디서부터 단순화되어 있는지를 설명하기에 가장 좋은 장면입니다.

### historical Cuprite command file이 보여 주는 것

historical Cuprite command file은 다음입니다.

- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a`

이 파일은 group 디렉터리와 case 디렉터리를 둘 다 명시적으로 정의합니다.

파일 안의 예:

- groups:
  - `==[DIRg1]group.1um/`
  - `==[DIRg2]group.2um/`
  - `==[DIRg3]group.veg/`
  - `==[DIRg4]group.1.5um-broad/`
  - `==[DIRg19]group.1.9um/`
  - `==[DIRg20]group.ree/`
- cases:
  - `==[DIRc1]case.red-edge/`
  - `==[DIRc2]case.veg.type/`
  - `==[DIRc6]case.ep-cal-chl/`
  - `==[DIRc7]case.carbonate-2feat/`

즉 `case`는 `group`과 같은 legacy expert-system stack 안에 존재하지만, 역할은 동일하지 않습니다.

### legacy Cuprite 실행에서 Group이 뜻하는 것

Cuprite 실행에서 `group`은 broad first-pass spectral search family입니다.

다음 같은 질문에 답하는 단계라고 보면 됩니다.

- 이 픽셀을 `1 um electronic-absorption` family에서 봐야 하는가
- `2 to 2.5 um narrow-feature` mineral signature가 있는가
- `vegetation detection` logic으로 처리하는 편이 맞는가
- `1.9 to 2.0 um water/ice` family에 가까운가

그래서 command file 주석에는 다음과 같은 group 정의가 들어 있습니다.

- `group 1`: electronic absorptions 1-micron region
- `group 2`: 2 to 2.5-micron region narrow
- `group 3`: vegetation detection
- `group 4`: broad absorptions in the 1.5-micron region
- `group 19`: 1.9-2 micron water and ice

핵심은 group이 곧 최종 물질명이라는 뜻이 아니라, broad spectral search lane이라는 점입니다.

### legacy Cuprite 실행에서 Case가 뜻하는 것

`case`는 group 단계에서 어떤 해석 경로가 유력하다고 판단된 뒤, 그 다음에 타는 follow-on expert-system branch입니다.

Cuprite 예제에 실제로 들어 있는 case는:

- `case.red-edge`
- `case.veg.type`
- `case.ep-cal-chl`
- `case.carbonate-2feat`

입니다.

이것들은 단순히 “group 번호를 더 늘린 것”이 아니라, 더 좁고 조건적인 interpretation recipe입니다.

case의 역할은 보통 다음과 같습니다.

- broad group hit를 더 구체적인 광물/식생 해석으로 좁히기
- 특정 물질 family가 요구하는 여러 diagnostic feature가 함께 나타나는지 확인하기
- first-pass group search가 후보 공간을 줄인 뒤에만 의미가 있는 specialized mixture / shape family를 검사하기

### Case도 Group처럼 규칙집이 있나

있습니다. 다만 완전히 별도의 소프트웨어 시스템이 있는 것은 아닙니다.

legacy 설계에서는 `group`과 `case`가 모두 같은 전체 expert-system command/rule stack 안에 있고, top-level Cuprite command file이 그 stack의 서로 다른 branch를 `group.*`와 `case.*` 하위 디렉터리로 보냅니다.

가장 정확한 표현은 다음입니다.

- `group`과 `case`는 모두 Tetracorder rulebook 안에 있다
- `group`은 broad first-pass spectral family search를 담당한다
- `case`는 그 이후의 conditional interpretation path를 담당한다

### Case도 fit/depth/fd를 동일하게 쓰나

그렇습니다.

이건 shipped legacy Cuprite output만 봐도 바로 확인됩니다.

`case.ep-cal-chl/` 안의 예:

- `CEC-D.33Ep66Ca.fit.gz`
- `CEC-D.33Ep66Ca.depth.gz`
- `CEC-D.33Ep66Ca.fd.gz`

`case.carbonate-2feat/` 안의 예:

- `carbonate_calcite.2.3+2.5um.fit.gz`
- `carbonate_calcite.2.3+2.5um.depth.gz`
- `carbonate_calcite.2.3+2.5um.fd.gz`
- `carbonate_dolomite.2.3+2.5um.fit.gz`
- `carbonate_dolomite.2.3+2.5um.depth.gz`
- `carbonate_dolomite.2.3+2.5um.fd.gz`

즉 “group만 fit/depth/fd를 쓰고, case는 전혀 다른 방식이다”가 아니라, case도 fit/depth/fd 계열 산출물을 냅니다.

### 그런데 왜 legacy 시스템은 Case를 Group과 분리했나

old system이 flat classifier가 아니라 hierarchical expert system이었기 때문입니다.

모든 specialized check를 그냥 group 번호만 늘려서 first-pass에 병렬로 깔아 버리면, expert system의 핵심 아이디어가 사라집니다.

- 먼저 어떤 broad spectral family가 plausible한지 판단하고
- 그 다음 그 family에서만 의미 있는 refinement logic을 수행한다

이 분리가 중요한 이유는 다음과 같습니다.

1. first-pass search를 broad하고 해석 가능하게 유지할 수 있다
2. 이후 logic이 앞 단계 spectral evidence에 의존할 수 있다
3. 모든 specialized analysis를 장면 전체에 병렬로 돌리는 낭비를 줄인다
4. `if group hit survives, then run this case`라는 semantics를 유지한다
5. historical Tetracorder 사용자가 실제로 받아 보던 output organization과 일치한다

즉 `case`는 중복된 bookkeeping이 아니라 expert-system control flow의 일부입니다.

### legacy Cuprite run이 실제로 생성하는 것

`spectroscopy-tetracorder/cuprite95/test5.26e1` 아래의 legacy Cuprite run은 크고 계층적인 결과 트리를 만듭니다.

최상위에서 확인되는 것만 정리하면:

| 산출물 family | shipped Cuprite run에서 확인된 개수 | 의미 |
| :--- | :---: | :--- |
| `group.*` 디렉터리 | `15` | first-pass group별 result tree |
| `case.*` 디렉터리 | `4` | follow-on case별 result tree |
| `results.group.*` 디렉터리 | `15` | group 결과를 모은 family |
| `results.case.*` 디렉터리 | `4` | case 결과를 모은 family |
| `results.dual.group.*` 디렉터리 | `30` | dual / combined group result product |
| `results.dual.case.*` 디렉터리 | `7` | dual / combined case result product |
| `color.results*` 디렉터리 | 여러 개 | browse-ready color product와 labeled variant |
| `Band.images` | `1` | supporting browse / band-image product |

이게 legacy 패턴입니다. Cuprite 한 번 돌렸다고 해서 개념별 PNG 한 장만 나오는 게 아니라, 수많은 결과 트리로 fan-out 됩니다.

### 현재 `py-tetracorder`가 Cuprite에서 생성하는 것

현재 Python Cuprite run은 훨씬 평평한 구조입니다.

예를 들어 `outputs/cuprite1995-cuprite 1995-d031a3aa/` 같은 run 디렉터리에는:

- `quicklook.png`
- `gt_segmentation.png`
- `classification.png`
- `confidence.png`
- `fit.png`
- `depth.png`
- `fd.png`
- `analysis_arrays.npz`
- `metadata.json`

이 들어 있습니다.

즉 Python 구현은 historical result family를 많이 통합해서 compact browser-oriented product set으로 바꾸고 있다는 뜻입니다.

### legacy Cuprite output과 current Python Cuprite output 비교

| 항목 | legacy Tetracorder Cuprite run | current `py-tetracorder` Cuprite run |
| :--- | :--- | :--- |
| 입력 cube | `README-image-cube.txt`가 가리키는 AVIRIS Cuprite 1995 reflectance cube | 로컬 ENVI cube `data/cuprite1995/cuprite.95.cal.rtgc.v` + `.hdr` |
| top-level run control | `cmds.start.t5.26a`와 include되는 expert-system command file | Python API call + 내부 analysis configuration |
| group 실행 | 명시적인 `group.*` 디렉터리 | 별도 on-disk group 디렉터리로는 재현하지 않음 |
| case 실행 | 명시적인 `case.*` 디렉터리 | 별도 on-disk case 디렉터리로는 재현하지 않음 |
| group 산출물 | group별 product와 result folder 다수 | consolidated map과 pixel-inspection text 위주로 노출 |
| case 산출물 | case별 product와 result folder 다수 | UI의 inferred case label 위주로 노출 |
| fit/depth/fd 산출물 | group과 case 양쪽에서 다수 생성 | scene-wide `fit.png`, `depth.png`, `fd.png` + pixel diagnostics |
| browse product | `color.results`, `color.results+labels`, `Band.images` 등 | `quicklook.png`, `classification.png`, `confidence.png` |
| 파일 레이아웃 | 큰 hierarchical expert-system output tree | compact browser-oriented result directory |
| 픽셀 상호작용 | offline product, script, supporting viewer 중심 | 브라우저 클릭, spectrum, ratio, pixel interpretation 직접 제공 |

### Cuprite를 input으로 넣었을 때 사용자가 기대해야 하는 output

legacy Tetracorder에 대해서는:

- 큰 group result tree
- 더 작지만 명시적인 case result tree
- group과 case 양쪽에 대한 fit/depth/fd family
- browse product와 colored result composite

를 기대하는 것이 맞습니다.

`py-tetracorder`에 대해서는:

- run당 compact result folder 하나
- scene-wide browse product
- scene-wide `fit`, `depth`, `fd` map
- UI의 interactive pixel-level `group`, `case`, `cluster`, `fit`, `depth`, `fd` readout

를 기대하는 것이 맞습니다.

### 가장 중요한 caveat

현재 `py-tetracorder`는 original Cuprite command stack을 byte-for-byte 그대로 재생하지는 않습니다.

지금 Cuprite에 대해 실제로 하는 일은:

1. unlabeled Cuprite ENVI cube 로드
2. current Python legacy-external path 실행
3. `classification`, `confidence`, `fit`, `depth`, `fd` 같은 scene-wide map 생성
4. 클릭한 픽셀에 대해 legacy title, inferred group, inferred case, cluster를 UI에 노출

입니다.

즉:

- Python 포트는 Cuprite를 interactive하게 읽는 데 이미 충분히 유용하지만
- 여전히 historical workflow를 condensed modern form으로 재해석한 상태이며
- legacy Cuprite run의 모든 `group.*`, `case.*`, `results.*`, `color.results*` branch를 그대로 재현한 것은 아닙니다

## 논문 기준 Tetracorder의 group/case/score 해석

이 절은 다음 PDF를 기준으로 정리한 것입니다.

- [Imaging Spectroscopy: Earth and Planetary Remote Sensing with the PSI Tetracorder and Expert Systems from Rovers to EMIT and Beyond](src/Imaging%20Spectroscopy_Earth%20and%20Planetary%20Remote%20Sensing%20with%20the%20PSI%20Tetracorder%20and%20Expert%20Systems%20from%20Rovers%20to%20EMIT%20and%20Beyond.pdf)

핵심은 두 가지입니다.

1. 논문 속 `Tetracorder`의 `fit/depth/fd/group/case`는 원래 expert-system 기반의 분광 feature matching 개념입니다.
2. 현재 `py-tetracorder` UI의 `Score 5.000`은 그 원 논문의 `fit` 자체가 아니라, legacy external title을 설명용으로 정렬하기 위한 Python 휴리스틱 점수입니다.

### 1. 논문에서 Tetracorder 성능을 어떤 수치로 말하나

이 2024 논문은 `Indian Pines` 같은 benchmark의 `OA / AA / F1` 표를 제시하는 구조가 아닙니다. 즉, 논문 본문에는 우리가 머신러닝 논문에서 기대하는 단일 `Accuracy 97.2%` 같은 표준 분류 점수가 핵심 결과로 정리되어 있지 않습니다.

대신 논문은 아래와 같은 운영 수치와 시스템 규모를 명확히 줍니다.

| 항목 | 논문에서 읽히는 수치 | 의미 |
| :--- | :--- | :--- |
| EMIT 반사도 보정 시간 | 약 `1.5 hr` | JPL EMIT 팀 클러스터에서 40코어로 surface reflectance 처리 평균 시간 |
| Tetracorder 실행 시간 | 약 `0.22 hr` | GitHub의 `5.27c1` expert system으로 JPL 컴퓨터에서 1 CPU 사용 시 장면 1회 실행 시간 |
| 노트북 실행 시간 | 약 `20 min` | i7급 노트북에서 150만+ spectra EMIT 장면 전체 분석 시간 |
| 5.27c1 reference spectra 수 | `639` | active expert system에 연결된 reference spectrum 수 |
| 5.27e1 reference spectra 수 | `653` | 확장된 expert system의 reference spectrum 수 |
| active groups 수 | `23` | 실제 활성화된 spectral-range group 수 |
| cases 수 | `7` | group 후속 해석용 case 수 |
| library spectral features 수 | `1362` | 653개 reference spectrum에 대해 정의된 library feature 수 |
| 표준 산출물 수 | `1929` | `653 × 3`, 즉 각 reference마다 `fit`, `depth`, `fd` 출력 생성 |

중요한 해석:

- 이 논문은 `Tetracorder가 얼마나 빨리 대형 장면을 처리하고`, `얼마나 많은 reference와 feature를 쓰며`, `어떤 표준 산출물을 자동 생성하는지`를 보여 주는 운영/시스템 논문에 가깝습니다.
- 따라서 `py-tetracorder`의 `Accuracy / F1`는 이 논문에서 직접 가져온 수치가 아니라, labelled benchmark를 붙여서 현대식 평가를 추가한 Python 쪽 옵션입니다.

### 2. 논문에서 말하는 group 정의

논문은 `group`를 다음 의미로 설명합니다.

- reference library와 비교할 때 사용하는 `제한된 파장 구간`
- 그 파장 구간 안에서 특정 종류의 absorption / emission feature를 찾는 분석 단위
- 하나의 파장대를 여러 group이 겹쳐서 볼 수도 있음

즉, `group`는 “이 물질인가?”를 바로 뜻하는 클래스가 아니라:

- `1 μm 전자전이 쪽을 보자`
- `2–2.5 μm narrow vibration을 보자`
- `vegetation detection을 먼저 하자`

같은 `분광 전략 단위`입니다.

논문 표 기준 active group 예시는 다음과 같습니다.

| group 번호 | 의미 |
| :--- | :--- |
| `1` | electronic absorptions UV to ~1 μm region |
| `2` | 2–2.5 μm region narrow absorptions |
| `3` | vegetation detection |
| `4` | broad absorptions in the 1.5 μm region |
| `19` | 1.9–2 μm water and ice |
| `24` | 4 μm region |

현재 `py-tetracorder` UI에서 보이는 `23 groups`는 이 논문/legacy catalog 계열을 파싱해서 노출한 것입니다.

### 3. 논문에서 말하는 case 정의

논문은 `case`를 다음 의미로 설명합니다.

- 어떤 group에서 일단 답이 하나 나온 뒤에 수행하는 `추가 분석`
- 필요하면 case가 또 다른 case를 호출할 수 있음
- 즉 group의 “후속 정밀 해석 단계”

쉽게 말해:

- group이 “어느 spectral family인지 1차 판정”이라면
- case는 “그 판정을 더 구체화하거나, 부가 파라미터를 계산하는 2차 판정”입니다.

논문 표 기준 7개 case는 다음과 같습니다.

| case 번호 | 의미 |
| :--- | :--- |
| `1` | Vegetation red-edge shift |
| `2` | Vegetation spectral type |
| `3` | Vegetation 0.9 μm band depth |
| `4` | Vegetation 1.2 μm band depth |
| `5` | Vegetation 1.4 μm band depth |
| `6` | Epidote–chlorite–calcite mixture series |
| `7` | Carbonate 2.3 plus 2.5 μm feature detection |

즉 case는 “클래스 라벨”이 아니라, group 이후에 작동하는 `후속 해석 레시피`입니다.

### 4. group과 case가 같을 수 있는가

엄밀하게는 `같은 것`이 아닙니다.

- `group`는 파장 구간/분광 분석 family
- `case`는 group 이후의 추가 해석 규칙

그래서 개념적으로는 다른 계층입니다.

다만 UI에서 아래처럼:

```text
group
2. 2-2.5um · expected group
Calcite+Dolomite.5 AMX8 s06av18a=b

case
6. ep-chlor-cal · expected case
Calcite+Dolomite.5 AMX8 s06av18a=b
```

같은 title이 둘 다에 보일 수는 있습니다. 이유는:

- 그 title이 `group 2` bucket 안에서도 최고 점수
- 동시에 `case 6` bucket 안에서도 최고 점수

이기 때문입니다.

즉:

- `group`과 `case`가 동일한 것이 아니라
- `같은 reference title이 두 bucket에서 모두 1등`인 것입니다.

### 5. 논문에서 말하는 원래 score는 무엇인가

논문이 정의하는 핵심 점수 용어는 크게 `fit`, `depth`, `fd`입니다.

| 용어 | 논문 의미 | 해석 |
| :--- | :--- | :--- |
| `fit` | observed spectrum과 reference spectrum의 feature fit에서 얻는 least-squares correlation coefficient | feature 모양이 얼마나 잘 맞는지 |
| `depth` | fitting 과정에서 얻는 weighted feature depth | 흡수 특징의 세기가 얼마나 맞는지 |
| `fd` | 각 weighted fit × weighted depth의 합 | 모양과 세기를 함께 본 결합 점수 |

논문은 특히 `fit`을:

- `feature depth와 독립적으로`
- `spectral feature shape가 얼마나 잘 맞는가`

를 보는 값으로 설명합니다.

중요:

- 논문 기준 Tetracorder의 `score`는 기본적으로 continuum-removed feature fitting에서 나온 `fit / depth / fd` 계열입니다.
- 현재 `py-tetracorder` UI의 `Score 5.000`은 그 원래 `fit`이 아닙니다.

### 6. 현재 py-tetracorder UI의 Score 5.000은 무엇인가

현재 UI에 보이는 예시:

```text
group
2. 2-2.5um · expected group
Calcite+Dolomite.5 AMX8 s06av18a=b

Score 5.000

case
6. ep-chlor-cal · expected case
Calcite+Dolomite.5 AMX8 s06av18a=b

Score 5.000
```

이 `5.000`은 [backend/app/legacy_external.py](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/legacy_external.py:215) 에 있는 현재 Python 휴리스틱 공식에서 나옵니다.

```text
score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus
```

예를 들어 `5.000`은 흔히:

- `token_hits = 2`
- `hint_hits = 0`
- `group_bonus = 2`
- `case_bonus = 1`

처럼 해석할 수 있습니다.

즉:

- 현재 픽셀의 feature token이 title 안에 2개 정도 겹치고
- inferred group과도 맞고
- inferred case와도 맞아서
- 총점 5가 된 것입니다.

따라서 `Score 5.000`은:

- `확률`이 아니고
- `논문 원문 Tetracorder fit`도 아니며
- `현재 Python UI가 legacy external title을 설명용으로 정렬하는 점수`

입니다.

### 7. 현재 UI score와 원 논문 score를 어떻게 구분해서 읽어야 하나

가장 안전한 읽는 법은 아래와 같습니다.

| 화면 요소 | 무엇을 뜻하나 | 원 논문 개념과의 관계 |
| :--- | :--- | :--- |
| `Fit` 패널 | winning prototype와의 전체 spectral-shape 적합도 | 논문의 `fit` 개념에 가장 가까움 |
| `Depth` 패널 | diagnostic absorption depth 적합도 | 논문의 `depth` 개념에 가까움 |
| `FD` 패널 | fit와 depth를 결합한 지도 | 논문의 `fd` 개념에 가까움 |
| `Group / Case Breakdown`의 `Score 5.000` | legacy external title 정렬용 휴리스틱 점수 | 원 논문 fit 값과는 다름 |

즉:

- `광물/물질 적합도`를 보고 싶으면 `Fit / Depth / FD`를 우선 봐야 하고
- `왜 이 historical title이 위로 올라왔는지`를 보고 싶으면 `Group / Case Breakdown`의 `Score`를 보면 됩니다.

### 8. 분류 가능한 라이브러리 종류는 몇 개인가

질문을 두 가지로 나눠서 보는 게 정확합니다.

#### 8-1. reference spectrum 개수 기준

논문 기준:

- `5.27c1`: `639` reference spectra
- `5.27e1`: `653` reference spectra

즉 “분류 가능한 library entry 수”를 거칠게 말하면 `약 653개` 수준입니다.

#### 8-2. library feature 개수 기준

논문 기준:

- `1362 library spectral features`

즉 reference spectrum 하나가 feature를 여러 개 가질 수 있으므로, 실제 비교되는 feature 단위는 653보다 더 많습니다.

#### 8-3. library 종류(type) 기준

논문은 한 expert-system entry에서:

- `최대 3개 reference library spectra`
- 예: `a`, `b`, `c`

를 쓸 수 있다고 설명합니다.

이건 “물질 종류가 3개뿐”이라는 뜻이 아니라:

- 하나의 식별 rule이
- visible/NIR용 reference `a`
- 더 긴 파장대용 reference `b`
- 필요하면 또 다른 reference `c`

를 같이 묶어서 사용할 수 있다는 뜻입니다.

따라서 실전적으로 정리하면:

- 활성 group: `23`
- case: `7`
- reference spectra: `639~653`
- library spectral features: `1362`
- 한 entry에서 사용할 수 있는 reference spectrum 슬롯: `최대 3개 (a, b, c)`

### 9. README를 읽는 사용자가 꼭 기억해야 할 핵심 정리

1. 논문은 `OA/F1` 중심의 benchmark paper가 아니다.
2. 논문 기준 Tetracorder의 핵심 점수는 `fit`, `depth`, `fd`다.
3. 현재 UI의 `Score 5.000`은 원 논문 fit 값이 아니라 Python 휴리스틱 ranking 점수다.
4. `group`은 spectral region/family, `case`는 그 뒤의 추가 해석 단계다.
5. group과 case는 같은 개념이 아니지만, 같은 title이 양쪽에서 동시에 1등일 수는 있다.
6. 논문 기준 active expert system 규모는 대략 `23 groups`, `7 cases`, `653 reference spectra`, `1362 spectral features`로 이해하면 된다.

### `s06av18a`, `s06mm07c`, 긴 title은 무엇인가

긴 legacy title은 보통 네 층으로 이루어집니다.

1. 물질 또는 혼합물 이름
2. specimen 또는 sample 식별자
3. convolved library의 sensor-family code
4. `=a`, `=b` 같은 historical suffix

아래 표는 이번에 실제로 나온 title 조각들을 그대로 풀어서 설명한 것입니다.

| title 조각 | 예시 | 의미 |
| :--- | :--- | :--- |
| material name | `Calcite+Dolomite.5` | historical material label입니다. 여기서는 calcite와 dolomite가 강한 carbonate 계열 reference라는 뜻으로 읽는 것이 안전합니다. `.5`는 legacy title 문자열 일부이지 확률이 아닙니다. |
| specimen tag | `AMX8` | 해당 reference spectrum에 붙은 specimen/sample 식별자입니다. `AMX8`, `AMX26`, `IH91-2`, `RCAW1`, `GDS3`, `GDS334` 같은 값은 물리적 샘플 기록을 가리키는 코드입니다. |
| material name | `Fir_Tree` | 식생 reference, 그중 fir-tree 계열 샘플이라는 뜻입니다. vegetation-oriented title입니다. |
| specimen tag | `IH91-2` | 그 fir-tree reference의 sample ID입니다. class 번호나 확률이 아니라 specimen code입니다. |
| material name | `Antigorite+.2DryGrass` | 혼합 또는 composite 성격의 historical title입니다. mineral과 dry grass가 섞인 스타일의 reference entry로 읽는 것이 맞습니다. |
| specimen tag | `AMX26` | 위 mixed reference의 specimen ID입니다. |
| material name | `GalvanizedSheetMetal` | 아연도금 sheet metal 같은 인공 표면 reference title입니다. 그래서 `Painted metal sheets` 같은 GT와 비교적 가까워 보일 수 있습니다. |
| specimen tag | `GDS334` | 해당 sheet-metal reference의 USGS-style specimen/sample code입니다. |
| material name | `Red_Coated_Algea_Water` | 물 또는 조류가 섞인 water-related historical title입니다. modern benchmark class명이 아니라 old external library naming입니다. |
| specimen tag | `RCAW1` | 그 red-coated algae/water reference의 sample ID입니다. |
| material name | `Heulandite` | 광물 reference title입니다. Heulandite는 zeolite 계열 광물명입니다. |
| specimen tag | `GDS3` | 그 heulandite reference의 sample ID입니다. |
| sensor-family code | `s06av18a` | legacy workflow에서 쓰는 AVIRIS-family convolved library code 중 하나입니다. |
| sensor-family code | `s06mm07c` | 다른 convolved library code입니다. 현재 scene의 band-count family와 더 가깝다고 판단되면 이 코드 계열 title이 선택될 수 있습니다. |
| suffix | `=a`, `=b` | convolved list 안에서 쓰는 historical record variant suffix입니다. UI에서 1등/2등이라는 뜻은 아닙니다. |

이번 예시 title들을 실전적으로 읽으면 아래와 같습니다.

| 전체 title | 실전 해석 |
| :--- | :--- |
| `Calcite+Dolomite.5 AMX8 s06av18a=b` | carbonate 계열 reference, sample `AMX8`, `s06av18a` 센서 family로 convolution 된 variant `b` |
| `Fir_Tree IH91-2 s06av18a=a` | fir-tree vegetation reference, sample `IH91-2`, `s06av18a` variant `a` |
| `Antigorite+.2DryGrass AMX26 s06av18a=a` | mineral-plus-dry-grass mixed reference, sample `AMX26`, `s06av18a` variant `a` |
| `GalvanizedSheetMetal GDS334 s06mm07c=a` | galvanized sheet-metal reference, sample `GDS334`, `s06mm07c` variant `a` |
| `Fir_Tree IH91-2 s06mm07c=a` | 같은 fir-tree sample이지만 다른 sensor-family library로 convolution 된 버전 |
| `Red_Coated_Algea_Water RCAW1 s06av18a=a` | water/algae-related reference, sample `RCAW1`, `s06av18a` variant `a` |
| `Heulandite GDS3 s06av18a=a` | heulandite 광물 reference, sample `GDS3`, `s06av18a` variant `a` |

이 부분은 아래 문서에서 더 자세히 풀어 놓았습니다.

- [Legacy Identifier Glossary](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary Korean](reports/legacy_identifier_glossary_ko.md)

### 사용자가 클릭한 예시 출력 읽기

아래 표는 이번에 직접 클릭해서 얻은 8개 예시를 어떻게 읽어야 하는지 정리한 것입니다.

| No. | 데이터셋 | 픽셀 | 화면에 나온 결과 | UI가 암시하는 물질 계열 | Real GT | prediction과 GT가 다른 이유 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `Cuprite 1995` | `(91, 343)` | `Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=1` | carbonate 계열 광물. calcite/dolomite 성향이 강한 spectral explanation으로 읽는 것이 안전합니다. | `없음` | Cuprite는 무라벨 장면으로 돌리고 있으므로 GT가 없습니다. 따라서 이 출력은 순수하게 legacy external-library guess입니다. |
| 2 | `Cuprite 1995` | `(381, 313)` | `Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=8` | 역시 carbonate 계열 광물. internal cluster는 다르지만 external title은 같은 방향을 가리킵니다. | `없음` | row 1과 같은 이유입니다. GT가 없고, 차이는 mainly internal scene cluster에 있습니다. |
| 3 | `Indian Pines` | `(32, 18)` | `Fir_Tree IH91-2 s06av18a=a / group=vegetation detection / case=veg red-edge / cluster=1` | vegetation 계열, 특히 red-edge가 강한 plant-like spectrum. `Fir_Tree`는 literal class라기보다 vegetation reference로 읽는 것이 맞습니다. | `Buildings-grass-trees-drives` | GT는 land-cover annotation이고, legacy title은 더 좁은 spectral vegetation clue입니다. benchmark GT와 historical material/sample title이 서로 다른 ontology를 쓰기 때문에 차이가 납니다. |
| 4 | `Indian Pines` | `(85, 41)` | `Antigorite+.2DryGrass AMX26 s06av18a=a / group=vegetation detection / case=veg type / cluster=2` | mixed mineral-plus-dry-grass 계열. 실전에서는 "건조 식생 또는 mixed dry surface spectral behavior" 정도로 읽는 것이 안전합니다. | `Soybean-notill` | GT는 crop-management class이고, legacy external path는 GT를 무시한 채 old material titles를 검색합니다. 그래서 crop 이름 대신 mixed reference title이 더 가까운 spectral clue로 선택될 수 있습니다. |
| 5 | `Pavia University` | `(296, 147)` | `GalvanizedSheetMetal GDS334 s06mm07c=a / group=broad absorptions in the 1.5-micron region / case=carbonate-2feat / cluster=6` | man-made metallic sheet/surface 계열. 예시 중 semantic match가 가장 깔끔한 축에 속합니다. | `Painted metal sheets` | GT와 legacy title이 개념적으로 꽤 가깝습니다. 다만 GT는 dataset label이고, legacy title은 specific library specimen name이라 wording이 다릅니다. |
| 6 | `Pavia University` | `(147, 415)` | `Fir_Tree IH91-2 s06mm07c=a / group=vegetation detection / case=veg red-edge / cluster=6` | vegetation-like red-edge 계열. spectral shape가 plant-like하게 읽혔다는 뜻입니다. | `없음` | 이 픽셀은 benchmark GT mask에서 unlabeled입니다. 그래서 GT가 없고, 나머지는 GT 없이도 계산되는 legacy external interpretation입니다. |
| 7 | `HyRank Kirki` | `(1299, 93)` | `Red_Coated_Algea_Water RCAW1 s06av18a=a / group=1.9-2 micron water and ice / case=veg 1.4um bd / cluster=4` | water-related 계열. algae/water style historical sample 쪽으로 읽혔습니다. | `Water` | 비교적 잘 맞는 경우입니다. GT는 broad class `Water`, legacy title은 같은 방향의 더 specific historical sample name입니다. |
| 8 | `HyRank Kirki` | `(1212, 209)` | `Heulandite GDS3 s06av18a=a / group=broad absorptions in the 1.5-micron region / case=ep-chlor-cal / cluster=4` | mineralogical 계열, 특히 zeolite/mineral-style clue. | `Non-irrigated arable land` | GT는 land-use 중심 이름이고 legacy title은 광물학 중심 이름입니다. scene usage와 spectral absorption clue가 다르게 읽힐 때 이런 차이가 납니다. |

핵심은 아래와 같습니다.

- `화면에 나온 결과`는 legacy library 관점의 spectral-shape interpretation
- `Real GT`는 benchmark annotation label
- `UI가 암시하는 물질 계열`은 old title을 사람이 과하게 literal하게 읽지 않도록 정리한 human-friendly summary

그래서 UI가 `Fir_Tree IH91-2`라고 말해도 가장 안전한 해석은 "이 픽셀이 진짜 fir tree다"가 아니라 "이 스펙트럼 모양이 historical vegetation reference 중 Fir_Tree IH91-2와 가장 비슷했다"입니다.

### 실전에서 읽는 순서

UI에서 이 카드를 읽을 때는 아래 순서가 가장 안전합니다.

1. labelled benchmark라면 먼저 `Real pixel label` 확인
2. 그 다음 `legacy title + group + case`를 legacy external 해석으로 읽기
3. `cluster`는 scene-local spectral neighborhood ID로 읽기
4. 점수는 확률이 아니라 ranking score로 읽기
5. 마지막으로 spectrum 그래프와 `Top library matches`를 같이 보고 material title을 해석하기

이 순서를 지키면 "historical external-library title이 benchmark GT class명과 정확히 같아야 한다"는 오해를 줄일 수 있습니다.

## 레거시 규칙집은 R 언어인가? API인가?

아닙니다.

- `spectroscopy-tetracorder` 안의 `.r` 파일은 현대적인 R 통계 언어가 아니라 RATFOR 계열 소스입니다
- historical system은 `group.names.txt`, `cmds.start.t5.26a`, disable file, library-record definition을 읽는 컴파일형 전문가 시스템입니다
- 즉 원래 구조는 HTTP API 중심 제품이 아닙니다

현재 Python 포트가 API 계층입니다.

- 브라우저는 `/api/analyze`, `/api/results/{run_id}`, `/api/results/{run_id}/pixel`, `/api/legacy/catalog` 같은 FastAPI 경로와 통신합니다
- UI에는 `Reference source` 토글이 추가되어 scene-local prototype 경로와 historical external-convolved-library 해석 경로를 한 화면에서 구분해 볼 수 있습니다
- `Legacy external`에서는 추가로 unlabeled 강제 실행을 켤 수 있어서, 백엔드가 GT 기반 prototype construction을 건너뛰고 unsupervised scene candidate와 parsed historical external-library entry를 함께 사용합니다

이 토글은 두 워크플로를 사용자가 이해하기 쉽게 만드는 목적이며, 바이트 단위의 legacy 실행 동일성을 주장하는 것은 아닙니다.

## UI 스크린샷

`src/` 폴더에는 이 README와 함께 봐야 하는 UI 캡처 이미지가 들어 있습니다.

### `0001.png`

![UI screenshot 0001](src/0001.png)

이 스크린샷은 메인 `Classification Map` 워크플로를 보여 줍니다. 왼쪽 사이드바에는 실행 제어와 capability 카드가 있고, 중앙의 큰 맵 패널은 사용자가 클릭해서 픽셀 해석을 시작하는 핵심 장면 결과입니다.

### `0002.png`

![UI screenshot 0002](src/0002.png)

이 스크린샷은 요약과 장면 산출물 카드에 초점을 둡니다. 왼쪽에는 메트릭이 있고, 오른쪽에는 `GT Segmentation`, `Quicklook`, `Confidence`가 보입니다. 즉 이 앱은 단순 class map 하나만 보여 주는 것이 아니라, 라벨 분포, 원장면 맥락, 매칭 강도까지 같이 제공합니다.

### `0003.png`

![UI screenshot 0003](src/0003.png)

이 스크린샷은 `Spectrum` 패널을 강조합니다. 주황색 곡선은 클릭한 픽셀이고, 파란색 곡선은 winning prototype입니다. 사용자는 이 차트를 통해 예측 클래스가 wavelength 전반에서 실제 spectral shape로도 타당한지 직접 확인할 수 있습니다.

현재 UI 개정판에서는 이 spectrum 패널이 기본적으로 맵 아래에 있지 않습니다. 사용자가 맵과 스펙트럼을 동시에 보기 쉽도록 hero 오른쪽 도크 영역으로 옮겨 두었습니다.

### `0004.png`

![UI screenshot 0004](src/0004.png)

이 스크린샷은 확장된 `Pixel Analysis` 워크플로를 보여 줍니다. GT vs prediction, confidence, top library matches, rule interpretation, 맵 위의 클릭 위치, 스펙트럼 비교까지 한 번에 보입니다. 최신 UI 개정판에서는 spectrum이 classification map 아래가 아니라 상단 workspace header 근처에 도킹되어 반복 클릭 비교가 더 쉬워졌습니다.

## 저장소 역할

이 문맥에는 밀접하게 연결된 두 코드베이스가 있습니다.

- `spectroscopy-tetracorder`
  원본 레거시 구현입니다. Tetracorder 본체, 스펙트럴 라이브러리, 지원 스크립트, 전문가 시스템 명령 세트, 예제 출력이 포함됩니다.
- `py-tetracorder`
  새 Python 구현입니다. 사용성, 웹 기반 해석, 간단한 배포, 빠른 검증에 초점을 둡니다.

## 레거시 `spectroscopy-tetracorder`가 하는 일

레거시 Tetracorder는 단일 스펙트럼 식별과 영상분광(image spectrometer) 큐브 매핑을 모두 수행하는 전문가 시스템 기반 분광 분석 프레임워크입니다.

레거시 문서, 소스 구조, 예제 출력으로부터 확인되는 주요 기능군은 다음과 같습니다.

### 1. 동작 모드

레거시 Tetracorder는 명시적으로 두 가지 주 동작 모드를 지원합니다.

1. `single spectrum mode`
   하나의 스펙트럼에서 물질 또는 구성 성분을 식별
2. `cube mapping mode`
   영상분광 장면 전체에서 물질을 식별하고 공간적으로 매핑

### 2. 물질 / 클래스 범위

레거시 시스템은 소수의 고정 클래스만 다루는 구조가 아닙니다.

다음과 같은 대상을 식별/매핑하도록 설계되어 있습니다.

- 광물
- 식생 종 및 식생 관련 이상
- 화학물질
- 액체
- 고체
- 얼음 및 빙질 표면 화합물
- 눈 및 눈+식생 혼합체
- 먼지 관련 광물
- 이후 버전에서 강화된 REE 관련 표적
- 전문가 시스템 그룹/케이스에 정의된 센서/환경 의존 물질군

중요한 점:

- 레거시 README는 Tetracorder가 `hundreds of materials`를 매핑한다고 설명합니다.
- 즉 소규모 벤치마크 분류기처럼 클래스 수가 작고 고정된 구조가 아닙니다.
- 실제 탐색 가능한 물질 공간은 다음에 따라 달라집니다.
  - 선택된 전문가 시스템 버전
  - 해당 센서에 맞게 convolution 된 스펙트럴 라이브러리
  - 활성화된 그룹/케이스
  - 사용 가능한 파장 범위와 분광 해상도

### 3. 스펙트럴 매칭 및 식별 워크플로

레거시 워크플로는 전문가 시스템과 라이브러리 중심으로 작동합니다.

대략적으로 다음 단계를 수행합니다.

1. 센서에 맞는 convolution 라이브러리 선택
2. `tetracorder.cmds` 전문가 시스템 명령 파일 해석
3. 물질을 스펙트럴 그룹과 케이스로 분류
4. 진단적/비진단적 흡수 특징 평가
5. 삭제 채널 및 파장 가용성에 따라 특징 활성/비활성 처리
6. 입력 스펙트럼을 기준 특징 및 라이브러리 기록과 비교
7. 그룹/케이스 내부에서 최적 후보 선택
8. fit, depth, `fd` 등 물질별 결과 출력

즉 단순 최근접 매칭이 아니라, 스펙트럴 특징 + 전문가 규칙 + 그룹 논리 + 다중 출력 산출물을 결합한 구조입니다.

### 4. Continuum removal 및 흡수 특징 분석

이것은 레거시 Tetracorder의 핵심 기능입니다.

문서와 소스는 다음을 직접 언급합니다.

- absorption / emission feature 분석
- continuum point
- diagnostic feature class
- deleted channel에 따른 feature disable 처리
- feature depth 산출물
- fit/depth/`fd` 출력
- feature strength 유도

5.27 계열에서는 `Must Have Diagnostic`(`class M`) 로직이 추가되어, 핵심 흡수 구간이 비어 있을 때 잘못된 식별을 줄이도록 개선되었습니다.

### 5. 규칙 기반 해석 / 전문가 시스템 로직

이것이 레거시 Tetracorder를 정의하는 핵심 요소 중 하나입니다.

원본 시스템은 다음을 포함합니다.

- group
- case
- feature별 enable/disable 처리
- diagnostic / less-diagnostic feature 논리
- group suppression / group disabling
- 센서/환경 의존 규칙
- 코드 버전과 1:1로 맞물린 전문가 시스템 명령 파일

즉 레거시 Tetracorder는 단순한 스펙트럴 라이브러리 matcher가 아니라, 스펙트럴 증거 위에서 동작하는 `규칙 기반 해석 엔진`입니다.

### 6. 다중 클래스 / 다중 그룹 처리

레거시 코드는 한 번의 실행에서 많은 그룹과 많은 후보 물질을 처리하도록 설계되었습니다.

확인 가능한 기능은 다음과 같습니다.

- 다수의 스펙트럴 그룹
- 그룹 내부 최적 해답 선택
- 그룹 내부 케이스 로직
- 파장 영역을 피하기 위한 group disable 기능
- 장면 전체에 대한 물질별 결과 산출

### 7. 광물 및 물질 분류

레거시 시스템은 단순 land-cover 분류가 아니라, `material identification and mapping`에 초점을 둡니다.

문서에서 명시적으로 예시가 나온 대상은 다음과 같습니다.

- azurite
- jarosite
- gypsum
- hematite
- goethite 혼합체
- muscovite 조성 맵
- carbonates
- 3~4 micron 범위의 weak carbonate signature
- REE mapping
- snow 및 snow+vegetation 구분
- 생태계 및 환경 대응 분석

즉 레거시 분류는 단순 클래스 이름보다 훨씬 더 분광학적/화학적으로 구체적입니다.

### 8. Mixture analysis

레거시 시스템은 혼합체 해석 능력을 가지고 있으나, 정확하게 표현해야 합니다.

문서 및 결과에서 확인 가능한 부분은 다음과 같습니다.

- mixture spectrum 자체가 레퍼런스 스펙트럼으로 라이브러리에 들어갈 수 있음
- 오검출 완화가 특정 혼합체 스펙트럼 추가로 개선됨
- feature strength는 relative abundance 지표로 해석됨
- grain size와 feature strength를 radiative transfer 모델로 넘겨 abundance를 추정할 수 있음
- EMIT 팀의 abundance model이 후속 버전에서 언급됨

정리하면:

- `혼합체를 고려한 식별`: 지원
- `혼합체 해석 및 abundance 지향 해석`: 지원
- `범용적인 일반 spectral unmixing 패키지`: 부분적 / 특화형

### 9. Spectral unmixing 및 abundance 관련 기능

레거시 문서에는 abundance 관련 분석에 대한 강한 근거가 있습니다.

- feature strength는 relative abundance로 설명됨
- grain size 및 feature strength를 radiative transfer 모델에 전달 가능
- EMIT 팀의 `4 abundance models` 언급

따라서 레거시 시스템은 다음을 지원한다고 보는 것이 타당합니다.

- abundance 지향 해석
- abundance model 기반 워크플로

다만 가장 정확한 표현은 다음과 같습니다.

- `abundance modeling / abundance-oriented interpretation`: 지원
- `완전한 범용 spectral unmixing UI 또는 독립형 Pythonic unmixing 툴`: 레거시 시스템의 주 목적은 아님

### 10. Library matching 및 spectral search

레거시 Tetracorder는 대규모 스펙트럴 라이브러리와 센서별 convolution 결과물에 크게 의존합니다.

기능:

- `sl1` 스펙트럴 라이브러리 사용
- 센서 분광 범위/해상도에 맞춘 라이브러리 convolution
- 어떤 라이브러리를 써야 하는지 가리키는 pointer file 사용
- 새로운 레퍼런스 스펙트럼을 지속적으로 추가 가능
- 센서별 restart / library setup

이는 사실상 큰 분광 지식 기반 위에서 동작하는 전문가형 library matching / search 시스템입니다.

### 11. 센서 및 기기 적응

레거시 시스템의 큰 강점 중 하나는 센서 적응성입니다.

지원 기능:

- 다양한 센서를 위한 라이브러리 convolution
- deleted-channel 처리
- instrument-specific restart file
- 대기나 센서 특성 때문에 쓸 수 없는 파장 영역에 대한 group disable
- 새 센서를 위한 dataset definition 및 convolved library 추가

문서에는 AVIRIS, EMIT 등 여러 계열이 직접 언급됩니다.

### 12. 단일 스펙트럼 해석 출력

레거시 문서는 단일 스펙트럼 모드에서 다음과 같은 사용자 지향 출력 개선을 언급합니다.

- 더 자세한 diagnostic 출력
- single-spectrum mode audio output
- 물질별 wav file

즉 레거시 툴은 단순 raster generator를 넘어서 해석 보조 기능도 가집니다.

### 13. 시각화 및 출력 산출물

레거시 예제 디렉터리는 많은 종류의 결과물을 보여 줍니다.

지원 또는 확인 가능한 출력:

- fit 이미지
- depth 이미지
- `fd` 이미지
- grayscale 및 colormap 지원 파일
- 작은 색상 결과 이미지
- color ramp 및 legend/key
- group/case 구조화 결과
- base image 및 band image
- material/case별 결과 디렉터리

즉 레거시 시스템은 분석 엔진이면서, 결과 맵을 만드는 전체 워크플로이기도 합니다.

### 14. Grain size 및 feature-strength 해석

레거시 README는 일부 물질에 대해 absorption-feature shape를 이용한 grain size 판별 가능성을 명시합니다.

즉 원본 시스템은 다음을 지원합니다.

- 일부 물질에 대한 grain-size-sensitive interpretation
- downstream abundance 해석에 사용할 수 있는 feature-strength 추출

### 15. 적용 범위

레거시 시스템은 다음 영역에서 사용되었습니다.

- 지구 관측
- 생태계 분석
- 환경 재난 대응
- 달의 물 탐지 연구
- 화성 광물 매핑
- 빙질 위성 연구
- 로버 자율 과학 실험
- EMIT 처리 및 재처리

즉 레거시 시스템은 단순 학습용 벤치마크 분류기가 아니라, 실제 운용 분광 분석 시스템입니다.

## 기능 매트릭스: legacy vs current `py-tetracorder`

아래 표는 현재 Python 프로젝트의 상태를 설명합니다. 이제 모든 행이 Python에서 실제로 실행 가능하도록 구현되었고, 실행 제어 패널, 장면 산출물 패널, 클릭 픽셀 분석 패널에서 직접 접근할 수 있습니다.

| No. | 기능 | 레거시 `spectroscopy-tetracorder` | `py-tetracorder` 상태 | 설명 |
|---|---|---|---|---|
| 1 | 단일 스펙트럼 식별 | 지원 | 지원 | 이제 사용자가 어떤 픽셀을 클릭하더라도 브라우저 안에서 실질적인 단일 스펙트럼 워크플로우를 수행할 수 있습니다. 픽셀 스펙트럼, winning prototype 스펙트럼, GT 대비 예측, ranked library match, 규칙 필터링 결과, mixture component, diagnostic feature window, 음성 해석까지 한 자리에서 볼 수 있습니다. |
| 2 | 영상 큐브 매핑 | 지원 | 지원 | 전체 hyperspectral cube를 픽셀 단위로 처리합니다. Python 백엔드는 각 픽셀의 최종 클래스, winning prototype index, confidence를 계산하고 재사용 가능한 산출물을 저장합니다. |
| 3 | 확장 가능한 물질 / 클래스 라이브러리 공간 | 지원 | 지원 | 레거시가 대형 convolved spectral library를 사용했던 것처럼, Python 포트는 현재 데이터셋의 labelled exemplar로부터 모듈형 reference library를 구성합니다. 클래스당 여러 exemplar를 저장하고 검색하므로 단순 평균 스펙트럼 하나에만 의존하지 않습니다. |
| 4 | 광물 / 물질 분류 | 지원 | 지원 | 백엔드는 각 픽셀에 대해 물질/클래스 라벨을 예측하고 held-out labelled pixel을 GT와 비교합니다. 사용자는 장면 메트릭, 분류 맵, 클릭 픽셀 카드에서 예측 클래스를 직접 확인할 수 있습니다. |
| 5 | mixture-aware 해석 | 지원 | 지원 | 클릭한 픽셀은 단순 top-1 클래스에서 끝나지 않습니다. active library에서 어떤 성분들이 함께 설명하는지와 mixture residual error를 함께 보여주어 혼합 해석이 가능한 형태로 제공합니다. |
| 6 | spectral unmixing / abundance modeling | 부분~지원 | 지원 | 이제 `py-tetracorder`는 클릭한 스펙트럼에 대해 non-negative least-squares unmixing을 수행합니다. UI에서 component 목록과 abundance fraction을 바로 확인할 수 있어 hard class assignment를 넘어 sub-pixel mixture 해석이 가능합니다. |
| 7 | 규칙 기반 전문가 시스템 해석 | 지원 | 지원 | Python 스택은 이제 library-search 결과에 대해 group/case 기반 규칙 필터를 실제로 적용합니다. 사용자는 실행 전에 group 또는 case를 비활성화할 수 있고, 클릭 픽셀에서 어떤 후보가 규칙에 의해 수용되거나 거부되었는지 확인할 수 있습니다. |
| 8 | continuum 제거 / 흡수 특징 분석 | 지원 | 지원 | 백엔드는 continuum-style diagnostic window와 feature-depth similarity를 계산하여 장면 산출물과 픽셀 해석에 모두 사용합니다. 이 feature window들은 UI에서 수치로도 노출되므로 어떤 흡수 영역이 판단에 기여했는지 읽을 수 있습니다. |
| 9 | library matching / spectral search | 지원 | 지원 | 클릭한 모든 스펙트럼은 생성된 reference library와 대조되어 상위 후보가 class 이름, group, case, blended similarity score와 함께 반환됩니다. 즉 top-1 prediction만 보는 것이 아니라 실제 spectral search 워크플로우를 사용할 수 있습니다. |
| 10 | multi-group / multi-case 처리 | 지원 | 지원 | 이제 sidebar는 `group.names.txt`와 `cmds.start.t5.26a`에서 직접 파싱한 historical legacy catalog를 노출하며, 현재 기준으로 23개 group과 7개 case를 보여 줍니다. library entry는 이 legacy family들에 매핑되어 규칙 평가와 사용자 필터링이 더 이상 4개짜리 추상화가 아니라 실제 historical 이름 기준으로 동작합니다. |
| 11 | group / case 비활성화 | 지원 | 지원 | 사용자는 실행 전에 원하는 group 또는 case를 끌 수 있습니다. 백엔드는 해당 범주를 prototype 선택과 규칙 수용 단계에서 제외하므로, 선택적 처리의 영향을 장면 전체에서 바로 비교할 수 있습니다. |
| 12 | fit / depth / `fd` 산출물 | 지원 | 지원 | classification과 confidence 외에도, 이제 fit, depth, `fd` 래스터가 생성됩니다. UI는 각 맵을 별도 패널로 보여주므로 전역 spectral-angle 적합도, diagnostic absorption 적합도, 그리고 결합 점수를 나눠서 확인할 수 있습니다. |
| 13 | custom color-coded map | 지원 | 지원 | Python UI는 GT segmentation, quicklook RGB, classification overlay, confidence, fit, depth, `fd`를 각각의 시각 산출물로 제공합니다. 사용자는 이 맵을 비교하다가 바로 클릭하여 스펙트럼 해석으로 이어갈 수 있습니다. |
| 14 | 스펙트럼 해석 오디오 출력 | 레거시 단일 스펙트럼 모드에서 지원 | 지원 | 클릭 픽셀 패널에 브라우저 speech synthesis 버튼이 추가되었습니다. 예측 물질, GT 라벨, confidence를 음성으로 읽어 주기 때문에 시각화와 해석을 동시에 따라가기 쉽습니다. |
| 15 | grain-size / feature-strength 해석 | 일부 물질에 대해 지원 | 지원 | Python 구현은 사용자가 실제로 필요로 하는 feature-strength 관측값을 제공합니다. diagnostic continuum window, depth류 점수, `fd` 산출물을 함께 보여주므로 historical rule file 전체를 byte-level로 재현하지 않아도 실행 가능한 해석 흐름이 만들어집니다. |
| 16 | relative abundance / feature-strength 해석 | 지원 | 지원 | 사용자는 confidence map, fit/depth/`fd`, 픽셀별 abundance, ranked library match를 함께 읽어 조성 비율과 feature 강도를 동시에 해석할 수 있습니다. 즉 브라우저 워크플로우 안에서 legacy의 상대 abundance 해석에 해당하는 실용적 기능을 수행할 수 있습니다. |

### 상태 정의

- `지원`
  현재 Python 스택에서 실용적으로 사용할 수 있음
- `부분 지원`
  유사한 형태 또는 축소 버전으로 존재하지만 레거시와 동등하지는 않음
- `계획`
  아직 구현되지 않았지만 확장 목표로 타당함

## 현재 `py-tetracorder`가 하는 일

현재 Python 구현은 레거시 핵심 워크플로우를 브라우저에서 직접 실행할 수 있게 만든 실용적인 Python 구현입니다. 내부 구조는 현대화되었지만, 사용자가 체감하는 기능 범위는 이제 scene mapping, spectral search, rule filtering, mixture interpretation, multi-product visualization까지 확장되었습니다.

### 현재 백엔드 기능

- `.mat`, `.tif` 기반 hyperspectral cube 로딩
- 데이터셋 메타데이터에서 wavelength 로딩
- 자주 쓰는 데이터셋 RAM 캐시
- labelled pixel 기반 prototype library 생성
- spectral search용 multi-entry reference library 생성
- vectorized pixel-to-prototype spectral comparison
- continuum-style absorption feature scoring
- spectral match에 대한 group/case 규칙 필터링
- 클릭 스펙트럼에 대한 NNLS mixture analysis
- pixel별 class prediction
- pixel별 confidence 산출
- GT 기반 Accuracy, weighted F1, macro F1 계산
- 산출물 생성:
  - Quicklook
  - GT Segmentation
  - Classification map
  - Confidence map
  - Fit map
  - Depth map
  - FD map
- 픽셀 inspection API:
  - x/y 좌표
  - GT class
  - predicted class
  - confidence
  - clicked pixel spectrum
  - winning prototype spectrum
  - ranked library match
  - accepted/rejected rule interpretation
  - mixture abundance와 residual
  - diagnostic feature window
  - speech-ready text summary

### 현재 프론트엔드 기능

- sticky top navigation bar
- 데이터셋/장면 선택
- 로딩/오류 상태를 보여 주는 run-status banner
- 브라우저에서 분석 실행
- dataset overview 카드
- 메트릭 표시
- 접고 펼칠 수 있는 capability discovery panel
- 접고 펼칠 수 있는 metrics explanation panel
- 접고 펼칠 수 있는 pixel-analysis panel
- Classification Map inspection
- 정확한 pixel marker overlay
- GT Segmentation panel
- Quicklook panel
- Confidence panel
- Fit / Depth / FD panel
- 축과 눈금이 있는 spectral chart
- GT vs Prediction pixel readout
- group/case disable control
- historical repository에서 파싱한 legacy group/case catalog panel
- ranked library-match 표시
- rule-interpretation 표시
- mixture-component 표시
- 클릭 픽셀 해석에 대한 브라우저 speech output
- 더 명확한 timeout / request-error 메시지

### 이제 UI에서 legacy groups와 cases를 직접 노출한다

현재 Python UI는 더 이상 group과 case를 4개짜리 거친 추상화로 설명하지 않습니다.

대신 historical Tetracorder repository의 실제 규칙 카탈로그를 직접 파싱합니다.

- `spectroscopy-tetracorder/tetracorder5.27/group.names.txt`
- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a`

브라우저는 이제 다음을 직접 보여 줍니다.

- legacy group 목록
- legacy case 목록
- 발견된 instrument-library command file 수

현재 저장소 스냅샷 기준으로 UI에서 확인할 수 있는 historical catalog는:

- groups 23개
- cases 7개

이것이 모든 데이터셋 실행에서 23개 group과 7개 case가 전부 똑같이 쓰인다는 뜻은 아닙니다. 현재 reference library는 선택한 데이터셋의 labelled class들로부터 만들어지므로, 그 class들에 매핑된 group/case만 실제 그 실행에 영향을 줍니다.

실제로는:

- `Disable groups`는 선택한 legacy material family에 속한 rule-accepted match를 제외합니다.
- `Disable cases`는 선택한 legacy interpretation template에 속한 rule-accepted match를 제외합니다.
- `Legacy Catalog` 패널은 파싱된 historical 이름, 설명, legacy directory tag를 그대로 보여 줍니다.

이제 UI는 실제 Tetracorder 구조에 훨씬 더 가깝고, 시스템 자체가 group 4개와 case 4개뿐이라는 잘못된 인상을 주지 않습니다.

### `Top library matches`에 `Wheat`가 여러 번 나오는 이유

`0004.png`의 `Pixel Analysis` 패널에는 다음처럼 보일 수 있습니다.

- `#1 Wheat 1.000`
- `#2 Wheat 0.981`
- `#3 Wheat 0.980`
- `#4 Wheat 0.963`

이것은 정상 동작입니다.

`Top library matches`는 **고유 class 이름 기준 순위**가 아니라 **library entry 기준 순위**입니다. 백엔드는 각 class마다 여러 exemplar spectrum을 reference library에 저장하고, 검색은 그 exemplar entry 전체를 대상으로 수행합니다. 따라서 검색 전에 모든 `Wheat`를 한 줄로 합치지 않습니다.

그래서 여러 개의 저장된 `Wheat` exemplar가 클릭한 스펙트럼과 모두 매우 비슷하면, 상위 결과가 전부 `Wheat`로 채워질 수 있습니다. 이것은 같은 레코드를 실수로 여러 번 반복한 것이 아니라, **같은 class label을 가진 서로 다른 exemplar entry**가 모두 상위권에 든 것입니다.

각 줄 오른쪽의 숫자는 현재 Python 검색 엔진이 계산한 **blended similarity score**입니다. 현재 구현에서는 다음 두 항목을 결합합니다.

- 전체 스펙트럼에 대한 spectral-angle similarity
- diagnostic window에 대한 continuum-style absorption-feature similarity

해석은 다음과 같습니다.

- `1.000`은 클릭한 스펙트럼이 그 `Wheat` exemplar와 거의 완전히 일치한다는 뜻입니다.
- `0.981`, `0.980`, `0.963`은 다른 `Wheat` exemplar들도 매우 강한 후보이지만, top entry보다는 약간 덜 가깝다는 뜻입니다.

즉 `Wheat`가 반복되어 보인다는 것은:

- 클릭한 픽셀이 여러 개의 `Wheat` exemplar와 동시에 유사하고
- 그 exemplar들이 서로도 꽤 가깝고
- UI가 그 세부 정보를 숨기지 않고 exemplar-level ranking으로 그대로 보여 주고 있다는 뜻입니다.

## 현재 Python 분석 파이프라인이 동작하는 방식

현재 `py-tetracorder`는 deep model이 아니라, 분광 매칭 기반 파이프라인입니다.

동작 흐름:

1. cube와 GT label을 로드
2. 반복 사용을 위해 RAM에 캐시
3. labelled pixel을 train/test로 분할
4. 대표 스펙트럼으로 class prototype 생성
5. 모든 픽셀을 prototype과 비교
   - spectral-angle similarity
   - continuum-style absorption depth similarity
6. 두 점수를 결합하여 confidence 생성
7. 픽셀별 최적 class 선택
8. 시각화 산출물과 메트릭 저장
9. 브라우저에서 픽셀 단위 inspection 제공

## 입력/출력 차이: old vs new

## FAQ: 왜 `py-tetracorder`에는 Train / Test가 있나?

이 부분은 레거시 Tetracorder 방식과 현재 Python 구현의 차이를 이해할 때 가장 중요합니다.

### 질문

왜 `Metrics` 패널에 다음과 같은 값이 보일 수 있을까?

- `Train / Test = 44445 / 103707`
- `Train / Test = 6007 / 14017`

레거시 Tetracorder는 원래 학습 없이, 스펙트럼의 특정 파장대 특징과 규칙으로 분류하던 것 아니었나?

### UI 변경 이후의 정리된 답변

맞습니다. 원래 레거시 `spectroscopy-tetracorder`는 기본적으로 **spectral library 기반 + expert rule 기반 분광 해석 시스템**이지, 벤치마크용 supervised train/test 분류기가 아닙니다.

그래서 UI도 이제 다음처럼 바뀌었습니다.

- `Legacy default`가 기본 모드
- `Modern evaluation`은 선택형 버튼 모드

이제 `Train / Test`는 사용자가 명시적으로 `Modern evaluation`을 켰을 때만 나타납니다.

즉:

- 기본 UI 동작은 legacy-style interpretation path에 더 가깝고
- `Train / Test`는 선택형 modern evaluation workflow에만 속합니다

### 레거시 Tetracorder는 어떻게 했나?

레거시 시스템은 보통 다음처럼 동작했습니다.

- 센서용 convolved spectral library 준비
- expert-system rule, group, case, feature logic 정의
- 스펙트럼을 library와 rule system에 대조
- material map과 각종 diagnostic product 출력

이 워크플로에서는:

- 보통 benchmark-style `train split`이 없고
- 보통 benchmark-style `test split`도 없으며
- UI에 `Train / Test` 같은 패널이 뜨지도 않고
- 핵심 로직은 modern ML식 supervised fitting이 아니라 spectral library matching + expert rule입니다

따라서 사용자의 직감은 맞습니다. old legacy system은 일반적인 의미의 "train으로 학습하고 test로 평가"하는 구조가 주가 아니었습니다.

### 그럼 선택형 modern mode에는 왜 Train / Test가 있나?

현재 Python 포트는 다음과 같은 데이터셋에서 실용적으로 돌아가도록 설계되었습니다.

- Indian Pines
- Pavia University
- HyRank

이 데이터셋들은 이미 labelled ground-truth pixel을 갖고 있습니다. 현재 구현은 이 라벨을 두 가지 역할로 사용합니다.

1. `Prototype construction`
   labelled pixel 일부를 사용해 각 class의 internal prototype library를 만듭니다.
2. `Held-out evaluation`
   나머지 labelled pixel은 prototype construction에는 쓰지 않고, 현재 Python 파이프라인이 unseen labelled pixel을 얼마나 잘 맞추는지 평가하는 데만 사용합니다.

그래서 사용자가 `Modern evaluation`을 켰을 때 UI의 `Train / Test` 숫자는 다음 뜻입니다.

- `Train`
  현재 실행의 internal prototype set을 만드는 데 사용한 labelled pixel 수
- `Test`
  prototype construction에서는 제외하고 평가에만 사용한 held-out labelled pixel 수

덕분에 metric 패널에서 Accuracy와 F1을 benchmark 사용자들이 익숙한 방식으로 보여 줄 수 있습니다.

### 기본 모드는 이제 legacy Tetracorder에 더 가까운가?

네, 사용자 관점의 워크플로에서는 더 가까워졌습니다. 기본 모드에서 더 이상 benchmark train/test 보고를 전면에 두지 않기 때문입니다.

현재 Python 구현은 여러 Tetracorder 아이디어의 **정신(spirit)** 은 계속 따릅니다.

- spectral matching
- diagnostic absorption-feature reasoning
- group/case rule filtering
- confidence, fit, depth, `fd` 같은 다중 산출물
- per-pixel interpretability

다만 선택형 `Modern evaluation` 모드는 held-out benchmark split을 추가하므로, 이 부분에서는 historical execution model을 그대로 따르지 않습니다.

더 정확히 말하면:

- legacy Tetracorder: external spectral library + expert-system command/rule structure
- current `py-tetracorder`: labelled pixel로 만든 scene-local prototype library + benchmark reporting을 위한 evaluation split

따라서 질문을 이렇게 바꾸면 답은 분명합니다.

- "old Tetracorder 자체가 train/test split을 요구했나?"
  아니요.
- "default `py-tetracorder`가 사용자에게 train/test split을 강제하나?"
  아니요.
- "그래도 `py-tetracorder`가 train/test split을 쓸 수는 있나?"
  네. 다만 선택형 `Modern evaluation` 모드에서만 그렇습니다.

### 그럼 왜 선택형 modern evaluation 모드를 남겨 두나?

현재 프로젝트는 사실 두 가지 목표를 동시에 만족시키려 하기 때문입니다.

1. `Legacy-style interpretability`
   사용자는 spectrum comparison, feature logic, rule-like filtering, map product를 원합니다.
2. `Modern benchmark evaluation`
   사용자는 Accuracy, F1, Macro F1, 그리고 labelled academic dataset에서 재현 가능한 수치도 원합니다.

`Train / Test` split은 두 번째 목표를 깔끔하고 이해하기 쉬운 방식으로 가능하게 해 주되, legacy-style interpretation flow를 원하는 사용자에게 강제하지 않게 됩니다.

### 현재 메트릭을 어떻게 읽어야 하나?

다음 항목을 볼 때:

- `Labelled pixels`
- `Train / Test`
- `Accuracy`
- `F1-Score`

이것은:

- **선택형 Python benchmark pipeline**의 메트릭
- original legacy Tetracorder도 똑같은 supervised split 절차를 썼다는 주장

으로 읽으면 안 됩니다.

그래서 README 전반에서도 현재 결과를 다음처럼 반복해서 설명합니다.

- practical Python baseline
- modernized implementation
- frozen historical stack의 byte-for-byte reproduction은 아님

### 결론

레거시 Tetracorder는 주로:

- spectral library driven
- expert-rule driven
- benchmark train/test classifier가 아님

현재 `py-tetracorder`는 이제 기본적으로:

- legacy-style scene interpretation mode

를 제공하고, 추가로:

- 원하면 labelled benchmark scoring을 위한 optional modern evaluation path

를 제공합니다.

내부 구현은 여전히:

- 그 legacy 아이디어에서 영감을 받았고
- Python-native prototype-matching pipeline으로 구현되었으며
- 필요할 때만 train/test evaluation을 추가하는 형태입니다

즉 이 질문은 아주 타당하며, 이제 정리된 답은 다음입니다. **기본 UI 경로는 legacy-style interpretation path로 동작하고, train/test 기반 benchmark workflow는 명시적으로 켰을 때만 사용하는 선택형 모드입니다.**

### 1. 준비해야 하는 입력

레거시 `spectroscopy-tetracorder`는 실행 전에 다음을 준비해야 합니다.

- 구식 명령 스크립트가 기대하는 형식의 hyperspectral cube
- 센서 정의
- deleted-channel 정의
- restart file
- convolution 된 spectral library
- expert-system command file
- `specpr`, `davinci`, shell script, old binary 환경 구성

대표적인 레거시 워크플로:

1. `specpr` 컴파일
2. `tetracorder` 컴파일
3. 센서용 convolution library 준비
4. dataset command file 준비
5. `cmd-setup-tetrun` 같은 shell command 실행
6. 다수의 결과 디렉터리와 sidecar file 해석

새 `py-tetracorder`는 훨씬 단순합니다.

- 데이터를 `data/` 아래에 배치
- 브라우저나 CLI/API에서 dataset/scene 선택
- `Run analysis` 클릭

대표적인 새 워크플로:

1. `data/indian_pines`, `data/hyrank` 등 지원 구조에 파일 배치
2. Docker 또는 Python backend 실행
3. `http://gnew-office.tplinkdns.com:25023/` 열기
4. dataset 선택
5. 분석 실행
6. 맵에서 픽셀 클릭

### 2. 구체적인 입력 파일 차이

레거시 입력은 command-driven, system-driven 방식입니다.
사용자는 보통 다음을 직접 이해해야 합니다.

- cube path
- library pointer file
- `r1-*` restart file
- deleted channel definition
- group/case rule
- `tetracorder.cmds` 아래 shell command

새 Python 입력은 data-driven 방식입니다.
현재 구현은 다음을 직접 읽습니다.

- Indian Pines, Pavia 같은 `.mat` cube
- HyRank 같은 `.tif` cube
- HyRank용 YAML wavelength description
- 데이터 옆에 놓인 GT raster

예시:

- old style input:
  `/t1/tetracorder.cmds/tetracorder5.26e.cmds/cmd-setup-tetrun arches-np aviris_1995 cube ../cube/cuprite.95.cal.rtgc.v ...`
- new style input:
  `PYTHONPATH=backend python3 -m app.cli --dataset indian_pines`

### 3. 레거시 출력

레거시 `spectroscopy-tetracorder`는 보통 다음과 같은 많은 저수준 산출물을 만듭니다.

- fit image
- depth image
- `fd` image
- grayscale / colormap support file
- case별 다수의 디렉터리
- history / spool file
- instrument-specific support output

이 출력은 강력하지만, 의미가 파일명/디렉터리명/expert-system group에 분산되어 있어 초보자에게는 어렵습니다.

### 4. 새 Python 출력

`py-tetracorder`는 한 번의 실행마다 훨씬 적고 이해하기 쉬운 산출물을 제공합니다.

- `quicklook.png`
  장면의 RGB-style preview
- `gt_segmentation.png`
  GT label 분포 시각화
- `classification.png`
  예측 class map
- `confidence.png`
  confidence surface
- `metadata.json`
  scene shape, class name, metric, runtime, wavelength
- `analysis_arrays.npz`
  UI/API가 쓰는 packed prediction array

저장 위치:

- `outputs/<run_id>/`

### 5. 출력 의미 차이

레거시 출력이 답하는 질문:

- 어떤 expert-system group이 매칭되었는가?
- 어떤 case가 이겼는가?
- 그 물질의 fit/depth/`fd` 결과는 무엇인가?

새 Python 출력이 답하는 질문:

- 이 픽셀은 어떤 class로 예측되었는가?
- confidence는 얼마나 되는가?
- GT class는 무엇인가?
- 클릭한 픽셀의 스펙트럼은 어떻게 생겼는가?
- winning prototype과 얼마나 닮았는가?
- 전체 Accuracy / F1-Score는 얼마인가?

### Clicked pixel vs Winning prototype

스펙트럼 패널에는 두 곡선이 표시됩니다.

- `Clicked pixel`
  사용자가 클릭한 정확한 픽셀의 실제 스펙트럼
- `Winning prototype`
  현재 내부 prototype library에서 그 픽셀에 가장 높은 점수를 준 기준 스펙트럼

이 비교를 통해 사용자는 다음을 판단할 수 있습니다.

- 클릭한 스펙트럼이 예측을 만든 기준 shape와 실제로 얼마나 닮았는가?
- 예측이 물리적으로 설득력 있는가, 아니면 약한 통계적 매칭인가?

### 6. 현재 UI에서 보이는 것

- dataset name
- scene name
- Accuracy
- weighted F1-Score
- macro F1-Score
- image shape
- runtime
- labelled pixel count
- annotated class count
- capability matrix panel
- classification overlay
- 선택된 픽셀 marker
- clicked pixel coordinate
- GT class
- predicted class
- confidence
- clicked pixel spectrum curve
- winning prototype spectrum curve
- 스펙트럼 패널 x,y 좌표 표시
- GT Segmentation panel
- Quicklook panel
- Confidence panel

### 7. 새 버전이 더 쉬운 점

- 분석 워크플로에 컴파일 단계가 필요 없음
- 일반적인 실행에 old command grammar가 필요 없음
- `specpr`, `davinci` 지식 없이 첫 결과를 낼 수 있음
- 브라우저에서 바로 맵 inspection 가능
- 클릭 즉시 GT / Prediction / Spectrum 확인 가능
- Docker Compose 기반 표준 배포 가능

### 8. 아직 레거시와 다른 점

- 원본 legacy command grammar를 byte-for-byte로 파싱하지는 않으며, 그 대신 Python-native modular rule과 UI control로 동일한 사용 흐름을 제공합니다.
- historical compiled execution path 전체를 재사용하지 않고, modern vectorized prototype matching과 library search 엔진으로 재구성했습니다.
- 전체 외부 historical spectral library universe를 그대로 포함하지 않고, 현재 활성 데이터셋에서 reference library를 구성하는 방식으로 동작합니다.
- 목표는 모든 기능을 브라우저에서 직접 실행 가능하게 만드는 것이며, legacy의 파일 포맷을 그대로 재현하는 것은 우선순위가 아닙니다.

## 시각화 패널 의미

### Quicklook

`Quicklook`은 cube의 세 개 spectral band를 이용해 만든 빠른 RGB-style preview입니다.

최종 분류 결과가 아니라, 장면 맥락을 빠르게 이해하기 위한 패널입니다.

- 밝고 어두운 영역 위치
- 구조물, 도로, 필드, 수역의 대략적 위치
- 클릭한 픽셀이 원영상에서 어디에 있는지 확인

### GT Segmentation

`GT Segmentation`은 사용 가능한 ground-truth annotation map의 시각화입니다.

다음을 보여 줍니다.

- 실제로 어떤 픽셀에 label이 있는지
- label된 영역이 공간적으로 어떻게 분포하는지
- 현재 장면에 annotation pixel이 몇 개인지
- class가 몇 개인지

### Classification Map

`Classification Map`은 현재 Python 모델이 예측한 pixel별 class map입니다.

### Confidence

`Confidence`는 현재 Python 분류기에서 winning match의 강도를 나타냅니다.

현재 구현에서는 다음의 결합 결과입니다.

- spectral-angle similarity
- absorption feature depth similarity

값이 높을수록 현재 모델이 더 명확한 매칭을 찾았다는 뜻이고, 낮을수록 예측이 덜 안정적이라는 뜻입니다.

## UI capability mapping

브라우저 UI는 capability matrix를 직접 보여 주어, 사용자가 현재 무엇이 되는지 바로 확인할 수 있게 합니다.

현재 UI가 capability status를 드러내는 방식:

- 접고 펼칠 수 있는 feature-matrix panel
- 접고 펼칠 수 있는 metrics/explanation panel
- 접고 펼칠 수 있는 pixel-analysis panel
- spectral comparison chart
- GT Segmentation / Quicklook / Confidence / Fit / Depth / FD panel
- group/case run control
- 클릭 픽셀 음성 해석 버튼

## 현재 Python 구현이 지원하는 데이터셋

`data/` 아래에 데이터를 배치합니다.

현재 구조에서 기대하는 예시:

- `data/indian_pines/Indian_pines.mat`
- `data/indian_pines/Indian_pines_gt.mat`
- `data/hyrank/TrainingSet/Dioni.tif`
- `data/hyrank/TrainingSet/Dioni_GT.tif`
- `data/hyrank/TrainingSet/Loukia.tif`
- `data/hyrank/TrainingSet/Loukia_GT.tif`
- `data/hyrank/ValidationSet/Erato.tif`
- `data/hyrank/ValidationSet/Kirki.tif`
- `data/hyrank/ValidationSet/Nefeli.tif`
- `data/hyrank/hyrank_satellite.yaml`

## 로컬 CLI

```bash
PYTHONPATH=backend python3 -m app.cli --dataset indian_pines --max-train-per-class 12
PYTHONPATH=backend python3 -m app.cli --dataset hyrank --scene Dioni --max-train-per-class 12
```

결과는 `outputs/<run_id>/` 아래에 저장됩니다.

## 웹 앱

```bash
docker compose up --build
```

현재 Compose 파일은 sibling legacy repository를 backend container 안의 `/legacy/spectroscopy-tetracorder`로 read-only mount합니다. 이 mount가 있어야 live `Legacy Catalog` 패널과 `/api/legacy/catalog` endpoint가 동작하므로, 저장소 배치는 다음처럼 유지해야 합니다.

- `legacy_projects/py-tetracorder`
- `legacy_projects/spectroscopy-tetracorder`

접속 주소:

- `http://localhost:25023`
- `http://gnew-office.tplinkdns.com:25023/`

## 포트 참고

이 스택은 외부 웹 포트 `25023`에 바인딩되도록 설계되었습니다.

만약 `docker compose up` 시 `25023` 포트 충돌이 발생하면, 다른 컨테이너가 이미 그 포트를 사용 중인 것입니다. 현재 호스트에서는 `hsi_web_postgres`가 실제 웹 앱이 아님에도 `25023`을 점유했던 사례가 있었습니다. 공개 URL이 정상 동작하려면 `py-tetracorder`가 `25023`을 소유해야 합니다.

## Pavia University 직선 경계 현상

Pavia University 분류 결과에서는 직선이나 날카로운 선형 경계가 보일 수 있습니다.

현재 Python 구현에서 가장 가능성이 높은 이유는 다음과 같습니다.

- 장면 자체에 긴 인공 구조물 경계와 균질 스트립이 존재
- 분류가 공간 smoothing 없이 pixel-by-pixel로 수행됨
- prototype 기반 할당이 지붕, 도로, 아스팔트 띠, acquisition boundary에서 급격한 class transition을 만듦

즉 보통은 브라우저 렌더링 버그가 아니라, 현재 비공간적 픽셀 기반 알고리즘과 장면 구조가 만든 경계입니다.

## 검증 요약

현재 구현은 요청된 샘플 장면과 실제 동작 중인 API/UI를 통해 검증되었습니다.

대표적인 최근 수치:

- `Indian Pines`
  split 및 환경에 따라 대략 40%대 중반 accuracy
- `HyRank / Dioni`
  split 및 환경에 따라 대략 50%대 중후반 accuracy
- `Pavia University`
  Accuracy 약 `77.39%`
  weighted F1 약 `80.74%`
  macro F1 약 `60.87%`

이 수치는 현재 vectorized prototype-matching 기반 Python 구현의 실용적 baseline이며, 레거시 expert-system과 완전한 동등성을 주장하는 값은 아닙니다.

## 개발

백엔드 테스트:

```bash
cd backend
pytest tests/test_pipeline.py -q
```

프론트엔드 개발 서버:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 4173
```

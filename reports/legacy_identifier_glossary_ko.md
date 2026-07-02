# Legacy Identifier Glossary 한국어

탐색 링크:

- [README.md](../README.md)
- [README_ko.md](../README_ko.md)
- [영문판](legacy_identifier_glossary.md)
- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

이 문서는 UI에 나오는 짧은 legacy 식별자들이 무엇을 뜻하는지, 그리고 그 문자열이 실제 legacy 저장소의 어느 파일에서 어떻게 등장하는지를 파일별 표로 풀어서 설명합니다.

## 왜 이 문서가 필요한가

old Tetracorder 생태계는 RATFOR, specpr, command file, restart file, convolved library list가 함께 돌아가는 구조였습니다. 그래서 브라우저 UI에서 보면 바로 이해되지 않는 약어가 많습니다.

예:

- `GDS33`
- `s06av18a`
- `Legacy candidate cluster 2`
- `cmds.start.t5.26a`
- `getifeat.r`
- `Alunite AL706 Na__ s06av18a=b`
- `Kerogen BK-Cornell s06av18a=a`

이 문서의 목적은 이런 문자열을 사람이 읽을 수 있는 말로 번역하고, 실제 legacy repo의 어떤 파일이 어떤 역할을 하는지 한 단계씩 보여 주는 것입니다.

## 빠른 용어집

| 식별자 | 보이는 위치 | 의미 | 읽는 법 |
| --- | --- | --- | --- |
| `GDS33` | legacy material title | USGS / sample 식별자 | 확률이나 class명이 아니라 샘플 코드로 읽기 |
| `AL706` | legacy material title | Alunite 샘플 코드 | `Alunite`라는 물질명 아래의 샘플 ID로 읽기 |
| `BK-Cornell` | legacy material title | Kerogen 샘플 출처 / 로컬 태그 | class명이 아니라 specimen tag로 읽기 |
| `IH91-2` | legacy material title | Fir_Tree 샘플 ID | vegetation class명이 아니라 샘플 태그 |
| `s06av18a` | legacy material title, convolved library list | 센서별 convolved library family code | “AVIRIS 2018용으로 convolution된 library family”로 읽기 |
| `=a`, `=b`, `=bbb` | convolved title suffix | 같은 재료명 아래의 variant / 처리 계열 | 하나의 title family 안의 하위 엔트리 |
| `Legacy candidate cluster 2` | unlabeled legacy-external output | Python 쪽 임시 unsupervised cluster label | historical material명이 아니라 임시 버킷 |
| `groupname`, `casename` | `group.names.txt` | legacy group / case catalog 선언 | 전문가 시스템의 상위 규칙 버킷 |
| `getifeat.r` | source-file inspector | 일반 feature parser RATFOR routine | diagnostic / must-have feature 선언 읽기 |
| `getnotfeat.r` | source-file inspector | NOT feature parser RATFOR routine | exclusionary logic 읽기 |
| `readforcedisable.r` | source-file inspector | disable mask reader | group/case 비활성화 마스크 읽기 |
| `cmds.start.t5.26a` | source-file inspector | startup command file | runtime setup 시작점 |

## GitHub에서 바로 열 수 있게 복사해 둔 legacy source mirror

아래 파일들은 `py-tetracorder` 저장소 안으로 복사해 두었습니다. 이제 GitHub에서 이 glossary를 읽다가 바로 원문 파일로 넘어갈 수 있습니다.

| 용도 | 복사된 파일 |
| --- | --- |
| naming / convolved library 규칙 | [AAAA.README-add-new-instrument-library.txt](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt) |
| AVIRIS 2018 convolved title 목록 | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) |
| AVIRIS 2018 convolution command file | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) |
| runtime restart binding | [r1-av18a](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/restart_files/r1-av18a) |
| base library list | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) |
| base library reference list | [splib06a.list.ref.txt](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list.ref.txt) |
| major rule block file | [cmd.lib.setup.t5.2e1](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.lib.setup.t5.2e1) |
| historical expanded run log | [history](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/history) |
| startup command file | [cmds.start.t5.26a](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a) |
| group/case catalog | [group.names.txt](../legacy_reference/spectroscopy-tetracorder/tetracorder5.27/group.names.txt) |
| feature parser | [getifeat.r](../legacy_reference/spectroscopy-tetracorder/tetracorder5.27/getifeat.r) |
| NOT-feature parser | [getnotfeat.r](../legacy_reference/spectroscopy-tetracorder/tetracorder5.27/getnotfeat.r) |
| force-disable parser | [readforcedisable.r](../legacy_reference/spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r) |
| reference-setup routine | [reflsetup.r](../legacy_reference/spectroscopy-tetracorder/tetracorder5.27/reflsetup.r) |
| cross-reference change log | [cross-reference.2022-03-13-changes-for-5.2e1.txt](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/changes-documentation/cross-reference.2022-03-13-changes-for-5.2e1.txt) |
| record database | [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) |
| historical AVIRIS95 convolved list | [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) |
| sample description: Alunite | [alunite_al706.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/M/alunite_al706.html) |
| sample description: Europium_Oxide | [euoxide_gds33.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/M/euoxide_gds33.html) |
| sample description: Kerogen | [kerogen_bk-cornell.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/A/kerogen_bk-cornell.html) |
| sample description: Fir_Tree | [firtree_ih91-2.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/V/firtree_ih91-2.html) |

## 먼저 정리: `s06av18a`는 `.r` 파일에 정의된 것이 아니다

사용자 입장에서는 `.r` 파일을 열면 모든 것이 보일 것 같지만, `s06av18a` 같은 문자열은 실제로는 `.r` RATFOR routine보다 다음 계층에서 관리됩니다.

| 파일 계층 | 예시 파일 | 역할 |
| --- | --- | --- |
| naming / workflow 설명 | `sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt` | `s06av18a` 같은 이름을 어떻게 짓는지 설명 |
| restart file | `tetracorder.cmds/tetracorder5.27g.cmds/restart_files/r1-av18a` | `y` device가 어떤 convolved library를 가리키는지 연결 |
| convolved list file | `sl1/usgs/library06.conv/s06av18a.list` | `s06av18a` family 안의 실제 convolved title 목록 |
| convolve command file | `sl1/usgs/library06.conv/conv.s06av18a.cmds` | base library record를 읽어 `s06av18a` title로 변환하는 절차 |
| base reference library | `tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list` | 원본 library title, AREF, FEATANL, DESCRIPT의 출발점 |
| feature / rule parser | `getifeat.r`, `getnotfeat.r`, `reflsetup.r` | 진단 피처와 NOT feature 논리를 읽는 코드 |

즉:

- `s06av18a`는 “`.r` 안의 변수명”이 아니라
- “legacy convolved library family 이름”입니다.

`.r` 파일은 이 family를 직접 만들어내는 곳이 아니라, 그렇게 준비된 title과 feature rule을 읽고 적용하는 쪽입니다.

## `s06av18a`를 가장 정확하게 읽는 방법

legacy README에 따르면 convolved spectral library name은 최대 8자여야 했고, 이름 규칙은 `annccyyd`입니다.

`AAAA.README-add-new-instrument-library.txt` 기준 해석:

| 조각 | 의미 | `s06av18a`에서의 값 |
| --- | --- | --- |
| `a` | spectral library를 뜻하는 접두 | `s` |
| `nn` | library version number | `06` |
| `cc` | convolved spectrometer model/type | `av` = AVIRIS |
| `yy` | year or code | `18` |
| `d` | 해당 연도 / 코드 안의 variant | `a` |

따라서 `s06av18a`는 실무적으로 다음처럼 읽는 것이 가장 안전합니다.

- USGS library06 family를
- AVIRIS 2018 224채널 파장계로 convolution한
- 한 specific variant library

## 파일 1. `AAAA.README-add-new-instrument-library.txt`

이 파일은 `s06av18a`를 가장 사람이 읽기 쉽게 설명하는 상위 문서입니다.

### 핵심 라인 해설

| 파일 라인 성격 | 내용 | 사용자가 이해해야 할 점 |
| --- | --- | --- |
| naming rule | `annccyyd` | `s06av18a`는 임의 문자열이 아니라 규칙적으로 만든 이름 |
| code legend | `av = aviris` | `av`는 센서 family marker |
| example | `s06av18a` | 지금 UI에 보이는 sensor code가 실제로 legacy naming 예시에 포함됨 |
| command example | `./make.new.convol.library.start.file s06av18a 224 ...` | 이 library가 224채널 AVIRIS 2018용으로 생성되었음을 보여 줌 |

### 사용자용 해석

이 파일 덕분에 다음을 알 수 있습니다.

1. `s06av18a`는 random code가 아니다.
2. AVIRIS 2018 224채널용 convolved library를 뜻한다.
3. UI의 `sensor_code = s06av18a`는 현재 픽셀이 그 convolved family의 title들과 비교되고 있다는 뜻이다.

## 파일 2. `restart_files/r1-av18a`

이 파일은 specpr restart context에서 실제 file device가 무엇을 가리키는지를 보여 줍니다.

### 핵심 항목 표

| 항목 | 값 | 의미 |
| --- | --- | --- |
| `iwfl` | `/sl1/usgs/rlib06/r06av18a` | wavelength / resolution 관련 reference 쪽 파일 장치 |
| `iyfl` | `/sl1/usgs/library06.conv/s06av18a` | `y` device가 여는 convolved library 본체 |
| `iwdgt` | `r06av18a` | `w` device short name |
| `inmy` | `s06av18a` | `y` device short name |
| `nchans` | `224` | 이 convolved library가 224채널임을 다시 확인 |
| `itrol(1)` | `Y` | 현재 wavelength file id |
| `itrol(2)` | `6` | wavelength record in use |

### 왜 중요한가

UI에 `s06av18a`가 보일 때, 그건 단순 문자열이 아니라 legacy runtime에서 `y` file device에 실제로 연결되는 convolved library short name입니다.

즉 old Tetracorder는:

- restart file로 file device를 지정하고
- command file에서 그 device를 사용해
- convolved title을 참조하는 방식으로 움직였습니다.

## 파일 3. `s06av18a.list`

이 파일은 `s06av18a` family 안에 어떤 convolved record들이 들어 있는지를 보여 주는 실제 목록입니다.

### 헤더 레코드 표

| record | title | 의미 |
| --- | --- | --- |
| 1 | `USGS Digital Spectral Library: s06av18a` | 이 파일 family 이름 |
| 2 | `Convolved AVIRIS 2018 224 ch library` | 센서 및 채널 수 |
| 6 | `Wavelengths in microns 224 ch AVIRIS18a` | 파장축 record |
| 12 | `Resolution in microns 224 ch AVIRIS18a` | 분해능 record |
| 18 | `Data value = channel number (224 ch)` | 채널 인덱스 reference record |

### 왜 중요한가

이 헤더만으로도:

- `s06av18a`는 AVIRIS 2018용 224채널 convolved library이고
- 각 title은 같은 파장 grid 위에 비교된다는 점을 알 수 있습니다.

## 파일 4. `conv.s06av18a.cmds`

이 파일은 convolved title이 “어떻게 만들어졌는지”를 보여 줍니다.

### 공통 command field 표

| 필드 | 예시 | 의미 |
| --- | --- | --- |
| `==[FILEID]y` | `y` | 출력 / 작업 대상 장치 family 식별 |
| `==[Fout]v` | `v` | 결과를 저장할 대상 file device |
| `==[outwave]V6` | `V6` | 출력 파장 grid record |
| `==[outres]v12 s` | `v12` | 출력 분해능 record |
| `==[inwave]Y6` 또는 `Y60` | `Y6` | 입력에 사용할 파장 record |
| `==[inres]y17` 또는 `y72` | `y17` | 입력 분해능 record |
| `==[Recnum]` | `98`, `109`, ... | 원본 base library record 번호 |
| `==[Title]...` | `Alunite AL706 Na__ s06av18a=b` | convolution 후 저장될 title |
| `<work/convolve.cmds.work` | include file | 실제 convolution 작업을 호출 |

### 사용자용 핵심 해석

이 파일은 “legacy가 외부 reference spectral library를 읽고 센서별 library를 만든다”는 말을 실제로 증명합니다.

흐름은:

1. base library record 번호를 지정
2. 입력 파장 / 분해능 record를 지정
3. target sensor의 출력 파장 / 분해능으로 변환
4. 새 title을 `... s06av18a=...` 형태로 저장

## 파일 5. `splib06a.list`와 `splib06a.list.ref.txt`

이 파일들은 convolved title의 “원본 library 정체”를 보여 줍니다.

### 원본 base reference record 표

| 물질 title | `splib06a.list.ref.txt` record | `splib06a.list` 보조 record | 의미 |
| --- | --- | --- | --- |
| `Alunite AL706 Na__ W1R1Bb AREF` | `966` | `962 DESCRIPT`, `970 FEATANL` | Alunite 샘플 `AL706`의 원본 reference entry |
| `Europium_Oxide GDS33 W1R1Ba AREF` | `7755` | `7750 DESCRIPT`, `7759 FEATANL` | Europium_Oxide 샘플 `GDS33`의 원본 reference entry |
| `Kerogen BK-Cornell W1R1Ba AREF` | `28209` | `28205 DESCRIPT`, `28213 FEATANL` | Kerogen 샘플 `BK-Cornell` 원본 reference |
| `Fir_Tree IH91-2 W1R1Ba AREF` | `29889` | `29885 DESCRIPT`, `29893 FEATANL` | Fir_Tree 샘플 `IH91-2` 원본 reference |

### `DESCRIPT`, `AREF`, `FEATANL`가 뜻하는 것

| tag | 의미 | 사용자 관점에서의 역할 |
| --- | --- | --- |
| `DESCRIPT` | 텍스트 설명 record | 샘플의 설명 문서 |
| `AREF` | spectral reflectance reference | 실제 기준 스펙트럼 |
| `FEATANL` | feature analysis record | 흡수 피처 분석 결과 |

즉 하나의 material title은 실제로:

- 설명 텍스트
- 기준 스펙트럼
- feature-analysis 결과

를 함께 가진 record family입니다.

## 파일 6. `DESCRIPT/*.html`

이 HTML 파일들은 각 샘플 식별자가 실제 sample ID인지 확인시켜 줍니다.

### 샘플 ID 확인 표

| 파일 | title | sample ID |
| --- | --- | --- |
| `DESCRIPT/M/alunite_al706.html` | `Alunite AL706 DESCRIPT` | `AL706` |
| `DESCRIPT/M/euoxide_gds33.html` | `Europium_Oxide GDS33 DESCRIPT` | `GDS33` |
| `DESCRIPT/A/kerogen_bk-cornell.html` | `Kerogen BK-Cornell DESCRIPT` | `BK-...` |
| `DESCRIPT/V/firtree_ih91-2.html` | `Fir_Tree IH91-2 DESCRIPT` | `IH91-2` |

### 왜 중요한가

이 표 덕분에 다음을 분명히 말할 수 있습니다.

- `AL706`, `GDS33`, `BK-Cornell`, `IH91-2`는 score label이 아니다.
- 각각 샘플 / specimen / source tag다.
- UI에서 이런 코드가 보이면 “물질명 아래의 샘플 identity”로 읽어야 한다.

## 대표 title과 실제 legacy group/case rule block 연결

여기서는 “UI에 보이는 material title이 old legacy Tetracorder에서 실제로 어디에 연결되는가”를 정리합니다.

### 대표 title별 group/case 연결 요약

| title | base ref record | convolved `s06av18a` record | old legacy group block | old legacy case block | 비고 |
| --- | --- | --- | --- | --- | --- |
| `Alunite AL706 Na__ s06av18a=b` | `966` | `228` | `group 14` (`1.4-1.5 nrw`) | 직접 확인된 case 없음 | sulfate / alunite doublet narrow OH block |
| `Europium_Oxide GDS33 s06av18a=a` | `7755` | `1722` | 현재 복사한 대표 rule excerpt에서는 direct hit 미확인 | 없음 | library / convolved / record-database evidence는 강함, exact rule block은 분리 추적 필요 |
| `Kerogen BK-Cornell s06av18a=a` | `28209` | `6600` | 현재 복사한 대표 rule excerpt에서는 direct hit 미확인 | 없음 | library / convolved / record-database evidence는 강함, exact rule block은 분리 추적 필요 |
| `Fir_Tree IH91-2 s06av18a=a` | `29889` | `7170` | historical `group 0` 등장, rare-earth search의 NOT reference로도 반복 사용 | `case 2`, `case 3`, `case 4`, `case 5` | vegetation type + band-depth + exclusion reference |

### 왜 `Europium_Oxide`, `Kerogen`은 block이 바로 안 잡히는가

- title의 출처는 `splib06a.list`, `s06av18a.list`, `conv.s06av18a.cmds`에서 매우 명확합니다.
- 하지만 모든 title이 현재 복사한 `cmd.lib.setup.t5.2e1` 대표 excerpt에서 1:1 rule block으로 바로 드러나는 것은 아닙니다.
- 일부는 다른 sensor family, 다른 command set, cross-reference 문서, history log 쪽으로 더 넓게 추적해야 합니다.

따라서 이런 경우는:

- `title provenance`는 확정
- `rule-block provenance`는 현재 복사한 대표 excerpt 기준 direct hit 미확인

으로 적는 것이 정확합니다.

## direct rule hit / cross-reference hit / library-only hit를 분리해서 읽기

old legacy repo는 모든 title이 동일한 방식으로 드러나지 않습니다. 따라서 evidence를 세 단계로 나눠 보는 편이 정확합니다.

| evidence level | 뜻 | 예시 |
| --- | --- | --- |
| direct rule hit | `cmd.lib.setup.t5.2e1` 같은 rule setup 안에서 `group`/`case`와 함께 직접 등장 | `Alunite`, `Fir_Tree` |
| cross-reference hit | command 변경 문서, record database, history에서 센서별 record/use 관계가 보임 | `Europium_Oxide`, `Kerogen` |
| library-only hit | base library / convolved list / description HTML에는 명확히 있지만, 현재 추적한 setup excerpt에서는 direct block이 안 잡힘 | `Europium_Oxide`, `Kerogen`의 현 상태 |

### `Europium_Oxide GDS33` 추가 evidence

| 파일 | 확인 내용 | 의미 |
| --- | --- | --- |
| [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | `splib04t 306 Europium_Oxide GDS33 =a FS358.1` | historical record-number database에 등록됨 |
| [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | `record 1722` | historical AVIRIS95 convolved list에도 동일 record 번호로 존재 |
| [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=Europium_Oxide GDS33 s06av18a=a` | AVIRIS18용 convolved title 생성 규칙이 명확함 |

정리하면:

- `Europium_Oxide GDS33`는 legacy library에 실재하는 valid title이다.
- 여러 sensor-convolved family로 반복 생성된다.
- 하지만 현재 mirrored `cmd.lib.setup.t5.2e1` 대표 excerpt에서는 `Alunite`처럼 바로 한 block으로 드러나지 않는다.

### `Kerogen BK-Cornell` 추가 evidence

| 파일 | 확인 내용 | 의미 |
| --- | --- | --- |
| [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | `splib04t 502 Kerogen BK-Cornell =a FS358.1` | historical record database에 등록됨 |
| [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | `record 6600` | historical AVIRIS95 convolved family에도 안정적으로 존재 |
| [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=Kerogen BK-Cornell s06av18a=a` | AVIRIS18 convolved title 생성 규칙이 존재 |

정리하면:

- `Kerogen BK-Cornell`도 legacy title family로 확실히 존재한다.
- 여러 sensor family에 재생성된다.
- 다만 현재 mirrored rule excerpt 범위에서는 direct diagnostic block이 바로 안 보인다.

### 이번 단계에서 실제로 더 넓게 뒤진 범위

이번 추가 추적에서는 다음까지 넓혀서 확인했습니다.

| 검색 범위 | 결과 |
| --- | --- |
| `tetracorder.cmds` 계열 전체 grep | `Europium_Oxide`, `Kerogen`은 다수의 convolved command/list에 반복 등장 |
| `cmd.lib.setup*`, `history`, `changes-documentation`, `find.rec.numbers` | title provenance와 record mapping은 반복 확인됨 |
| 다른 version family (`5.26e`, `5.27a`, `5.27a2`, `5.27c`, `5.27e`, `5.27f`, `5.27g`) | direct title hit은 대부분 convolved list / record database / cross-reference 쪽에 집중 |

현재 시점의 가장 정확한 결론은:

- `Europium_Oxide GDS33`, `Kerogen BK-Cornell`은 legacy workflow 안에서 분명히 쓰였다.
- 하지만 `Alunite`처럼 사람이 읽기 쉬운 dedicated diagnostic rule block으로 바로 드러나는 예시는 아직 찾지 못했다.
- 즉 “존재하지 않는다”가 아니라, “현재 공개된 / 추적한 setup path에서는 diagnostic block provenance가 더 분산되어 있다”가 맞다.

## `Alunite AL706 Na__ s06av18a=b`의 실제 rule block 읽기

| 항목 | 확인 내용 | 의미 |
| --- | --- | --- |
| group | `group 14` | group 14는 `1.4-1.5 nrw` |
| algorithm | `tricorder-primary` | primary rule matcher |
| material title | `TITLE=Alunite AL706 Na__ s06av95a=b` 및 관련 `s06crj3a=b` | 같은 material family가 sensor별 convolved variant로 반복 등장 |
| output title | `alunite AL706 Na__` | 사람이 읽는 출력 title |
| features | `1.355-1.375`, `1.385-1.415`, `1.453-1.473` 주변 창 | narrow OH / sulfate doublet |
| constraints | `FD-FIT`, `DEPTH-FIT`, `FITALL` | acceptance threshold |
| output products | `fit depth fd` | scene product 생성 |

이건 단순한 title이 아니라:

1. base sample `AL706`
2. sulfate / OH diagnostic window
3. group 14 narrow-band rule
4. `fit/depth/fd` product 출력

이 묶여 있는 실제 legacy rule entry입니다.

## `Fir_Tree IH91-2 s06av18a=a`의 실제 rule block 읽기

이 title은 old legacy에서 여러 군데 재사용됩니다.

### `case 2` vegetation type

| 항목 | 확인 내용 | 의미 |
| --- | --- | --- |
| case | `case 2` | vegetation type 분류 |
| base record | `[splib06] 7170` | Fir_Tree base reference |
| output title | `vegetation.type3 ( fir_tree IH91-2)` | vegetation subtype |
| features | `DLw 0.522 0.552 0.737 0.767` | visible/NIR vegetation signature |
| constraints | `FD-FIT>0.3 0.5`, `DEPTH-FIT>0.3 0.5`, `FITALL` | 판정 기준 |

### `case 3`, `case 4`, `case 5`

| case | output title | feature window | 의미 |
| --- | --- | --- | --- |
| `case 3` | `veg 0.9um-band depth` | `0.870 0.900 1.063 1.093` | 0.9um vegetation band-depth |
| `case 4` | `veg 1.2um-band depth` | `1.063 1.093 1.265 1.305` | 1.2um vegetation band-depth |
| `case 5` | `veg 1.4um-band depth` | `1.265 1.305 1.654 1.690` | 1.4um / water-related band-depth |

### rare-earth search에서의 NOT reference 역할

| 위치 | 의미 |
| --- | --- |
| `group 20`, `group 21` 안의 `NOTGREENVEG` / `.683` 주석 | rare-earth 산화물 탐지 시 vegetation 오탐지를 배제하기 위한 exclusion reference |

즉 `Fir_Tree IH91-2`는:

- vegetation type classifier의 positive reference
- vegetation band-depth case의 positive reference
- rare-earth group의 NOT / exclusion reference

로 동시에 쓰입니다.

## `.r` 파일에서 실제로 무엇을 읽는가

사용자가 “`s06av18a`가 정의된 `.r` 파일을 열어서 정리해 달라”고 했을 때, 정확한 설명은 다음입니다.

- `s06av18a`라는 문자열 그 자체는 list/cmd/restart 파일 계층에 있다.
- `.r` 파일은 그 title과 rule syntax를 해석하는 parser / setup engine이다.

### `getifeat.r`

| 항목 | 내용 | 사용자가 봐야 할 포인트 |
| --- | --- | --- |
| subroutine | `getifeat` | feature block parser |
| 핵심 역할 | `define features` 블록 파싱 | `f1a Dw ...`, `weight`, `ignore`, `mode`, `move` 등을 읽음 |
| feature importance 문자 | `O`, `W`, `D`, `M`, `?` | optional / weak / diagnostic / must-have 계열 |
| NOT 처리 | `n`이면 `getnotfeat`로 넘김 | 일반 feature와 NOT feature 분기 |

### `getnotfeat.r`

| 항목 | 내용 | 사용자가 봐야 할 포인트 |
| --- | --- | --- |
| subroutine | `getnotfeat` | NOT-feature parser |
| 예시 문법 | `n1a NOT [NOTGREENVEG] 1 0.50a 0.5` | disqualifying feature가 보이면 현재 material을 배제 |
| 핵심 역할 | exclusion reference 파싱 | vegetation 배제 로직과 직접 연결 |

### `readforcedisable.r`

| 항목 | 내용 | 사용자가 봐야 할 포인트 |
| --- | --- | --- |
| subroutine | `readforcedisable` | `DISABLE/force-disable.txt` reader |
| 핵심 배열 | `groupfdisable`, `casefdisable` | group/case 강제 비활성화 |
| UI 연결 | current `Disable groups`, `Disable cases`의 legacy 원형 | old system에도 disable mask가 있었음 |

### `reflsetup.r`

| 항목 | 내용 | 사용자가 봐야 할 포인트 |
| --- | --- | --- |
| subroutine | `reflsetup` | reference setup engine |
| 핵심 역할 | alternate library, output, feature-output setup | 전체 reference parsing의 앞단 |
| significance | title 이름을 직접 정의하진 않지만, 어떤 reference set을 쓸지 정하는 상위 routine | rule 해석 엔진의 입구 |

## title별로 “어느 파일 종류에 무엇이 들어 있는가” 압축 표

### `Alunite AL706 Na__ ...`

| 파일 종류 | 실제 파일 | 들어 있는 것 |
| --- | --- | --- |
| sample description | [alunite_al706.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/M/alunite_al706.html) | sample ID `AL706` |
| base reference | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) | `AREF`, `DESCRIPT`, `FEATANL` |
| convolved title | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | `record 228` |
| convolve recipe | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=... s06av18a=b` |
| diagnostic rule block | [cmd.lib.setup.t5.2e1](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.lib.setup.t5.2e1) | group 14 narrow OH / sulfate rule |

### `Kerogen BK-Cornell ...`

| 파일 종류 | 실제 파일 | 들어 있는 것 |
| --- | --- | --- |
| sample description | [kerogen_bk-cornell.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/A/kerogen_bk-cornell.html) | sample/source 설명 |
| base reference | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) | `28209 AREF`, 주변 `DESCRIPT`, `FEATANL` |
| convolved title | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | `record 6600` |
| historical AVIRIS95 title | [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | `record 6600`, historical AVIRIS95 persistence |
| convolve recipe | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=... s06av18a=a` |
| record database | [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | FS358.1 계열 historical record mapping |
| exact rule block | 현재 복사한 대표 excerpt에서 direct hit 미확인 | provenance는 확정, exact rule-block tracing은 추가 추적 대상 |

## 이제 질문에 나온 title들을 하나씩 정리

아래 표는 사용자가 직접 물어본 title들이 어떤 파일 층을 거쳐 만들어지는지 요약합니다.

### A. `Alunite AL706 Na__ s06av18a=b`

| 파일 | 확인된 값 | 의미 |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `966` | 원본 AREF entry |
| `WORK/splib06a.list` | `966 AREF`, `962 DESCRIPT`, `970 FEATANL` | 원본 library family 구성 |
| `sl1/usgs/library06/DESCRIPT/M/alunite_al706.html` | `SAMPLE_ID: AL706` | `AL706`는 샘플 코드 |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Alunite AL706 Na__ s06av18a=b` | AVIRIS18a용 convolved title 생성 규칙 |
| `sl1/usgs/library06.conv/s06av18a.list` | record `228` | 최종 convolved record |

#### 사용자용 해석

- `Alunite`는 물질명
- `AL706`는 샘플 코드
- `Na__`는 title 안의 보조 서술자
- `s06av18a`는 AVIRIS 2018 convolved family
- `=b`는 그 family 안의 variant suffix

### B. `Europium_Oxide GDS33 s06av18a=a`

| 파일 | 확인된 값 | 의미 |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `7755` | 원본 AREF entry |
| `WORK/splib06a.list` | `7755 AREF`, `7750 DESCRIPT`, `7759 FEATANL` | 원본 library family 구성 |
| `sl1/usgs/library06/DESCRIPT/M/euoxide_gds33.html` | `SAMPLE_ID: GDS33` | `GDS33`는 샘플 ID |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Europium_Oxide GDS33 s06av18a=a` | convolved title 생성 규칙 |
| `sl1/usgs/library06.conv/s06av18a.list` | record `1722` | 최종 convolved record |

#### 사용자용 해석

- `GDS33`는 score가 아니라 샘플 코드
- `=a`는 suffix variant
- UI에 이 title이 보이면 “Europium Oxide의 GDS33 샘플이 AVIRIS18a library 안에서 ranking 상위에 올랐다”로 읽으면 됩니다.

### C. `Kerogen BK-Cornell s06av18a=a`

| 파일 | 확인된 값 | 의미 |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `28209` | 원본 AREF entry |
| `WORK/splib06a.list` | `28209 AREF`, `28205 DESCRIPT`, `28213 FEATANL` | 원본 library family 구성 |
| `sl1/usgs/library06/DESCRIPT/A/kerogen_bk-cornell.html` | `TITLE: Kerogen BK-Cornell DESCRIPT` | `BK-Cornell`은 샘플 / 출처 태그 |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Kerogen BK-Cornell s06av18a=a` | convolved title 생성 규칙 |
| `sl1/usgs/library06.conv/s06av18a.list` | record `6600` | 최종 convolved record |

#### 사용자용 해석

- `Kerogen`은 물질명
- `BK-Cornell`은 label class가 아니라 specimen / source tag
- `s06av18a=a`는 AVIRIS18a용 convolved output title

### D. `Fir_Tree IH91-2 s06av18a=a`

| 파일 | 확인된 값 | 의미 |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `29889` | 원본 AREF entry |
| `WORK/splib06a.list` | `29889 AREF`, `29885 DESCRIPT`, `29893 FEATANL` | 원본 library family 구성 |
| `sl1/usgs/library06/DESCRIPT/V/firtree_ih91-2.html` | `SAMPLE_ID: IH91-2` | `IH91-2`는 샘플 ID |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Fir_Tree IH91-2 s06av18a=a` | convolved title 생성 규칙 |
| `sl1/usgs/library06.conv/s06av18a.list` | record `7170` | 최종 convolved record |

#### 사용자용 해석

- `Fir_Tree`는 vegetation-type family
- `IH91-2`는 샘플 ID
- UI에 이것이 보인다고 해서 benchmark GT class `Wheat`처럼 supervised label을 의미하는 것은 아닙니다.

## `=a`, `=b`, `=bbb`는 도대체 무엇인가

legacy repo 전체를 보면 같은 title에 다음과 같은 suffix가 반복됩니다.

- `=a`
- `=b`
- `=c`
- `=bbb`
- `=bb_`
- `=cc_`

이 suffix들은 오늘날의 깔끔한 공개 schema처럼 문서화된 JSON field가 아니라, 당시 convolved / processed variant를 title에 직접 붙여 구분하던 관습에 가깝습니다.

안전한 해석은 다음과 같습니다.

| suffix | 안전한 해석 |
| --- | --- |
| `=a`, `=b`, `=c` | 같은 material family 안의 주요 convolved variant |
| `=bbb`, `=bb_`, `=cc_` | 추가 가공 / 보조 variant 계열 |

즉 사용자는:

- suffix를 “클래스 확률의 서열”로 읽지 말고
- “같은 물질 title family 내부의 하위 entry”로 읽는 편이 맞습니다.

## 왜 `.r` 파일도 같이 중요하냐

위 문자열들은 주로 list / cmd / restart / html 문서 계층에서 발견되지만, `.r` 파일은 여전히 중요합니다. 이유는:

- `getifeat.r`는 diagnostic / must-have feature를 읽고
- `getnotfeat.r`는 NOT feature를 읽고
- `readforcedisable.r`는 group/case disable을 읽고
- `reflsetup.r`는 `D`, `M`, `O`, `W`, exclusion 구조를 설명하기 때문입니다.

즉:

- identifier의 “이름과 출처”는 list/cmd 계층에 있고
- identifier를 “어떤 규칙으로 해석할지”는 `.r` parser 계층에 있습니다.

## 현재 Python UI에서 이것을 어떻게 읽어야 하나

### `Legacy external candidates`

이 패널의 title은 현재:

- old library naming을 최대한 보존한 문자열
- 즉 사람이 보기엔 다소 거친 historical title

입니다.

따라서 다음처럼 읽어야 합니다.

| UI 문자열 | 읽는 방법 |
| --- | --- |
| `Europium_Oxide GDS33 s06av18a=a` | Europium Oxide의 GDS33 샘플, AVIRIS18a convolved variant |
| `Alunite AL706 Na__ s06av18a=b` | Alunite의 AL706 샘플, Na 서술자가 붙은 AVIRIS18a convolved variant |
| `Kerogen BK-Cornell s06av18a=a` | Kerogen의 BK-Cornell 샘플 |
| `Fir_Tree IH91-2 s06av18a=a` | Fir_Tree의 IH91-2 샘플 |

### `Legacy candidate cluster N`

이건 위 title과 다릅니다.

- library title이 아니라
- Python이 unlabeled scene에서 임시로 만든 cluster label입니다.

## 사용자에게 실용적인 읽기 팁

현재 UI를 읽을 때는:

- `GDS33`, `AL706`, `BK-Cornell`, `IH91-2`를 sample ID / specimen tag로 보기
- `s06av18a`를 센서별 convolved library family code로 보기
- `=a`, `=b`, `=bbb`를 하위 variant suffix로 보기
- `Legacy candidate cluster N`을 임시 scene-side bucket으로 보기
- group/case score를 probability가 아니라 heuristic ranking score로 보기
- title이 너무 낯설면 이 문서의 “파일별 표”를 다시 참조하기

## 이어서 읽을 문서

- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)
- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)
- [영문판 glossary](legacy_identifier_glossary.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

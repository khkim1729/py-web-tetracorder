# Cuprite Two-Pixel Group/Case Walkthrough

Quick links:

- [README](../README.md)
- [README_ko](../README_ko.md)
- [Korean version](cuprite_two_pixel_group_case_walkthrough_ko.md)
- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)
- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)

This report follows two real Cuprite 1995 pixels through the current `py-tetracorder` pipeline and relates them to the shipped legacy `spectroscopy-tetracorder/cuprite95` example.

The two pixels are:

- `Pixel A`: `(x=91, y=343)`
- `Pixel B`: `(x=381, y=313)`

Both are real pixels from the current Cuprite scene loaded from:

- [data/cuprite1995/cuprite.95.cal.rtgc.v](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/data/cuprite1995/cuprite.95.cal.rtgc.v)
- [data/cuprite1995/cuprite.95.cal.rtgc.v.hdr](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/data/cuprite1995/cuprite.95.cal.rtgc.v.hdr)

## Scope

This report answers four practical questions:

1. Which command do I run in legacy Tetracorder and in `py-tetracorder`?
2. Which code files and line ranges are responsible for Cuprite input, analysis, and output writing?
3. For two real Cuprite pixels, how do `group -> case -> fit/depth/fd` play out in the Python port?
4. Do the legacy Cuprite outputs and Python Cuprite outputs actually match?

## Commands To Run

### Legacy Tetracorder

The shipped legacy example includes an install command stub in:

- [spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1:1)

The core command shown there is:

```bash
/t1/tetracorder.cmds/tetracorder5.26e.cmds/cmd-setup-tetrun  test5.26e1  aviris_1995 \
                cube ../cube/cuprite.95.cal.rtgc.v  0.00005  \
                -T 10 50 C  -P  0.8 1.1 bar image png  shortcubeid cuprite95
```

The run script in the shipped example is:

- [spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:1)

Practical invocation:

```bash
cd /data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1
./cmd.runtet cube
```

Important caveat:

- this requires the original legacy executables such as `/usr/local/bin/tetracorder5.26`
- this repository already ships a historical Cuprite output tree, so you can inspect the results even if you do not rerun the binary locally

### py-tetracorder

Run the stack:

```bash
cd /data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder
docker compose up -d --build
```

Trigger Cuprite analysis:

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

Inspect the two pixels:

```bash
curl -s "http://127.0.0.1:25023/api/results/<RUN_ID>/pixel?x=91&y=343"
curl -s "http://127.0.0.1:25023/api/results/<RUN_ID>/pixel?x=381&y=313"
```

## Flow Charts

The paper screenshot [src/0005_paper_fig1.png](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/src/0005_paper_fig1.png) shows the generalized legacy Tetracorder logic. The two diagrams below restate that logic in project-specific form.

### Legacy Cuprite Flow

```mermaid
flowchart TD
    A[Cuprite 1995 cube<br/>cuprite.95.cal.rtgc.v] --> B[cmd-setup-tetrun<br/>aviris_1995 setup]
    B --> C[cmd.runtet cube]
    C --> D[cmds.start.t5.26a]
    E[Instrument-convolved library<br/>AVIRIS 1995 family] --> D
    D --> F[Disable out-of-range references<br/>deleted channels and physical constraints]
    F --> G[Run group searches<br/>group.1um group.2um group.veg ...]
    G --> H[Compute per-reference fit depth fd]
    H --> I{Does a group answer survive?}
    I -- No --> J[Write non-detect / zero outputs]
    I -- Yes --> K[Write group outputs]
    K --> L{Does that answer call a case?}
    L -- No --> M[Move to next group]
    L -- Yes --> N[Run case branch<br/>case.ep-cal-chl or case.carbonate-2feat ...]
    N --> O[Compute case fit depth fd]
    O --> P[Write case outputs<br/>fit.gz depth.gz fd.gz and browse overlays]
    P --> M
    M --> Q{More groups?}
    Q -- Yes --> G
    Q -- No --> R[Compose results.group.*<br/>results.case.* color.results*]
```

What the decision diamonds mean in practice:

- `Does a group answer survive?`
  This means the current group produced at least one material/reference result that remains valid after feature fitting, physical constraints, disabled-channel handling, and post-fit result constraints. In legacy Tetracorder this is not a single public `if score > X` number in one README line. It is the combined effect of the group command definitions, feature constraints, and result filtering. In the shipped Cuprite tree, the practical evidence is that some group or case outputs are nonzero / clustered and others are written as `zero`, `none`, `maybe`, `Great`, or `WOW` in [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1).
- `Does that answer call a case?`
  This means the surviving group result belongs to an interpretation family that the expert-system command set routes into a follow-on case analysis. The 2024 paper flowchart says that sometimes an answer calls for additional analyses through a new action, and then a case is defined for that action. In Cuprite, the existence of directories such as `case.ep-cal-chl` and `case.carbonate-2feat` shows that some first-pass group outcomes trigger these narrower follow-up branches rather than stopping at the group output.
- `More groups?`
  This simply means the command file still has more configured groups to evaluate. In [cmds.start.t5.26a](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54), the Cuprite run enumerates a long ordered list of groups, and the engine cycles through them until the active list is exhausted. So the criterion is not spectral success or failure; it is whether the configured group catalog still has another group branch to run.

### py-tetracorder Cuprite Flow

```mermaid
flowchart TD
    A[Cuprite ENVI cube<br/>data/cuprite1995] --> B[presets.py registers dataset]
    B --> C[data.py load_dataset]
    C --> D[main.py POST api/analyze]
    D --> E[engine.py cached_analysis_run]
    E --> F[run_analysis]
    F --> G[Unlabelled legacy-external path]
    G --> H[Build unsupervised scene clusters]
    H --> I[Score all pixels against scene-local prototypes]
    I --> J[Write quicklook classification confidence]
    I --> K[advanced.py scene_feature_products<br/>fit depth fd PNGs]
    J --> L[analysis_arrays.npz + metadata.json]
    K --> L
    L --> M[GET api/results/run_id/pixel]
    M --> N[pixel_report computes fit depth fd]
    N --> O[advanced_pixel_analysis ranks legacy titles]
    O --> P[UI shows title group case cluster]
```

The same three questions map into the Python port like this:

- `Does a group answer survive?`
  In `py-tetracorder`, this is approximated by whether the clicked pixel ends up with a strong enough winning prototype / feature profile that the legacy-external ranking can assign a top group bucket. The current code path computes scene-local winners first, then ranks external titles into group buckets. So survival is reconstructed from the best available pixel-level spectral match rather than from the original binary's exact branch state.
- `Does that answer call a case?`
  In the current port, this is approximated by whether the same legacy-external ranking also finds a strongest case bucket for the clicked pixel. For the two Cuprite pixels in this report, the broad group is `2 to 2.5-micron region narrow` and the strongest follow-on case bucket is `ep-chlor-cal`.
- `More groups?`
  In the current port, this corresponds to iterating over the parsed historical group catalog and scoring the clicked pixel against each active bucket. If the group list still has unvisited entries, the ranking continues; otherwise the breakdown is complete.

## Decision Criteria: what those three legacy questions really mean

The most important nuance is that the legacy system was not built around one modern scalar confidence threshold.

### `Does a group answer survive?`

For legacy Tetracorder, this decision is the result of several layers acting together:

1. the material/reference must belong to the current group's spectral family
2. required diagnostic features must be available and not invalidated by deleted channels or physical constraints
3. the `fit`, `depth`, and `fd` style calculations must produce a result that survives the group's constraint logic
4. post-fit result filtering decides whether the answer is effectively a non-detect, weak candidate, or usable answer

The shipped Cuprite files do not expose that decision as a single plain-English boolean log per pixel. Instead, you see the aftereffects in the output families:

- scene products with obvious nonzero signal
- clustered outputs in `results.cluster`
- qualitative labels such as `zero`, `none`, `maybe`, `Great`, `WOW`

So the correct reading is:

- not “one universal threshold”
- but “feature fit plus rule/constraint filtering inside the current group”

### `Does that answer call a case?`

This question means:

- the current group result was not the end of interpretation
- the expert system decided that a narrower follow-up analysis was relevant

Why this happens:

- a broad group can identify a spectral family, but not the exact subtype or mixture logic
- a case then applies a more specialized interpretation recipe only where it makes sense

For Cuprite, examples are:

- `group 2 -> case.ep-cal-chl`
- `group 2 -> case.carbonate-2feat`
- vegetation-oriented groups -> vegetation cases such as `case.red-edge` or `case.veg.type`

So the “criterion” is not random branching. It is encoded in the expert-system command structure and in which families are designed to trigger additional follow-up analyses.

### `More groups?`

This is the simplest of the three.

It just means:

- Tetracorder has not yet finished cycling through the active configured group list

For Cuprite, that active list is defined in [cmds.start.t5.26a](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54), where multiple groups are enumerated in order.

Important consequence:

- a group can fail and the system still moves on to the next group
- a group can succeed, optionally call a case, and then the system still moves on to the next group

So `More groups?` is an iteration-control question, not a material-fit question.

## Code Path With Line References

### Legacy Cuprite Path

The legacy Cuprite flow is mostly shell-script and command-file driven rather than HTTP/API driven.

Main entry points:

- [CMD.example.install-5.26e1:9-11](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/CMD.example.install-5.26e1:9)
  sets up the Cuprite run with `cmd-setup-tetrun`
- [cmd.runtet:21-25](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:21)
  points to the legacy executables
- [cmd.runtet:37-53](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:37)
  selects `cmds.start.t5.26a` for cube mode
- [cmd.runtet:95-109](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.runtet:95)
  binds the Cuprite cube path
- [cmds.start.t5.26a:54-89](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:54)
  defines the legacy group strategy
- [cmds.start.t5.26a:94-117](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:94)
  binds group and case directories
- [cmds.start.t5.26a:129-136](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a:129)
  enters `mode cube` and points to `../cube/cuprite.95.cal.rtgc.v`

### Python Cuprite Path

Main Python entry points:

- [backend/app/presets.py:107-114](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/presets.py:107)
  registers the Cuprite dataset and its ENVI paths
- [backend/app/data.py:139-187](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/data.py:139)
  parses the ENVI header, memmaps the cube, and sanitizes invalid pixels
- [backend/app/data.py:238-260](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/data.py:238)
  loads the dataset bundle
- [backend/app/main.py:49-67](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/main.py:49)
  exposes `POST /api/analyze`
- [backend/app/engine.py:176-228](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:176)
  enters `run_analysis`, detects unlabeled mode, and takes the `legacy_external_convolved` branch
- [backend/app/engine.py:238-255](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:238)
  applies disabled group/case filters and scores all pixels
- [backend/app/engine.py:323-335](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:323)
  writes `quicklook.png`, `classification.png`, `confidence.png`, and `analysis_arrays.npz`
- [backend/app/advanced.py:74-104](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/advanced.py:74)
  writes `fit.png`, `depth.png`, and `fd.png`
- [backend/app/engine.py:337-369](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:337)
  writes `metadata.json` and warms caches
- [backend/app/engine.py:431-507](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:431)
  computes pixel-level `fit_value`, `depth_value`, `fd_value`, and `feature_diagnostics`
- [backend/app/advanced.py:107-212](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/advanced.py:107)
  ranks legacy titles, infers group/case buckets, and returns the interactive pixel interpretation

## Two Real Cuprite Pixels

These values were collected from a real local `py-tetracorder` Cuprite run with:

- `dataset_name = cuprite1995`
- `scene_name = Cuprite 1995`
- `analysis_mode = legacy`
- `reference_source = legacy_external_convolved`
- `force_unlabelled = true`

### Summary Table

| Pixel | Top title | Inferred group | Inferred case | Confidence | Fit | Depth | FD |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `(91, 343)` | `Calcite+Dolomite.5 AMX8 s06av18a=b` | `2 to 2.5-micron region narrow` | `ep-chlor-cal` | `0.8514` | `0.9611` | `0.6869` | `0.6602` |
| `(381, 313)` | `Calcite+Dolomite.5 AMX8 s06av18a=b` | `2 to 2.5-micron region narrow` | `ep-chlor-cal` | `0.8117` | `0.9627` | `0.5852` | `0.5634` |

### Pixel A: `(91, 343)`

Observed Python output:

- top title: `Calcite+Dolomite.5 AMX8 s06av18a=b`
- expected group: `2 to 2.5-micron region narrow`
- expected case: `ep-chlor-cal`
- `fit = 0.9611`
- `depth = 0.6869`
- `fd = 0.6602`

Most important feature windows:

| Window | Reference depth | Observed depth | Local fit | Local FD |
| :--- | ---: | ---: | ---: | ---: |
| `1332.06 - 1361.94 - 1391.82 nm` | `3.0670` | `2.2656` | `0.9291` | `0.7155` |
| `1869.60 - 1889.95 - 1920.09 nm` | `0.1309` | `0.0717` | `0.8721` | `0.5549` |
| `1391.82 - 1421.70 - 1451.58 nm` | `0.0886` | `0.1051` | `0.9740` | `0.8087` |
| `2170.38 - 2200.31 - 2230.22 nm` | `0.0510` | `0.0621` | `0.9977` | `0.8024` |
| `1910.05 - 1940.18 - 1970.28 nm` | `0.0485` | `0.0000` | `0.9327` | `0.3438` |

Interpretation:

- the pixel fits its winning scene-local prototype very well in overall shape
- the depth score is lower than the fit score, so the absorption-strength agreement is weaker than the shape agreement
- the strongest local evidence comes from the `1.33-1.45 um` and `2.17-2.23 um` neighborhoods
- the Python legacy-external ranking then maps that internal spectral evidence into `group 2` and `case 6`

### Pixel B: `(381, 313)`

Observed Python output:

- top title: `Calcite+Dolomite.5 AMX8 s06av18a=b`
- expected group: `2 to 2.5-micron region narrow`
- expected case: `ep-chlor-cal`
- `fit = 0.9627`
- `depth = 0.5852`
- `fd = 0.5634`

Most important feature windows:

| Window | Reference depth | Observed depth | Local fit | Local FD |
| :--- | ---: | ---: | ---: | ---: |
| `1332.06 - 1361.94 - 1391.82 nm` | `2.9453` | `3.3811` | `0.9638` | `0.8313` |
| `1879.90 - 1910.05 - 1940.18 nm` | `0.3649` | `0.5198` | `0.7922` | `0.5184` |
| `402.54 - 431.71 - 460.99 nm` | `0.0801` | `0.0411` | `0.9912` | `0.6098` |
| `1401.78 - 1431.66 - 1461.54 nm` | `0.0475` | `0.1050` | `0.9802` | `0.2929` |
| `2170.38 - 2200.31 - 2230.22 nm` | `0.0376` | `0.0236` | `0.9979` | `0.6885` |

Interpretation:

- the overall shape fit is again strong
- the depth agreement is weaker than for Pixel A, which is why `FD` falls from `0.6602` to `0.5634`
- the same broad `group 2 -> case 6` path survives, but the local feature balance is not identical
- this is a good example of two pixels reaching the same broad legacy explanation while still differing in feature-level strength

## How `group pass -> case entry` should be read for these two pixels

For both pixels, the current Python path says:

1. the strongest legacy external bucket is `group 2`
2. inside the case buckets, the strongest is `case 6 = ep-chlor-cal`
3. the top historical title in that bucket is `Calcite+Dolomite.5 AMX8 s06av18a=b`

That does **not** mean the legacy binary literally logged a per-pixel branch trace saying “Pixel A entered case 6.”

It means:

- the current Python port reconstructs the most plausible legacy-style branch for the clicked pixel
- the inferred path is consistent with the material families visible in the shipped legacy Cuprite outputs, especially:
  - [results.group.2um](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.group.2um)
  - [results.case.ep-cal-chl](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.case.ep-cal-chl)

## Which legacy files correspond most closely to these two pixels?

The shipped legacy example does not provide a simple browser-ready JSON record that says “pixel `(91, 343)` matched file X.”

Instead, it provides scene-level product families:

- group-level browse/result families such as `results.group.2um`
- case-level browse/result families such as `results.case.ep-cal-chl`
- summary tables such as [results.cluster](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/spectroscopy-tetracorder/cuprite95/test5.26e1/results.cluster:1)

For the current two pixels, the closest legacy families are:

| Python inference | Closest shipped legacy family | Why |
| :--- | :--- | :--- |
| `group = 2 to 2.5-micron region narrow` | `results.group.2um` | that directory contains the narrow `2-2.5 um` mineral-family outputs |
| `case = ep-chlor-cal` | `results.case.ep-cal-chl` | that directory contains the epidote-chlorite-calcite follow-on outputs |
| top title `Calcite+Dolomite.5 ...` | `case.ep-cal-chl/calcite.fd.gz` and carbonate-related `results.group.2um` overlays | the legacy Cuprite tree contains calcite/carbonate-style outputs in exactly those group/case branches |

## Fit/Depth/FD interpretation for the two pixels

For these two pixels, the current Python interpretation is:

- `Fit` is high for both pixels, so both spectra resemble their winning prototype in overall shape
- `Depth` is noticeably lower than `Fit`, so the absorption-feature strength match is less perfect than the shape match
- `FD` is the combined gate: Pixel A is stronger than Pixel B because its depth agreement is better

That is exactly why this report uses both pixels rather than one:

- they share the same broad group/case branch
- but they are not identical at feature level

## Are the legacy Cuprite outputs and Python Cuprite outputs actually the same?

Short answer:

- `qualitatively related`: yes
- `byte-for-byte or file-for-file the same`: no

### What is similar

- same Cuprite scene family
- same broad legacy interpretation vocabulary
- same conceptual use of `group`, `case`, `fit`, `depth`, and `fd`
- same general carbonate / epidote-chlorite-calcite search neighborhood for the two chosen pixels

### What is different

- legacy Tetracorder writes a large hierarchical output tree
- `py-tetracorder` writes a compact scene-oriented output folder
- legacy example outputs are material-map families and browse products
- Python output is an interactive scene map plus on-demand pixel diagnostics
- the current Python path uses scene-local clustering plus a legacy-title ranking layer
- the current Python path does **not** replay the original legacy binary and command stream in a byte-equivalent way

### Practical conclusion

For these two Cuprite pixels, the current Python port is best understood as:

- preserving the broad legacy interpretation path
- exposing it in a modern interactive form
- but not yet reproducing the exact original legacy output tree or exact numeric internals

That means the Python output is useful for analysis, but it should not yet be described as a strict one-to-one recreation of the shipped legacy Cuprite run.

# py-tetracorder

Quick links:

- [README_ko](README_ko.md)
- [Winning Prototype Deep Dive](reports/winning_prototype_deep_dive.md)
- [Winning Prototype Deep Dive Korean](reports/winning_prototype_deep_dive_ko.md)
- [Unlabelled Scene and External Library Workflow](reports/unlabelled_external_library_workflow.md)
- [Unlabelled Scene and External Library Workflow Korean](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary Korean](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](reports/legacy_benchmark_58class_walkthrough_ko.md)
- [Cuprite Two-Pixel Group/Case Walkthrough](reports/cuprite_two_pixel_group_case_walkthrough.md)
- [Cuprite Two-Pixel Group/Case Walkthrough Korean](reports/cuprite_two_pixel_group_case_walkthrough_ko.md)
- [Legacy Tetracorder Spec CSV](reports/specs/legacy_tetracorder_spec.csv)
- [py-tetracorder Spec CSV](reports/specs/py_tetracorder_spec.csv)
- [Legacy vs py Comparison CSV](reports/specs/legacy_vs_py_comparison.csv)
- [Legacy vs py Comparison Summary](reports/specs/legacy_vs_py_comparison.md)

`py-tetracorder` is a Python-first, browser-accessible rework of the legacy `spectroscopy-tetracorder` system.

The legacy codebase is a large RATFOR/Fortran/C expert-system stack centered on spectral identification and mapping. This project does not claim byte-for-byte equivalence with that implementation. Instead, it ports the most usable workflow pieces into a modern Python service and UI so users can load a hyperspectral scene, run analysis, inspect per-pixel results, and compare spectra directly in the browser.

This repository currently provides:

- a FastAPI backend for scene loading, analysis, metrics, and pixel inspection
- a React UI for dataset selection, result visualization, GT comparison, and spectral inspection
- Docker Compose deployment on external port `25023`
- CLI and API access for scripted workflows
- cached dataset loading in RAM to speed repeated analyses and pixel queries
- warmed result-array and legacy-library caches so the first pixel click after `Run analysis` is faster than before
- an in-repo `legacy_reference/` mirror of the legacy text/command source tree so users can inspect historical `.r`, command, and setup files without leaving this repository

Public URL on the current host:

- `http://gnew-office.tplinkdns.com:25023/`
- GitHub repository: `https://github.com/khkim1729/py-web-tetracorder.git`

## Table of contents

- [Current UI layout](#current-ui-layout)
- [Additional Mars external-source scenes](#additional-mars-external-source-scenes)
- [UI screenshots](#ui-screenshots)
- [Repositories and roles](#repositories-and-roles)
- [What the legacy `spectroscopy-tetracorder` does](#what-the-legacy-spectroscopy-tetracorder-does)
- [Capability matrix: legacy vs current `py-tetracorder`](#capability-matrix-legacy-vs-current-py-tetracorder)
- [How `py-tetracorder` works](#how-py-tetracorder-works)
- [How to read `Legacy-style predictions`](#how-to-read-legacy-style-predictions)
- [Cuprite 1995: legacy group/case workflow and outputs](#cuprite-1995-legacy-groupcase-workflow-and-outputs)
- [Input and output differences](#input-and-output-differences)
- [Winning Prototype Deep Dive (English)](reports/winning_prototype_deep_dive.md)
- [Winning Prototype Deep Dive (Korean)](reports/winning_prototype_deep_dive_ko.md)
- [Unlabelled Scene and External Library Workflow (English)](reports/unlabelled_external_library_workflow.md)
- [Unlabelled Scene and External Library Workflow (Korean)](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary (English)](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary (Korean)](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough (English)](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough (Korean)](reports/legacy_benchmark_58class_walkthrough_ko.md)
- [Cuprite Two-Pixel Group/Case Walkthrough (English)](reports/cuprite_two_pixel_group_case_walkthrough.md)
- [Cuprite Two-Pixel Group/Case Walkthrough (Korean)](reports/cuprite_two_pixel_group_case_walkthrough_ko.md)
- [Legacy Tetracorder Spec CSV](reports/specs/legacy_tetracorder_spec.csv)
- [py-tetracorder Spec CSV](reports/specs/py_tetracorder_spec.csv)
- [Legacy vs py Comparison CSV](reports/specs/legacy_vs_py_comparison.csv)
- [Legacy vs py Comparison Summary](reports/specs/legacy_vs_py_comparison.md)
- [Web app](#web-app)
- [Port note](#port-note)

## Current UI layout

The current UI is organized as a full analysis workspace rather than a single static map page.

- a top navigation bar for quick access to the live app and repository
- a left control rail for dataset selection, scene selection, easy/legacy filter mode, and processing filters
- a center analysis area for the classification map and scene products
- a right inspection rail for run metrics and pixel-level interpretation
- a top `Run Setup` panel in the left rail so dataset / scene / `Run analysis` are visible immediately
- a `Quicklook` panel promoted above the `Classification Map`, with the same pixel-click behavior as the map
- a fixed `Spectrum + Ratio` dock to the right of `Quicklook` so clicked-pixel interpretation stays visible while browsing the scene
- a large `Scene products` spotlight panel that makes `Confidence`, `Fit`, `Depth`, and `FD` readable without digging through small thumbnails
- a new `Red-edge Shift` product panel inspired by the Everest-style vegetation red-edge position display
- a `Compare mode` that shows `Fit`, `Depth`, and `FD` side by side with the same pixel marker

The goal of this layout is to let a user run analysis, inspect the scene, and interpret one pixel without constantly switching views.

Current legacy-source mirror status:

- `legacy_reference/spectroscopy-tetracorder/` now mirrors `4,354` text/command/header files from the sibling legacy repository
- mirror size is about `83 MB`
- the mirror intentionally excludes the heavy binary result rasters and other large non-source artifacts
- this makes the legacy `.r`/RATFOR logic, command files, Cuprite setup tree, and convolved-library setup files browseable directly from this repository

Recent UI simplifications:

- `Legacy default` is now the default analysis path
- `Modern evaluation` is now an opt-in button mode for labelled benchmark scoring
- `Simple` mode exposes 4 easy groups and 4 easy cases for fast browsing
- `Legacy` mode exposes the historical group/case catalog
- `Disable groups` and `Disable cases` each have their own show/hide toggle
- filter checkbox clicks can auto-apply without forcing the user to press `Run analysis` every time
- repeated runs are accelerated by RAM-cached dataset loads plus cached analysis-result reuse for identical request combinations
- after a run finishes, the backend also pre-warms the result arrays and parsed legacy external-library catalog so the first pixel click no longer pays the full parse/load penalty
- `Fit`, `Depth`, and `FD` now have a larger tabbed spotlight view with interpretation text so users can compare them directly
- clicked-pixel markers are now linked across Classification, GT Segmentation, Quicklook, Confidence, Fit, Depth, and FD
- users can shrink the main map and product panels with the `Panel size` control
- `Legacy external` now includes a workflow explainer and a `Force unlabeled legacy execution` option so users can run the closest current Python analogue of the old external-library-first path
- `Ctrl + Click` can now accumulate multiple pixels, color-code them, and compare their spectra and group/case breakdowns side by side
- `Shift + Click` can now build a second two-pixel ratio pair so geoscientists can compare two spectral ratios in the same `Spectrum` panel
- the `Spectrum` panel now includes a ratioed chart under the raw spectra, with `Pixel 2 / Pixel 1` plotted against wavelength
- the `Spectrum` and `Ratio` charts now keep wheel zoom inside the chart, clip lines to the chart canvas, and support left-drag panning plus double-click reset like a conventional spectral-analysis tool
- the `Classification Map` panel now includes a right-side `Color Guide` that lists the active reference-pixel colors and the categorical class / cluster colors used in the current map
- Mars source scenes now include a `Mars Scene Atlas` mini-map that shows where each CRISM scene lies on an approximate Mars globe
- Mars pixel inspection now also surfaces `MRO CRISM Type Spectra Library` follow-up references, including the idea that a ratioed spectrum uses a local bland denominator taken from the same observation and detector column
- the `Group / Case Breakdown` panel now exposes one best-ranked legacy external title per active group and case bucket instead of mixing those rows with internal scene classes
- score explanation toggles now show the actual heuristic formula used in the current legacy-external UI
- the top hero card now defaults to a `Tetracorder-style interpretation` view that surfaces fit/depth/fd first; the Python heuristic title-rank overlay appears only when the user explicitly opens it

Critical recent fixes:

- the public `25023` web service could return `502` after container recreation because nginx kept stale Docker IPs; this was fixed by changing proxy upstream resolution
- `Legacy external candidates` could look frozen when the clicked pixel changed; the ranking now uses both clicked-pixel feature cues and current top internal scene matches as hints
- legacy group/case rows were previously confusing because they sometimes showed internal benchmark classes; they now prefer historical external-library titles and explain empty buckets explicitly

## Additional Mars external-source scenes

The app now also exposes a Mars-focused dataset bundle named `Mars CRISM External Sources`.

It currently contains seven locally available unlabeled CRISM MTRDR sample scenes that are meant to exercise the legacy-style, external-library-first path:

| Scene name in UI | Source portal shown in UI | Product ID | Local folder | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `PDS \| HRS00002847 IF173J` | `PDS Geosciences` | `hrs00002847_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00002847_if173j_mtr3` | Direct CRISM MTRDR hyperspectral cube from the PDS Geosciences archive. |
| `PDS \| HRS00003B3C IF173J` | `PDS Geosciences` | `hrs00003b3c_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00003b3c_if173j_mtr3` | Additional PDS-mirrored CRISM scene to widen Mars coverage in the UI. |
| `ODE \| HRS00002F45 IF174J` | `Mars ODE` | `hrs00002f45_07_if174j_mtr3` | `data/mars_crism_sources/ode_hrs00002f45_if174j_mtr3` | Scene selected through the ODE catalog and mirrored locally from the linked public CRISM files. |
| `ODE \| HRS00003CBC IF173J` | `Mars ODE` | `hrs00003cbc_07_if173j_mtr3` | `data/mars_crism_sources/ode_hrs00003cbc_if173j_mtr3` | Additional ODE-group CRISM scene so users can compare a different Mars region. |
| `JHU \| HRS00002F4D IF174J` | `Johns Hopkins CRISM` | `hrs00002f4d_07_if174j_mtr3` | `data/mars_crism_sources/jhu_hrs00002f4d_if174j_mtr3` | JHU-referenced sample mirrored locally for the app. |
| `JHU \| HRS00003E82 IF177J` | `Johns Hopkins CRISM` | `hrs00003e82_07_if177j_mtr3` | `data/mars_crism_sources/jhu_hrs00003e82_if177j_mtr3` | Additional JHU-referenced CRISM scene for a broader Mars browse surface. |
| `PDS \| HRS00003E89 IF173J` | `PDS Geosciences` | `hrs00003e89_07_if173j_mtr3` | `data/mars_crism_sources/pds_hrs00003e89_if173j_mtr3` | Additional PDS targeted scene mirrored locally to broaden Mars coverage. |

Important detail:

- the user-supplied `HiRISE PDS` page is a broad archive portal and mostly exposes HiRISE image products such as JP2 RDRs
- `py-tetracorder` needs hyperspectral cubes to do meaningful spectral matching
- so the integrated `PDS` sample uses a CRISM MTRDR hyperspectral cube hosted in the PDS Geosciences archive rather than a 3-band HiRISE browse image

How these scenes behave in the UI:

- they are unlabeled by default, so the app automatically prefers `Legacy default`
- `Reference source` is forced to `Legacy external`
- `Force unlabeled legacy execution` is enabled
- the scene selector is now organized with visible source prefixes such as `PDS | ...`, `ODE | ...`, and `JHU | ...`
- the `Mars Scene Atlas` mini-map shows the approximate center of each locally available CRISM scene so users can see which region of Mars they are browsing
- scene dots and scene list rows in the atlas are clickable, so the Mars mini-map also behaves as a scene selector
- ENVI `data ignore value` pixels are masked before quicklook stretching, clustering, confidence rendering, and scene-product generation so the map does not collapse into a nearly black or binary-looking image
- `Real pixel label` will normally appear as `없음`
- the main outputs to inspect are the `Classification Map`, `Quicklook`, `Confidence`, `Fit`, `Depth`, `FD`, and the `Legacy-style predictions` cards
- when a Mars pixel is clicked, the UI can recommend `MRO CRISM Type Spectra Library` follow-up references for ratio-style interpretation; those recommendations are denominator-aware and explicitly tell the user that CRISM ratioing uses a spectrally bland local denominator within the same observation, not a universal fixed reference location

Practical expectation:

- these Mars scenes are useful for testing whether the Python port can load real public CRISM cubes, render quicklooks, build scene-local clusters, and attach legacy-style external-library titles to clicked pixels
- they should be treated as exploratory spectral-interpretation scenes, not as benchmark-accuracy scenes with GT-based scorecards
- all three entries are unlabeled public CRISM cubes, so they exercise the legacy external path rather than the labelled benchmark path

## What Fit / Depth / FD mean

- `Fit`
  Whole-spectrum agreement. It measures how well the entire pixel spectrum follows the winning prototype across all bands.
- `Depth`
  Diagnostic absorption agreement. It emphasizes whether the key continuum-style absorption features are expressed at the expected strength.
- `FD`
  Combined agreement. It multiplies fit and depth, so bright pixels are those that match both globally and in the strongest diagnostic features.

How to read them together:

- bright in `Fit` but weak in `Depth`: the overall curve shape is plausible, but the diagnostic absorptions are not strong enough
- bright in `Depth` but weak in `Fit`: some local absorptions look right, but the broader spectrum does not
- bright in `FD`: the pixel is strong in both senses and is usually the cleanest match

## What the Winning Prototype means

In `py-tetracorder`, the `winning prototype` is the single reference spectrum that scores highest for the clicked pixel after the current analysis run has built its internal prototype library.

For a much more detailed report with diagrams and graph-reading guidance, see:

- [Winning Prototype Deep Dive (English)](reports/winning_prototype_deep_dive.md)
- [Winning Prototype Deep Dive (Korean)](reports/winning_prototype_deep_dive_ko.md)
- [Unlabelled Scene and External Library Workflow (English)](reports/unlabelled_external_library_workflow.md)
- [Unlabelled Scene and External Library Workflow (Korean)](reports/unlabelled_external_library_workflow_ko.md)
- [Legacy Identifier Glossary (English)](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary (Korean)](reports/legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough (English)](reports/legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough (Korean)](reports/legacy_benchmark_58class_walkthrough_ko.md)

More specifically:

- the backend starts from labelled support pixels in the selected dataset
- for each class, it samples several real spectra from labelled pixels instead of collapsing the class into one single mean curve
- each sampled spectrum is stored as an independent reference entry
- those stored reference entries together form the internal prototype library used for fast full-scene matching
- every scene pixel is compared against that prototype library
- the prototype with the highest blended score for that pixel becomes the `winning prototype`

So the winning prototype is:

- not the clicked pixel itself
- not necessarily the class average
- not just a class name
- the actual best-scoring reference spectrum inside the current run's prototype set

Why this matters:

- the orange `Clicked pixel` curve shows what the scene really measured at that location
- the blue `Winning prototype` curve shows the internal reference spectrum that the model thinks best explains that measurement
- the gap between those two curves helps users judge whether the prediction is convincing, only roughly similar, or possibly mismatched

Why there can be more than one prototype for the same class:

- classes such as `Wheat`, `Soybean`, `Asphalt`, or `Trees` are not spectrally uniform
- illumination, mixture, local chemistry, moisture, and within-class variability can shift the spectrum
- keeping multiple stored real spectra makes the Python port less brittle than using one mean signature per class

This is also why the `Top library matches` list can contain repeated class names. Different stored reference spectra from the same class can all score highly, and the highest of those becomes the winning prototype for that pixel.

## How to read `Legacy-style predictions`

When the UI is in `Legacy external` mode, the top hero card shows a compact legacy-oriented summary for each clicked pixel. A typical card looks like this:

```text
Pixel 1 (91, 343) 5.000
Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=1

Real pixel label 없음 | Legacy cluster Legacy candidate cluster 1 | Internal winning cluster 1
```

That card mixes three different naming systems:

1. the historical external-library material title
2. the current Python run's scene-local internal cluster label
3. the benchmark dataset's real GT label, when it exists

### Field-by-field meaning

| UI field | Example | What it means |
| :--- | :--- | :--- |
| `Pixel 1 (91, 343)` | `Pixel 1 (91, 343)` | The first selected pixel in the current comparison set, at image coordinate `(x=91, y=343)`. With `Ctrl + Click`, more pixels are added and color-coded. |
| score | `5.000` | The top heuristic `legacy external` compatibility score for the displayed historical title. It is not a calibrated probability. It is produced by the current Python ranking formula described below. |
| legacy title | `Calcite+Dolomite.5 AMX8 s06av18a=b` | The best-ranked title from the parsed historical convolved external library for the nearest sensor family. This is the Python port's current best legacy-style material guess for that pixel. |
| `group=...` | `2 to 2.5-micron region narrow` | The legacy spectral group bucket assigned to that title. Groups are broad expert-system families such as vegetation, water/ice, or carbonate/clay style feature regions. |
| `case=...` | `ep-chlor-cal` | The legacy case bucket assigned to that title. Cases are narrower interpretation templates inside or across groups. |
| `cluster=1` | `cluster=1` | The current run's internal scene-local cluster ID for the pixel, produced by unsupervised clustering in `Legacy external + force unlabeled` mode. |
| `Real pixel label ...` | `Real pixel label Soybean-notill` or `없음` | The benchmark dataset's actual GT class name for that clicked pixel, if the dataset has GT and that pixel is labelled. Unlabelled scenes such as Cuprite show `없음`. |
| `Legacy cluster ...` | `Legacy candidate cluster 1` | The string name that the Python backend assigns to the internal unlabeled cluster. It is just the human-readable label for the numeric cluster ID. |
| `Internal winning cluster ...` | `Internal winning cluster 1` | The numeric ID of the best internal unsupervised cluster for that pixel in the current run. In the current implementation, this and `Legacy cluster` refer to the same cluster in two formats. |

### How clusters are created

In the `Legacy external` path, the backend can run without GT-derived prototypes. In that mode it builds a scene-local unsupervised reference set first, then uses legacy external titles only as interpretive labels on top of that scene structure.

The current implementation does this in [backend/app/engine.py](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/engine.py:78):

- flatten the image cube into a 2D matrix of `pixel x band`
- sample up to `8000` spectra from the scene
- run `MiniBatchKMeans`
- use `12` clusters by default
- store each cluster center as one internal prototype
- assign cluster IDs as `1, 2, ..., N`
- label them as `Legacy candidate cluster 1`, `Legacy candidate cluster 2`, and so on

Important consequences:

- `cluster` is scene-local, not a global geology or land-cover truth label
- the number of clusters is usually `12` in the current default run, but it can be lower if the scene has fewer valid spectra than the requested cluster count
- two different pixels can map to the same cluster even if their final legacy material titles differ slightly
- two pixels from different benchmark GT classes can still land in the same internal cluster if their spectra are similar enough at the clustering stage

So `cluster=4` does **not** mean "material class 4 in the legacy library". It means "the fourth unsupervised scene cluster used by the current Python run".

### Why `Real pixel label` and the legacy title can disagree

The benchmark GT ontology and the Tetracorder external-library ontology are different.

Examples:

- benchmark GT classes are often land-cover labels such as `Soybean-notill`, `Painted metal sheets`, or `Water`
- legacy Tetracorder library titles are often spectroscopy-oriented material names such as `Fir_Tree IH91-2`, `Calcite+Dolomite.5 AMX8`, or `Red_Coated_Algea_Water RCAW1`

That means:

- the GT label answers "what benchmark class is this pixel annotated as?"
- the legacy title answers "which historical library material title best matches the current heuristic legacy-external ranking?"

Those can align, partially align, or disagree.

### How the score is computed

The displayed score is generated in [backend/app/legacy_external.py](/data/khkim/1_users/2_shady/1_projects/3_indianpines_analysis/legacy_projects/py-tetracorder/backend/app/legacy_external.py:184) with:

```text
score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus
```

Where:

- `token_hits`
  counts how many diagnostic tokens inferred from the clicked pixel's strongest feature windows appear inside the historical title string
- `hint_hits`
  counts keyword overlap coming from the current internal scene-match hints
- `group_bonus`
  adds `2` when the candidate title belongs to the same inferred legacy group as the clicked pixel
- `case_bonus`
  adds `1` when the candidate title belongs to the same inferred legacy case as the clicked pixel

Interpretation:

- `0.000`
  means the title still ranked first inside that bucket, but there were no token hits, no hint hits, and no inferred group/case bonus
- `3.000`
  often means `group_bonus = 2` and `case_bonus = 1` even if the token overlaps are zero
- `5.000`, `5.500`, `6.000`
  usually mean the title received both structural group/case bonuses and at least some token or hint overlap

This is why the score should be read as a `legacy-style heuristic compatibility score`, not as a statistical probability.

### What `s06av18a`, `s06mm07c`, and the long title names mean

The long legacy titles are usually built from four layers:

1. a material or mixture name
2. a specimen or sample identifier
3. a sensor-family code for the convolved library
4. a historical suffix such as `=a` or `=b`

The table below decodes the exact examples that appeared in your clicked-pixel outputs.

| Full title token | Example | Meaning |
| :--- | :--- | :--- |
| material name | `Calcite+Dolomite.5` | A historical material label. Here it means a carbonate-style reference dominated by calcite and dolomite in the external library naming system. The `.5` is part of the stored legacy title, not a probability. |
| specimen tag | `AMX8` | A specimen or sample identifier attached to that reference spectrum. In the legacy library, codes like `AMX8`, `AMX26`, `IH91-2`, `RCAW1`, `GDS3`, and `GDS334` identify which physical sample or specimen record the spectrum came from. |
| material name | `Fir_Tree` | The sample is a fir-tree vegetation reference, so the title is vegetation-oriented rather than mineral-oriented. |
| specimen tag | `IH91-2` | The sample ID for that fir-tree reference. It is a specimen code, not a class probability, cluster, or benchmark label. |
| material name | `Antigorite+.2DryGrass` | A mixed or composite historical title. It suggests a spectrum stored as an antigorite-plus-dry-grass style reference entry in the external library naming system. |
| specimen tag | `AMX26` | The specimen ID for that stored mixed reference. |
| material name | `GalvanizedSheetMetal` | A man-made sheet-metal reference title. This is one reason it often looks semantically closer to `Painted metal sheets` than the vegetation or mineral titles do. |
| specimen tag | `GDS334` | A USGS-style specimen/sample code for that sheet-metal reference. |
| material name | `Red_Coated_Algea_Water` | A water-related historical title with a very specific specimen description. The wording is historical library nomenclature, not a modern benchmark class name. |
| specimen tag | `RCAW1` | The sample ID for that red-coated algae/water reference. |
| material name | `Heulandite` | A mineral reference title. Heulandite is a zeolite mineral name in the legacy library. |
| specimen tag | `GDS3` | The sample ID for that heulandite reference. |
| sensor-family code | `s06av18a` | The convolved-library code for one AVIRIS-family external library variant used by the legacy workflow. |
| sensor-family code | `s06mm07c` | Another convolved-library code, typically selected because its band-count family is nearer to the current scene than `s06av18a`. |
| suffix | `=a`, `=b` | Historical record variants or title suffixes used inside the convolved list files. These do not mean first choice vs second choice in the UI. They are part of the original library naming. |

The specific titles from your examples can be read like this:

| Full title | Practical interpretation |
| :--- | :--- |
| `Calcite+Dolomite.5 AMX8 s06av18a=b` | A carbonate-like external-library reference, sample `AMX8`, convolved to the `s06av18a` sensor family, variant `b`. |
| `Fir_Tree IH91-2 s06av18a=a` | A fir-tree vegetation reference, sample `IH91-2`, convolved to `s06av18a`, variant `a`. |
| `Antigorite+.2DryGrass AMX26 s06av18a=a` | A mixed mineral-plus-dry-grass style reference, sample `AMX26`, convolved to `s06av18a`, variant `a`. |
| `GalvanizedSheetMetal GDS334 s06mm07c=a` | A galvanized sheet-metal reference, sample `GDS334`, convolved to `s06mm07c`, variant `a`. |
| `Fir_Tree IH91-2 s06mm07c=a` | The same fir-tree sample as above, but convolved to a different sensor-family library. |
| `Red_Coated_Algea_Water RCAW1 s06av18a=a` | A water/algae-related reference, sample `RCAW1`, convolved to `s06av18a`, variant `a`. |
| `Heulandite GDS3 s06av18a=a` | A heulandite mineral reference, sample `GDS3`, convolved to `s06av18a`, variant `a`. |

For a full breakdown, see:

- [Legacy Identifier Glossary](reports/legacy_identifier_glossary.md)
- [Legacy Identifier Glossary Korean](reports/legacy_identifier_glossary_ko.md)

### Reading the user's example outputs

The table below explains the meaning of the eight example outputs you collected from the UI.

| No. | Dataset | Pixel | Shown prediction | What material family the UI is hinting at | Real GT | Why prediction and GT can differ |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `Cuprite 1995` | `(91, 343)` | `Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=1` | A carbonate-like mineral family. The top title suggests a calcite/dolomite style spectral explanation. | `없음` | Cuprite is being run as an unlabeled scene, so there is no benchmark GT to compare against. The output is purely a legacy-style external-library guess. |
| 2 | `Cuprite 1995` | `(381, 313)` | `Calcite+Dolomite.5 AMX8 s06av18a=b / group=2 to 2.5-micron region narrow / case=ep-chlor-cal / cluster=8` | Again a carbonate-like mineral family. The spectral neighborhood is different internally, but the external title still points to the same broad carbonate interpretation. | `없음` | Same reason as row 1. There is no GT. The difference between row 1 and row 2 is mainly the internal scene cluster, not the external title. |
| 3 | `Indian Pines` | `(32, 18)` | `Fir_Tree IH91-2 s06av18a=a / group=vegetation detection / case=veg red-edge / cluster=1` | Vegetation, especially a red-edge dominated plant-like spectrum. The `Fir_Tree` name should be read as a vegetation reference, not as literal fir-tree identity. | `Buildings-grass-trees-drives` | The GT is a land-cover class that mixes urban and vegetation context. The legacy library title is a narrower spectral vegetation clue. The ontologies are different: benchmark land-cover vs historical material/sample titles. |
| 4 | `Indian Pines` | `(85, 41)` | `Antigorite+.2DryGrass AMX26 s06av18a=a / group=vegetation detection / case=veg type / cluster=2` | A mixed mineral-plus-dry-grass style family. In practice this should be read as "vegetation-like or mixed dry surface spectral behavior", not literal antigorite confirmation. | `Soybean-notill` | The benchmark GT is a crop-management class. The legacy external path ignores GT and searches historical material titles, so it can land on an old mixed reference whose spectral shape is locally closer than a crop-name title would be. |
| 5 | `Pavia University` | `(296, 147)` | `GalvanizedSheetMetal GDS334 s06mm07c=a / group=broad absorptions in the 1.5-micron region / case=carbonate-2feat / cluster=6` | Man-made metallic sheet/surface family. This is one of the cleaner semantic matches among the examples. | `Painted metal sheets` | The GT and the legacy title are conceptually close. They still differ in wording because the GT is a dataset annotation label while the legacy title is a specific library sample name. |
| 6 | `Pavia University` | `(147, 415)` | `Fir_Tree IH91-2 s06mm07c=a / group=vegetation detection / case=veg red-edge / cluster=6` | Vegetation-like red-edge family. The title suggests the clicked spectrum looked more plant-like than mineral-like to the external ranking logic. | `없음` | This pixel has no GT label in the benchmark mask, so there is no real class to compare with. The output remains a valid GT-free spectral interpretation. |
| 7 | `HyRank Kirki` | `(1299, 93)` | `Red_Coated_Algea_Water RCAW1 s06av18a=a / group=1.9-2 micron water and ice / case=veg 1.4um bd / cluster=4` | Water-related family. The title suggests a water or water-coated biological spectral behavior. | `Water` | This is a relatively close match. The GT says `Water`, while the legacy title gives a more specific historical sample name inside the same broad water-related family. |
| 8 | `HyRank Kirki` | `(1212, 209)` | `Heulandite GDS3 s06av18a=a / group=broad absorptions in the 1.5-micron region / case=ep-chlor-cal / cluster=4` | Mineralogical family, especially a zeolite/mineral-style clue. | `Non-irrigated arable land` | The GT is land-use oriented, while the legacy title is mineral-oriented. This often happens when the benchmark class describes scene usage but the spectrum itself contains stronger mineral or dry-surface absorption evidence than vegetation evidence. |

The important distinction is:

- the `shown prediction` is a legacy-library interpretation of spectral shape
- the `Real GT` is a benchmark annotation label
- the `material family hint` is the human-friendly way to read the old library title without over-claiming exact identity

So if the UI says `Fir_Tree IH91-2`, the safest reading is usually not "this pixel is literally fir tree". The safer reading is "the spectral shape looked most similar to a vegetation reference entry whose historical sample name was Fir_Tree IH91-2".

### Practical reading rules

When you inspect one of these cards in the UI, the safest reading order is:

1. read `Real pixel label` first if you are on a labelled benchmark
2. read `legacy title + group + case` as the legacy external interpretation
3. read `cluster` as the internal scene-local spectral neighborhood ID
4. read the score as a ranking score, not a probability
5. compare the spectrum plot and the `Top library matches` list before treating the material title as definitive

That reading order avoids the most common misunderstanding: assuming that the historical external-library title is supposed to be identical to the benchmark GT class name.

## Cuprite 1995: legacy group/case workflow and outputs

Cuprite 1995 AVIRIS is the most useful conversion-validation example in this project because the legacy `spectroscopy-tetracorder` repository ships a real historical Tetracorder run for that scene.

The strongest legacy evidence is already present in the original repository:

- `spectroscopy-tetracorder/README.md` says `cuprite95` contains the results of a Tetracorder run on NASA AVIRIS Cuprite 1995 apparent-surface-reflectance data
- `spectroscopy-tetracorder/cuprite95/README-image-cube.txt` explains that the original image cube was too large to bundle and points users to the historical USGS distribution for `cuprite.95.cal.rtgc.intel.v` and `.hdr`
- `spectroscopy-tetracorder/cuprite95/test5.26e1/AAAAA.readme.txt` says that directory contains the Tetracorder expert system and support programs used for the run
- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a` is the top-level command file for the Cuprite run

### Why Cuprite 1995 is the best validation scene

Cuprite is not only a convenient mineral scene. In the legacy repository it is a worked example of how imaging-mode Tetracorder was actually operated:

1. prepare an AVIRIS-compatible convolved spectral library
2. point Tetracorder to the Cuprite image cube
3. run broad first-pass spectral groups across the scene
4. write `fit`, `depth`, and `fd` products for those searches
5. trigger follow-on `case` analyses where the group result indicates that a more specific check is needed
6. write a large tree of browse products, group results, case results, and combined result directories

That is why Cuprite is the cleanest scene for explaining what the legacy system really did and where the current Python port is still a simplification.

### What the historical Cuprite command file proves

The historical Cuprite command file is:

- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a`

That file explicitly defines both group directories and case directories.

Examples from the file:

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

So yes: `case` logic exists in the same legacy expert-system stack as `group` logic, but it is not the same role.

### What a Group means in the legacy Cuprite run

In the Cuprite run, a `group` is a broad first-pass spectral search family.

It answers a question like:

- should this pixel be searched in the `1 um electronic-absorption` family?
- does it show a `2 to 2.5 um narrow-feature` mineral signature?
- is it better handled by `vegetation detection` logic?
- does it belong in the `1.9 to 2.0 um water/ice` family?

That is why the command file comments define groups such as:

- `group 1`: electronic absorptions 1-micron region
- `group 2`: 2 to 2.5-micron region narrow
- `group 3`: vegetation detection
- `group 4`: broad absorptions in the 1.5-micron region
- `group 19`: 1.9-2 micron water and ice

The important point is that groups are spectral search lanes, not final material labels by themselves.

### What a Case means in the legacy Cuprite run

A `case` is a follow-on expert-system branch that runs after a group-level answer has indicated a more specific interpretation path.

Examples shipped with the Cuprite run:

- `case.red-edge`
- `case.veg.type`
- `case.ep-cal-chl`
- `case.carbonate-2feat`

These are not merely “more group numbers.” They are narrower conditional interpretation recipes.

Typical role of a case:

- refine a broad group hit into a more specific mineral or vegetation interpretation
- test whether multiple diagnostic features appear together in the way a family requires
- evaluate a specialized mixture or shape family after the first-pass group search has already restricted the candidate space

### Does Case have its own rulebook?

Yes, but not as a totally separate software system.

The legacy design keeps both `group` and `case` logic inside the same overall expert-system command/rule stack. The top-level Cuprite command file simply points different branches of that stack into `group.*` and `case.*` subdirectories.

So the most accurate statement is:

- `group` and `case` both belong to the Tetracorder rulebook
- `group` handles the broad first-pass spectral family search
- `case` handles the follow-on conditional interpretation path

### Does Case also use fit/depth/fd?

Yes.

This is directly visible in the shipped legacy Cuprite outputs.

Examples from `case.ep-cal-chl/`:

- `CEC-D.33Ep66Ca.fit.gz`
- `CEC-D.33Ep66Ca.depth.gz`
- `CEC-D.33Ep66Ca.fd.gz`

Examples from `case.carbonate-2feat/`:

- `carbonate_calcite.2.3+2.5um.fit.gz`
- `carbonate_calcite.2.3+2.5um.depth.gz`
- `carbonate_calcite.2.3+2.5um.fd.gz`
- `carbonate_dolomite.2.3+2.5um.fit.gz`
- `carbonate_dolomite.2.3+2.5um.depth.gz`
- `carbonate_dolomite.2.3+2.5um.fd.gz`

So the answer is not “groups use fit/depth/fd and cases do something completely different.” Cases also emit fit/depth/fd-style products.

### Then why did the legacy system keep Case separate from Group?

Because the old system was hierarchical, not flat.

If every specialized check were flattened into more and more first-pass groups, the expert system would lose an important idea:

- first determine which broad spectral family is plausible
- then run only the refinement logic that makes sense for that family

That separation matters because:

1. it keeps the first-pass search broad and interpretable
2. it allows later logic to depend on earlier spectral evidence
3. it avoids running every specialized analysis everywhere in parallel
4. it preserves explicit “if group hit survives, then run this case” semantics
5. it matches the historical output organization that Tetracorder users actually received

So `case` is not redundant bookkeeping. It is part of the expert-system control flow.

### What the legacy Cuprite run actually writes

The legacy Cuprite run under `spectroscopy-tetracorder/cuprite95/test5.26e1` is large and highly structured.

At the top level, it contains at least:

| Output family | Count seen in the shipped Cuprite run | Meaning |
| :--- | :---: | :--- |
| `group.*` directories | `15` | first-pass group-specific result trees |
| `case.*` directories | `4` | follow-on case-specific result trees |
| `results.group.*` directories | `15` | consolidated group result families |
| `results.case.*` directories | `4` | consolidated case result families |
| `results.dual.group.*` directories | `30` | dual / combined group result products |
| `results.dual.case.*` directories | `7` | dual / combined case result products |
| `color.results*` directories | multiple | browse-ready color products and labeled variants |
| `Band.images` | `1` | supporting browse or band-image products |

This is the historical pattern: one Cuprite run fans out into many result trees, not just one map per concept.

### What `py-tetracorder` writes for Cuprite today

A current Python Cuprite run is much flatter.

For example, a run directory such as `outputs/cuprite1995-cuprite 1995-d031a3aa/` contains:

- `quicklook.png`
- `gt_segmentation.png`
- `classification.png`
- `confidence.png`
- `fit.png`
- `depth.png`
- `fd.png`
- `analysis_arrays.npz`
- `metadata.json`

This immediately shows that the Python implementation consolidates many historical result families into a compact browser-oriented product set.

### Legacy Cuprite output vs current Python Cuprite output

| Item | Legacy Tetracorder Cuprite run | Current `py-tetracorder` Cuprite run |
| :--- | :--- | :--- |
| Input cube | AVIRIS Cuprite 1995 reflectance cube referenced from `README-image-cube.txt` | local ENVI cube `data/cuprite1995/cuprite.95.cal.rtgc.v` + `.hdr` |
| Top-level run control | `cmds.start.t5.26a` plus included expert-system command files | Python API call plus internal analysis configuration |
| Group execution | explicit historical `group.*` directories | not reproduced as separate on-disk group directories |
| Case execution | explicit historical `case.*` directories | not reproduced as separate on-disk case directories |
| Group outputs | many per-group products and result folders | surfaced mainly through consolidated maps and pixel-inspection text |
| Case outputs | many per-case products and result folders | surfaced mainly through inferred case labels in the UI |
| Fit/depth/fd products | per-group and per-case families, often many files each | one scene-wide `fit.png`, `depth.png`, `fd.png` plus pixel diagnostics |
| Browse products | `color.results`, `color.results+labels`, `Band.images`, and related support trees | `quicklook.png`, `classification.png`, `confidence.png` |
| File layout | large hierarchical expert-system output tree | compact browser-oriented result directory |
| Pixel interaction | offline products, scripts, and supporting viewers | direct browser click, spectrum chart, ratio chart, and per-pixel interpretation |

### What output should a user expect when Cuprite is the input?

For legacy Tetracorder, the expected answer is:

- a large hierarchy of group result trees
- a smaller but explicit hierarchy of case result trees
- fit/depth/fd families for both group- and case-oriented analyses
- browse products and colored result composites

For `py-tetracorder`, the expected answer is:

- one compact result folder per run
- scene-wide browse products
- scene-wide `fit`, `depth`, and `fd` maps
- interactive pixel-level `group`, `case`, `cluster`, `fit`, `depth`, and `fd` readouts in the UI

### Most important caveat

Current `py-tetracorder` does **not** yet replay the original Cuprite command stack in a byte-for-byte way.

What it does today for Cuprite is:

1. load the unlabeled Cuprite ENVI cube
2. run the current Python legacy-external path
3. build scene-wide maps such as `classification`, `confidence`, `fit`, `depth`, and `fd`
4. expose clicked-pixel legacy titles, inferred groups, inferred cases, and cluster assignments in the UI

That means:

- the Python port is already useful for interactive Cuprite inspection
- but it is still a condensed modern interpretation of the historical workflow
- it is not yet the same thing as reproducing every original `group.*`, `case.*`, `results.*`, and `color.results*` branch from the legacy Cuprite run

## Are the legacy rules written in R or exposed as an API?

No.

- the legacy `.r` files in `spectroscopy-tetracorder` are RATFOR-style source files, not the modern R language
- the historical system is primarily a compiled expert-system stack plus text command files such as `group.names.txt`, `cmds.start.t5.26a`, disable files, and library-record definitions
- the legacy stack is not fundamentally an HTTP API product

The current Python port is the API-driven layer:

- the browser talks to FastAPI endpoints such as `/api/analyze`, `/api/results/{run_id}`, `/api/results/{run_id}/pixel`, and `/api/legacy/catalog`
- the UI now also exposes a `Reference source` toggle so users can switch between the scene-local prototype path and the historical external-convolved-library interpretation path
- in `Legacy external`, users can additionally force unlabeled execution so the backend skips GT-derived prototype construction and uses unsupervised scene candidates plus parsed historical external-library entries

That toggle is meant to make the two workflows visible and understandable in one interface. It does not claim byte-for-byte legacy execution equivalence.

## UI screenshots

The `src/` folder contains captured UI screenshots that are meant to be read together with this README.

### `0001.png`

![UI screenshot 0001](src/0001.png)

This screenshot shows the main `Classification Map` workflow. The left sidebar contains run controls and capability cards, while the large center panel shows the scene-level result that users click to start pixel inspection.

### `0002.png`

![UI screenshot 0002](src/0002.png)

This screenshot focuses on the summary and scene-product cards: metrics on the left, then `GT Segmentation`, `Quicklook`, and `Confidence` on the right. It shows that the app provides more than a single predicted class map: it also exposes label coverage, quick visual context, and match-strength output.

### `0003.png`

![UI screenshot 0003](src/0003.png)

This screenshot highlights the `Spectrum` panel. The orange curve is the clicked pixel and the blue curve is the winning prototype, so users can visually judge whether the prediction is supported by the spectral shape across wavelength.

In the current UI revision, this spectrum panel is no longer placed below the map by default. It is docked into the hero area on the right so the user can keep the map and the spectrum in view together.

### `0004.png`

![UI screenshot 0004](src/0004.png)

This screenshot shows the expanded `Pixel Analysis` workflow. It includes GT vs prediction, confidence, top library matches, rule interpretation, the clicked pixel location on the map, and the spectrum comparison. In the latest UI revision, the spectrum is docked near the top workspace header instead of sitting below the classification map, which makes repeated click-and-compare work easier.

## Repositories and roles

There are two closely related codebases in this project context:

- `spectroscopy-tetracorder`
  The original legacy implementation. It contains the historical Tetracorder code, spectral libraries, support scripts, expert-system command sets, and example outputs.
- `py-tetracorder`
  The new Python implementation. It focuses on practical usability, web inspection, and a cleaner deployment and user workflow.

## What the legacy `spectroscopy-tetracorder` does

The legacy Tetracorder system is an expert-system-driven spectroscopy framework designed for both single-spectrum identification and imaging-spectrometer cube mapping.

From the legacy documentation, source layout, and shipped example outputs, the system supports the following major capability families.

### 1. Operating modes

Legacy Tetracorder explicitly supports two main operating modes:

1. `single spectrum mode`
   Identify materials or components in one spectrum.
2. `cube mapping mode`
   Identify and spatially map materials across an imaging spectrometer scene.

This dual mode is fundamental to the original design.

### 2. Material and class coverage

The legacy system is not limited to a small fixed class list.

It is designed to map and identify:

- minerals
- vegetation species and vegetation-related anomalies
- chemicals
- liquids
- solids
- ices and icy-surface compounds
- snow and snow-vegetation mixtures
- dust-related minerals
- rare earth element related targets in later expert-system updates
- sensor- and environment-specific material groups encoded in the expert system

Important detail:

- the legacy README states that Tetracorder produces maps of `hundreds of materials`
- the exact number is not a constant small class count like a typical ML benchmark dataset
- instead, the active searchable material space depends on:
  - the chosen expert-system version
  - the convolved spectral library for the instrument
  - enabled groups/cases
  - spectral range and resolution

So the original system is best understood as a `large expert-system material library`, not as a small closed classifier.

### 3. Spectral matching and identification workflow

The legacy workflow is expert-system and library driven.

At a high level it performs:

1. selection of a sensor-appropriate convolved spectral library
2. parsing of expert-system command files (`tetracorder.cmds`)
3. grouping of materials into spectral groups and cases
4. evaluation of diagnostic and non-diagnostic absorption features
5. feature enable/disable logic depending on spectral coverage and deleted channels
6. comparison of input spectra against reference features and library records
7. best-match selection inside groups/cases
8. output of material-specific results such as fit, depth, and `fd`

This is not just nearest-neighbor matching. The legacy implementation combines spectral features, expert rules, group logic, and multiple output products.

### 4. Continuum removal and absorption feature analysis

This is a core legacy capability.

The source and docs explicitly refer to:

- absorption and emission feature analysis
- continuum points
- diagnostic feature classes
- disabled feature handling when channels are deleted
- feature-depth products
- fit/depth/`fd` outputs
- feature-strength derivation

The later 5.27 series also introduced stronger logic around `Must Have Diagnostic` features (`class M`) to reduce false positives when key absorption regions are unavailable.

So continuum-style feature handling and absorption analysis are central, not optional.

### 5. Rule-based interpretation / expert-system logic

This is one of the defining characteristics of legacy Tetracorder.

The original system includes:

- groups
- cases
- per-feature enable/disable behavior
- diagnostic vs less-diagnostic feature logic
- group suppression / group disabling
- sensor/environment-dependent logic
- explicit expert-system command files matched to code versions

This means legacy Tetracorder is not only a spectral library matcher. It is a `rule-based interpretation engine` over spectral evidence.

### 6. Multi-class and multi-group processing

The legacy code is designed to process many groups and many candidate materials in one run.

Capabilities evident from the legacy docs and source structure include:

- multiple spectral groups
- group-level best answer selection
- case-level logic within groups
- optional group disabling to reduce runtime or avoid invalid wavelength regions
- per-material result output across a scene

This is one reason the output tree is large and why the system scales beyond a small academic benchmark label set.

### 7. Mineral and material classification

The legacy system performs material identification and mapping rather than only generic land-cover labeling.

Examples explicitly mentioned in the legacy docs include:

- azurite
- jarosite
- gypsum
- hematite
- goethite mixtures
- muscovite composition mapping
- carbonates
- weak carbonate signatures in 3 to 4 micron range
- rare earth element mapping improvements
- snow and snow+vegetation discrimination
- ecosystem and environmental response mapping

So classification in the legacy system is `spectroscopy-first material classification`, often more chemically specific than benchmark land-cover datasets.

### 8. Mixture analysis

The legacy system has meaningful mixture-related capability, but it should be described carefully.

Supported or evidenced in the legacy materials:

- mixture spectra can appear directly as reference spectra in the libraries
- false positives and mitigations are discussed in terms of material mixtures
- feature strengths are interpreted as relative abundance indicators
- feature strengths and grain sizes can feed radiative transfer models for abundance derivation
- later releases mention abundance models developed by the EMIT team

What this means:

- legacy Tetracorder is not just a hard single-label classifier
- it supports mixture-sensitive interpretation through reference spectra, feature strengths, and abundance-oriented downstream interpretation
- however, it should not be casually described as a generic modern linear unmixing package unless a specific unmixing algorithm path is identified

Most accurate summary:

- `mixture-aware identification`: supported
- `mixture interpretation through library references and feature strengths`: supported
- `general-purpose standalone spectral unmixing toolkit`: only partial / specialized rather than universal

### 9. Spectral unmixing and abundance-related capability

The legacy documentation gives strong evidence for abundance-related analysis:

- feature strengths are described as relative abundance measures
- grain size and feature strength can be fed into radiative transfer models
- later releases mention `4 abundance models` adopted by the EMIT team

So the legacy system supports:

- abundance-oriented interpretation
- model-based abundance workflows in the Tetracorder ecosystem

But to stay precise, the safest description is:

- `abundance modeling and abundance-related interpretation`: supported
- `fully general end-to-end spectral unmixing UI or standalone Pythonic unmixing workflow`: not what the legacy system was optimized around

### 10. Library matching and spectral search

Legacy Tetracorder depends on large spectral libraries and convolved instrument-specific derivatives.

Capabilities include:

- use of spectral libraries in `sl1`
- convolving libraries to the spectral range and resolution of a target instrument
- using pointer files so the system knows which library products to use
- adding new reference spectra over time without breaking backward compatibility
- instrument-specific restart/library setup

This is effectively an expert-guided library matching/search system over a large curated spectral knowledge base.

### 11. Sensor and instrument adaptation

A major strength of the legacy system is sensor adaptation.

The original implementation supports:

- convolving libraries for different sensors
- deleted-channel handling
- restart files per instrument
- group disabling for wavelength regions unusable under specific atmospheres or instruments
- extension to new sensors by adding dataset definitions and convolved libraries

The legacy docs explicitly mention AVIRIS, EMIT, and other instrument variants.

### 12. Single-spectrum interpretation outputs

Legacy documentation also notes improved `single-spectrum mode` outputs, including:

- more diagnostic printed output
- audio output support in single-spectrum mode
- waveform files for found materials

So the legacy tool has user-facing interpretation features beyond raw raster output.

### 13. Visualization and output products

The legacy example tree shows many output products.

Supported or evidenced outputs include:

- fit images
- depth images
- `fd` images
- grayscale and color-map support files
- custom small color result images
- color ramps and keys
- group/case output organization
- base images and band images
- mapping result directories per material or case

The legacy system is therefore both an analysis engine and a map-generation workflow.

### 14. Grain size and feature-strength interpretation

The legacy README explicitly says the system has demonstrated discrimination of grain sizes for some materials using absorption-feature shape.

This means the original system supports:

- grain-size-sensitive interpretation for some materials
- feature-strength extraction that can be used downstream

### 15. Environmental and planetary deployment scope

The legacy system has been used in:

- Earth mapping
- ecosystem analysis
- environmental disasters
- lunar water studies
- Mars mineral mapping
- icy satellites
- rover autonomy studies
- EMIT processing and reprocessing

This matters because the legacy system is not a narrow benchmark classifier. It was built for operational spectroscopy workflows across multiple domains.

## Capability matrix: legacy vs current `py-tetracorder`

The table below describes the current status in this Python project. Every row is now implemented in usable Python form and exposed either in the run controls, the scene products, or the clicked-pixel analysis workflow.

| No. | Capability | Legacy `spectroscopy-tetracorder` | `py-tetracorder` status | Description |
|---|---|---|---|---|
| 1 | Single-spectrum identification | Supported | Supported | Clicking any pixel now launches a practical single-spectrum workflow in the browser. The user sees the pixel spectrum, the winning prototype spectrum, GT vs prediction, ranked library matches, rule-filtered interpretation, mixture components, diagnostic feature windows, and optional spoken output. |
| 2 | Image cube mapping | Supported | Supported | Full hyperspectral cubes are processed pixel-by-pixel. The Python backend classifies the whole scene, stores the winning prototype index and confidence for every pixel, and writes reusable output artifacts for later inspection. |
| 3 | Extensible material / class library space | Supported | Supported | The legacy system worked with large convolved spectral libraries; the Python port builds a modular reference library from labelled exemplars in the active dataset. Multiple exemplars per class are stored and searched, so users are not limited to a single mean signature per class. |
| 4 | Mineral / material classification | Supported | Supported | The backend predicts a material/class label for every pixel and compares held-out labelled pixels against GT. In the UI, users can read the predicted class in the scene metrics, on the map, and in the clicked-pixel panel. |
| 5 | Mixture-aware interpretation | Supported | Supported | After a pixel is clicked, the system does not stop at the top class label. It also explains whether the spectrum is better understood as a mixture by showing the strongest contributing components from the active library and the residual error of that mixture model. |
| 6 | Spectral unmixing / abundance modeling | Partial to Supported in legacy ecosystem | Supported | `py-tetracorder` now performs non-negative least-squares unmixing for the clicked spectrum. The UI exposes the component list and abundance fractions directly, so users can evaluate sub-pixel mixture behavior rather than only a hard class assignment. |
| 7 | Rule-based expert-system interpretation | Supported | Supported | The Python stack now applies explicit group/case-aware rule filtering to the library-search results. Users can disable groups or cases before a run, then inspect which matches were accepted or rejected by the rule layer for the clicked pixel. |
| 8 | Continuum removal / absorption feature analysis | Supported | Supported | The backend computes continuum-style diagnostic windows and feature-depth similarity for both scene-wide products and clicked-pixel interpretation. These feature windows are surfaced numerically in the UI so users can see which absorption regions are driving the match. |
| 9 | Library matching / spectral search | Supported | Supported | Any clicked spectrum is searched against the generated reference library and the top-ranked candidates are returned with class name, group, case, and blended similarity score. This gives users a direct spectral-search workflow instead of only a single winning prediction. |
| 10 | Multi-group / multi-case processing | Supported | Supported | The sidebar now exposes the historical legacy catalog parsed from `group.names.txt` and `cmds.start.t5.26a`, which currently yields 23 groups and 7 cases. Library entries are mapped into those legacy families so users can run rule filtering and selective disabling against the real historical names instead of a four-bucket approximation. |
| 11 | Group / case disabling | Supported | Supported | Users can disable any supported group or case before running the analysis. The backend removes those categories from prototype selection and rule acceptance, which makes it possible to study how selective processing changes the scene outputs. |
| 12 | Fit / depth / `fd` products | Supported | Supported | In addition to classification and confidence, the backend now writes scene-wide fit, depth, and `fd` rasters. The UI exposes each map in its own panel so users can inspect global spectral-angle agreement, diagnostic absorption agreement, and their combined score. |
| 13 | Custom color-coded maps | Supported | Supported | The Python UI presents GT segmentation, quicklook RGB, classification overlay, confidence, fit, depth, and `fd` as separate visual products. These maps are designed for fast visual comparison and direct map-to-spectrum inspection by clicking. |
| 14 | Audio output for spectrum interpretation | Supported in legacy single-spectrum mode | Supported | The clicked-pixel panel now includes a browser speech-synthesis action. It reads the interpreted material, GT label, and confidence so users can hear the result while keeping their attention on the map or spectrum. |
| 15 | Grain-size / feature-strength interpretation | Supported for some materials | Supported | The Python implementation exposes the same practical observables a user needs for feature-strength-sensitive interpretation: diagnostic continuum windows, depth-like agreement, and `fd` products. While this is not a byte-for-byte port of every historical rule file, the workflow is executable and user-facing. |
| 16 | Relative abundance / feature-strength interpretation | Supported | Supported | Users can now interpret strength and composition together by combining the confidence map, fit/depth/`fd` products, per-pixel mixture abundances, and ranked library matches. This gives a practical analogue of legacy relative-abundance reasoning in the browser workflow. |

### Support status definitions

- `Supported`
  Implemented in a practically usable form in the current Python stack.
- `Partial`
  Present in a simplified, proxy, or limited form, but not equivalent to the legacy implementation.
- `Planned`
  Not currently implemented, but a reasonable target for future extension.

## What `py-tetracorder` does today

The current Python implementation is a practical, browser-accessible Python realization of the core legacy workflows. It is still modernized internally, but the user-facing functionality now spans scene mapping, spectral search, rule filtering, mixture interpretation, and multi-product visualization.

### Current backend capabilities

The backend currently supports:

- loading supported hyperspectral cubes from `.mat` and `.tif`
- loading wavelength vectors from dataset metadata
- caching datasets in RAM for faster repeated use
- building prototype libraries from labelled training pixels
- building multi-entry reference libraries for spectral search
- vectorized pixel-to-prototype spectral comparison
- continuum-style absorption feature scoring
- rule-based group/case filtering of spectral matches
- NNLS mixture analysis for clicked spectra
- per-pixel class prediction
- per-pixel confidence computation
- GT-aware evaluation with Accuracy, weighted F1, and macro F1
- artifact generation:
  - Quicklook
  - GT Segmentation
  - Classification map
  - Confidence map
  - Fit map
  - Depth map
  - FD map
- per-pixel inspection API:
  - x/y coordinate
  - GT class
  - predicted class
  - confidence
  - clicked pixel spectrum
  - winning prototype spectrum
  - ranked library matches
  - accepted/rejected rule interpretation
  - mixture abundances and residual
  - diagnostic feature windows
  - speech-ready text summary

### Current frontend capabilities

The UI currently supports:

- a sticky top navigation bar
- dataset and scene selection
- a run-status banner with loading and error states
- run execution from the browser
- dataset overview cards
- metrics display
- collapsible capability discovery panel
- collapsible metrics explanation panel
- collapsible pixel-analysis panel
- Classification Map inspection
- exact pixel marker overlay
- GT Segmentation panel
- Quicklook panel
- Confidence panel
- Fit / Depth / FD panels
- spectral chart with axes and tick labels
- GT vs Prediction readout for the clicked pixel
- group/case disable controls
- legacy group/case catalog panel parsed from the historical repository
- ranked library-match display
- rule-interpretation display
- mixture-component display
- browser speech output for clicked-pixel interpretation
- clearer timeout and request-error messaging

### Legacy groups and cases now exposed in the UI

The current Python UI no longer documents groups and cases as a four-bucket abstraction.

Instead, it now parses the legacy rule catalog directly from the historical Tetracorder repository:

- `spectroscopy-tetracorder/tetracorder5.27/group.names.txt`
- `spectroscopy-tetracorder/cuprite95/test5.26e1/cmds.start.t5.26a`

The browser exposes:

- the legacy group list
- the legacy case list
- the number of discovered instrument-library command files

In the current repository snapshot, that means the UI can show the historical catalog of:

- 23 groups
- 7 cases

This does **not** mean every dataset run uses all 23 groups and all 7 cases equally. The active reference library is still built from the labelled classes present in the selected dataset, so only the groups and cases assigned to those library entries can affect that run.

In practice:

- the `Disable groups` control suppresses rule-accepted matches that belong to the selected legacy material families
- the `Disable cases` control suppresses rule-accepted matches that belong to the selected legacy interpretation templates
- the `Legacy Catalog` panel documents the exact historical names, descriptions, and legacy directory tags that were parsed

This makes the UI far closer to the real Tetracorder structure and removes the misleading implication that the system itself only had four groups and four cases.

### Why `Top library matches` can show `Wheat` multiple times

In `0004.png`, the `Pixel Analysis` panel shows:

- `#1 Wheat 1.000`
- `#2 Wheat 0.981`
- `#3 Wheat 0.980`
- `#4 Wheat 0.963`

This is expected behavior.

The `Top library matches` section is ranked at the **library-entry level**, not at the **unique-class-name level**. The backend builds a reference library with multiple exemplar spectra for each class, and each exemplar is stored as an independent searchable entry. That means the search does not collapse all `Wheat` examples into one line before ranking.

So if several stored `Wheat` exemplars are all close to the clicked spectrum, the top of the list can contain multiple `Wheat` rows. They are not accidental duplicates of one identical record; they are different exemplar entries that happen to share the same class label.

The score beside each row is the current Python search engine's **blended similarity score** for that specific exemplar entry. In the current implementation, it combines:

- spectral-angle similarity over the full spectrum
- continuum-style absorption-feature similarity over diagnostic windows

Interpretation:

- `1.000` means the clicked spectrum is an extremely strong match to that stored `Wheat` exemplar
- `0.981`, `0.980`, and `0.963` mean those other `Wheat` exemplars are still strong matches, but slightly weaker than the top entry

So the repeated `Wheat` rows mean:

- the clicked pixel is similar to several different `Wheat` exemplars
- those exemplars are numerically close to each other
- the UI is intentionally showing exemplar-level ranking instead of hiding that detail

## How the current Python analysis works

The current `py-tetracorder` pipeline is not a generic deep model.

It works like this:

1. load a cube and GT labels
2. cache the dataset in memory for reuse
3. split labelled pixels into train/test subsets
4. build class prototypes from representative labelled spectra
5. compare every pixel to those prototypes using:
   - spectral-angle similarity
   - continuum-style absorption depth similarity
6. blend those scores into a final per-pixel confidence
7. select the best class per pixel
8. write visualization artifacts and metrics
9. serve results to the browser for pixel-level inspection

This is a practical and fast baseline that preserves some of the spectroscopy logic of the legacy system while remaining straightforward to deploy and debug.

## FAQ: Why does `py-tetracorder` show Train / Test?

This is one of the most important differences between the legacy Tetracorder workflow and the current Python implementation.

### Question

Why can the `Metrics` panel show values such as:

- `Train / Test = 44445 / 103707`
- `Train / Test = 6007 / 14017`

Wasn't legacy Tetracorder supposed to classify by spectral features and rules without any training step?

### Updated answer after the UI change

Yes. The original legacy `spectroscopy-tetracorder` is fundamentally a **library-driven, rule-driven spectroscopy system**, not a benchmark-style supervised train/test classifier.

That is exactly why the UI has now been changed so that:

- `Legacy default` is the default mode
- `Modern evaluation` is an optional button mode

`Train / Test` now appears only when the user explicitly switches into `Modern evaluation`.

So:

- default UI behavior now follows the legacy-style interpretation path more closely
- `Train / Test` belongs only to the optional modern evaluation workflow

### What the legacy Tetracorder did

The legacy system normally worked like this:

- prepare a convolved spectral library for the sensor
- define expert-system rules, groups, cases, and feature logic
- compare spectra against the library and rule system
- write material maps and related diagnostic products

In that workflow:

- there is usually no benchmark-style `train split`
- there is usually no benchmark-style `test split`
- there is usually no UI panel that says `Train / Test`
- the core logic is spectral library matching plus expert rules, not supervised model fitting in the modern ML sense

That is why your intuition is correct: the old system was not primarily doing "learn on train, report on test" in the way a typical hyperspectral benchmark classifier does.

### Why the optional modern mode has Train / Test

The current Python port was designed to be practical on datasets such as:

- Indian Pines
- Pavia University
- HyRank

These datasets already ship with labelled ground-truth pixels. In the current implementation, those labels are used in two ways:

1. `Prototype construction`
   A subset of labelled pixels is used to build the internal prototype library for each class.
2. `Held-out evaluation`
   The remaining labelled pixels are used to measure how well the current Python pipeline predicts unseen labelled pixels.

So when the user explicitly enables `Modern evaluation`, the `Train / Test` numbers in the UI mean:

- `Train`
  labelled pixels used to build the current run's internal prototype set
- `Test`
  labelled pixels held out from prototype construction and used only for evaluation

This is why the metric panel can report Accuracy and F1 in a way that benchmark users immediately understand.

### Is the default mode now closer to legacy Tetracorder?

Yes, in user-facing workflow terms it is closer now, because the default mode no longer foregrounds benchmark train/test reporting.

The current Python implementation still follows the **spirit** of several Tetracorder ideas:

- spectral matching
- diagnostic absorption-feature reasoning
- group/case rule filtering
- multiple material products such as confidence, fit, depth, and `fd`
- per-pixel interpretability

The optional `Modern evaluation` mode does **not** follow the exact historical execution model in this specific respect, because it adds a held-out benchmark split for academic-style scoring.

More precisely:

- legacy Tetracorder: external spectral libraries + expert-system command/rule structure
- current `py-tetracorder`: scene-local prototype library built from labelled pixels + evaluation split for benchmark reporting

So if the question is:

- "Did old Tetracorder itself require train/test splits?"
  No.
- "Does default `py-tetracorder` force train/test splits on the user?"
  No.
- "Can `py-tetracorder` still use train/test splits?"
  Yes, but only in the optional `Modern evaluation` mode.

### Why keep the optional modern evaluation mode at all?

Because the current project is trying to satisfy two different goals at once:

1. `Legacy-style interpretability`
   Users want spectrum comparison, feature logic, rule-like filtering, and map products.
2. `Modern benchmark evaluation`
   Users also want Accuracy, F1, Macro F1, and a reproducible quantitative score on labelled academic datasets.

The `Train / Test` split is what makes the second goal possible in a clean and understandable way, without forcing it on users who simply want the legacy-style interpretation flow.

### How to interpret the current metrics correctly

When you see:

- `Labelled pixels`
- `Train / Test`
- `Accuracy`
- `F1-Score`

you should read them as:

- metrics for the **optional Python benchmark pipeline**
- not as a claim that the original legacy Tetracorder itself used the same supervised split procedure

That is also why the README repeatedly describes the current results as:

- a practical Python baseline
- a modernized implementation
- not a byte-for-byte reproduction of the frozen historical stack

### Bottom line

The old legacy Tetracorder was primarily:

- spectral library driven
- expert-rule driven
- not a benchmark train/test classifier

The current `py-tetracorder` now defaults to:

- a legacy-style scene interpretation mode for the main UI workflow

It also offers:

- an optional modern evaluation path for users who want labelled benchmark scoring

Under the hood it is still:

- inspired by those legacy ideas
- implemented as a Python-native prototype-matching pipeline
- optionally augmented with train/test evaluation so users can measure performance on labelled benchmark datasets

So your question is valid, and the updated answer is: **the default UI path now behaves as the legacy-style interpretation path, while the train/test-based benchmark workflow exists only as an explicit opt-in mode.**

## Input and output difference: old vs new

This is the most important practical difference between `spectroscopy-tetracorder` and `py-tetracorder`.

### 1. What you must prepare as input

Old `spectroscopy-tetracorder` expects several different things to be prepared before a run:

- a hyperspectral cube in the exact file style expected by the old command scripts
- a matching instrument definition
- deleted-channel definitions
- restart files
- convolved spectral libraries
- expert-system command files
- environment setup for `specpr`, `davinci`, shell scripts, and old compiled binaries

Typical old workflow shape:

1. compile `specpr`
2. compile `tetracorder`
3. prepare convolved library files for the sensor
4. prepare dataset command files
5. run shell commands like `cmd-setup-tetrun`
6. inspect many generated output directories and sidecar files

New `py-tetracorder` expects much simpler input:

- put the scene data under `data/`
- choose dataset and scene in the browser, or pass them to the CLI/API
- click `Run analysis`

Typical new workflow shape:

1. place files under `data/indian_pines`, `data/hyrank`, or another supported dataset folder
2. start Docker or run the Python backend
3. open `http://gnew-office.tplinkdns.com:25023/`
4. choose dataset
5. run analysis
6. click pixels in the map

### 2. Concrete input file difference

Old `spectroscopy-tetracorder` input is command-driven and system-driven.
The user often has to reason about:

- cube path names
- library pointer files
- restart files such as `r1-*`
- deleted channel definitions
- group/case expert rules
- shell commands under `tetracorder.cmds`

New `py-tetracorder` input is data-driven.
The current implementation directly understands:

- `.mat` cubes such as Indian Pines and Pavia
- `.tif` cubes such as HyRank
- a YAML wavelength description file for HyRank
- optional ground-truth rasters already placed beside the data

Examples:

- old style input:
  `/t1/tetracorder.cmds/tetracorder5.26e.cmds/cmd-setup-tetrun arches-np aviris_1995 cube ../cube/cuprite.95.cal.rtgc.v ...`
- new style input:
  `PYTHONPATH=backend python3 -m app.cli --dataset indian_pines`

### 3. What the old system outputs

Old `spectroscopy-tetracorder` produces many low-level result artifacts, often split by case, group, and material:

- fit images
- depth images
- `fd` images
- grayscale and colormap support files
- many per-case directories
- history and spool files
- instrument-specific support outputs

Those outputs are powerful, but they are hard for a new user to understand because the meaning is spread across:

- filenames
- directory names
- expert-system groups
- old visualization scripts

### 4. What the new system outputs

New `py-tetracorder` produces a much smaller, easier-to-read result set for each run:

- `quicklook.png`
  RGB-style preview of the scene
- `gt_segmentation.png`
  GT label visualization for annotated regions
- `classification.png`
  predicted class map
- `confidence.png`
  confidence surface
- `metadata.json`
  scene shape, class names, metrics, runtime, wavelengths
- `analysis_arrays.npz`
  packed prediction arrays for the UI/API

These are stored under:

- `outputs/<run_id>/`

### 5. Output meaning difference

Old output answers questions like:

- which expert-system group matched?
- which case won?
- what were the fit/depth/fd products for this material?

New output answers questions like:

- what class did this pixel get?
- how confident is the prediction?
- what is the GT class at that pixel?
- what does the clicked pixel spectrum look like?
- how does that spectrum compare to the winning prototype?
- what is the overall accuracy and F1-score for the scene?

### Clicked pixel vs Winning prototype

In the spectrum panel, two curves are shown:

- `Clicked pixel`
  This is the actual spectral signature measured at the exact pixel you clicked.
- `Winning prototype`
  This is the reference spectrum from the internally built prototype library that scored best for that pixel.

This comparison helps the user answer two practical questions:

- does the clicked spectrum really resemble the reference shape that produced the prediction?
- is the prediction strong and physically plausible, or is it only a weak statistical match?

### 6. What a user sees in the UI now

After a run in `py-tetracorder`, the browser shows:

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
- exact selected pixel marker
- clicked pixel coordinates
- GT class
- predicted class
- confidence
- spectral curve for the clicked pixel
- prototype spectral curve for the winning class
- exact x,y coordinates in the spectrum panel header
- GT Segmentation panel
- Quicklook panel
- Confidence panel

### 7. What is easier in the new version

Compared with the old repository, the new Python version is easier for most users because:

- no manual compile step is required for the analysis workflow
- no old command grammar is required for a normal run
- no `specpr` or `davinci` knowledge is required to get a first result
- the map can be inspected directly in the browser
- the clicked pixel immediately shows GT, prediction, and spectrum
- deployment is a standard Docker Compose workflow

### 8. What is still different from the original legacy system

This Python project is a practical Python replacement, not a frozen one-to-one clone of all original expert-system behavior.

Specifically:

- it does not parse the original legacy command grammar byte-for-byte; instead it provides Python-native modular rules and controls
- it uses a modern vectorized prototype-matching and library-search engine instead of the historical compiled execution path
- its library space is generated from the active labelled dataset rather than shipping the entire historical external library universe
- it prioritizes direct browser analysis, explanation, and inspection over faithful reproduction of every historical file-level output format

## Meaning of the visualization panels

### Quicklook

`Quicklook` is a fast RGB-style preview generated from three spectral bands of the cube.

It is not the final classification output.
Its purpose is to help the user visually orient themselves in the scene:

- where bright and dark areas are
- where large structures, roads, fields, or water bodies are
- where the clicked pixel sits in the original image context

### GT Segmentation

`GT Segmentation` is the visualization of the available ground-truth annotation map.

It shows:

- which pixels are actually labelled
- how the labelled regions are distributed spatially
- how many classes and annotated pixels are present in the current scene

This panel is especially useful for benchmark datasets because it lets users compare:

- human or dataset-provided labels
- current Python predictions
- the raw scene appearance in Quicklook

### Classification Map

`Classification Map` is the current Python model's predicted class label per pixel.

This is the primary output map for the new implementation.

### Confidence

`Confidence` is the per-pixel strength of the winning match in the Python classifier.

In this implementation it reflects how strongly the clicked pixel agrees with the winning reference according to:

- spectral-angle similarity
- absorption feature depth similarity

Higher confidence means the current classifier found a clearer match.
Lower confidence means the prediction is less stable or less distinctive.

## UI capability mapping

The browser UI now reflects the capability matrix directly so users can discover what exists today.

Current UI surfaces capability status through:

- the collapsible feature-matrix panel
- the collapsible metrics/explanation panel
- the collapsible pixel-analysis panel
- the spectral comparison chart
- GT Segmentation / Quicklook / Confidence / Fit / Depth / FD panels
- the group/case run controls
- the speech action for clicked-pixel interpretation

This is intended to make it obvious which legacy concepts are now available directly in the browser and where each one lives in the interface.

## Supported datasets in the current Python implementation

Place datasets under `data/`.

Included dataset layouts expected by this project:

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

## Local CLI

Run from the repository root:

```bash
PYTHONPATH=backend python3 -m app.cli --dataset indian_pines --max-train-per-class 12
PYTHONPATH=backend python3 -m app.cli --dataset hyrank --scene Dioni --max-train-per-class 12
```

Results are written to `outputs/<run_id>/`.

## Web app

Start the full stack:

```bash
docker compose up --build
```

The Compose file mounts the sibling legacy repository read-only at `/legacy/spectroscopy-tetracorder` inside the backend container. That mount is what powers the live `Legacy Catalog` panel and the `/api/legacy/catalog` endpoint, so keep the repository layout as:

- `legacy_projects/py-tetracorder`
- `legacy_projects/spectroscopy-tetracorder`

Then open:

- `http://localhost:25023`
- `http://gnew-office.tplinkdns.com:25023/`

## Port note

This stack is intended to bind the external web port `25023`.

If `docker compose up` fails with a port-allocation error on `25023`, another container is already using that port. On the current host, the conflict came from an unrelated Postgres container named `hsi_web_postgres` that exposed `25023` even though it was not the web app. `py-tetracorder` must own `25023` for the public URL above to work.

## Pavia University straight-line artifact

Users may notice straight lines or sharp linear boundaries in Pavia University classification maps.

In the current Python implementation, the most likely reasons are:

- the scene contains long man-made edges and homogeneous strips
- classification is performed pixel-by-pixel without spatial smoothing
- prototype-based assignment can produce abrupt transitions along roofs, asphalt strips, roads, and acquisition boundaries

So the straight line is not usually a browser drawing bug. It is generally a classification boundary created by the current non-smoothed pixelwise algorithm and the structure of the scene.

## Verification summary

The current implementation has been checked on the requested sample scenes and through the running API/UI.

Representative recent verification numbers include:

- `Indian Pines`
  Accuracy around the mid-40% range depending on split and environment
- `HyRank / Dioni`
  Accuracy around the mid-to-high-50% range depending on split and environment
- `Pavia University`
  Accuracy about `77.39%`
  weighted F1 about `80.74%`
  macro F1 about `60.87%`

These numbers come from the current vectorized prototype-matching engine using labelled train/test splits. They should be treated as practical baseline results for the present Python implementation, not as a formal claim of equivalence with the original frozen expert-system stack.

## Development

Backend tests:

```bash
cd backend
pytest tests/test_pipeline.py -q
```

Frontend dev server:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 4173
```

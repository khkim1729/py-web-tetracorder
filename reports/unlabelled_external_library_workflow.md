# Unlabelled Scene and External Library Workflow

Navigation:

- [README.md](../README.md)
- [README_ko.md](../README_ko.md)
- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)
- [Winning Prototype 상세 해설](winning_prototype_deep_dive_ko.md)
- [Korean version of this note](unlabelled_external_library_workflow_ko.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

This report explains what happens when the input scene has no annotation, how the old legacy `spectroscopy-tetracorder` handled that situation, how the current Python port behaves today, what `external spectral library` and `sensor-convolved library` mean in the historical stack, and where the relevant code lives in both repositories.

## At a glance

![Unlabelled scene and external library workflow](assets/unlabelled_external_library_workflow.svg)

## 1. First answer: what are the legacy rules written in?

The short answer is:

- not the modern R language
- not a web API
- mostly RATFOR/Fortran/C plus text command files and specpr library assets

The `.r` files under `spectroscopy-tetracorder/tetracorder5.27/` are RATFOR-style source files. Examples:

- `getlibrecs.r`
- `getifeat.r`
- `getnotfeat.r`
- `readforcedisable.r`
- `wrtgcsetup.r`

The rule system is assembled from:

- compiled sources
- plain-text command files
- external spectral-library records
- convolved instrument-library records
- group and case catalogs
- diagnostic / must-have / not-feature declarations

It is not an HTTP API-driven stack. The Python port is the API-driven layer.

## 2. What happens if the input scene has no annotations?

### 2.1 In old legacy Tetracorder

The old system was designed for this case.

Its normal reasoning path was:

1. prepare an external reference spectral library
2. convolve that library to the sensor's bandpass and wavelength grid
3. load expert-system command files
4. define group/case logic and feature constraints
5. run spectral matching against the convolved library
6. apply diagnostic and must-have feature logic
7. write case/group/material outputs

That means the legacy system did **not** require scene GT labels in order to classify a new hyperspectral cube.

### 2.2 In the current `py-tetracorder`

There are now two materially different execution paths.

#### Path A. `Scene-local`

This is still the default Python classifier path. It requires labels because it constructs its working reference set from labelled scene pixels.

The guard is still in:

- [`backend/app/engine.py`](../backend/app/engine.py)

If `bundle.gt` is missing and `reference_source` is not `legacy_external_convolved`, the backend raises:

```text
This initial Python port requires ground truth for prototype construction.
```

So if a NASA EO-1 scene or a label-free Pavia-style cube is passed into `scene_local_prototype` mode:

- full-scene classification cannot complete
- because there is no labelled support set from which to construct the internal prototype library

#### Path B. `Legacy external` + `Force unlabeled legacy execution`

This is the new Python approximation of the old unlabeled external-library workflow.

The execution logic now does the following in:

- [`backend/app/engine.py`](../backend/app/engine.py)
- [`backend/app/legacy_external.py`](../backend/app/legacy_external.py)

Step by step:

1. mark the run as `unlabelled_execution`
2. skip labelled prototype construction
3. build a scene-wide unsupervised candidate library with `MiniBatchKMeans`
4. assign temporary candidate IDs such as `Legacy candidate cluster 1`
5. score the scene against those unsupervised candidates
6. when the user clicks a pixel, rank historical external-library entries from parsed convolved-library list files

That means the Python port can now execute a **forced unlabeled legacy-style run** even when GT is absent, as long as the user selects:

- `Reference source = Legacy external`
- `Force unlabeled legacy execution = On`

This is a real executable path, not just documentation text. However, it is still an approximation rather than a byte-for-byte clone of the compiled historical stack.

### 2.3 What the new UI `Reference source` toggle means for this case

The UI now exposes:

- `Scene-local`
- `Legacy external`

`Scene-local` means:

- the current executable engine path
- built from labelled support pixels

`Legacy external` means:

- the historical interpretation frame in which external spectral libraries and sensor-convolved libraries are the authoritative reference source
- the UI surfaces the parsed catalog and command inventory for that path

`Legacy external` now also unlocks a UI workflow card and a forced unlabeled execution option.

In practical terms:

- the sidebar explains the historical step order
- the run can ignore GT during reference construction
- the pixel analysis panel exposes `Legacy external candidates`
- those candidates are ranked from parsed `s06*.list`, `s06*.list.txt`, and `s06*.list.ref.txt` files in the historical repository

What is still different from old compiled Tetracorder is the innermost numeric engine:

- old Tetracorder matched directly against external convolved spectral records
- the current Python path first builds unsupervised scene candidates, then maps clicked pixels to ranked external catalog entries

So the current port is now **UI-aware, documentation-aware, and executable in a forced unlabeled legacy-style mode**, but it is still **not yet a direct specpr spectral-vector execution path** for arbitrary unlabeled cubes.

## 3. Examples of historical external spectral libraries

The legacy repository itself gives several strong clues.

The setup guide at:

- `spectroscopy-tetracorder/AAAA-README-spectroscopy-setup.txt`

references:

- `library06`
- `library06.conv`
- `rlib06`

The convolved-library directory:

- `spectroscopy-tetracorder/sl1/usgs/library06.conv/`

contains documentation and restart files around the USGS spectral library family. Representative items include:

| Type | Example path | Meaning |
| --- | --- | --- |
| Main library family | `sl1/usgs/library06.conv/` | USGS spectral library convolved products and helper files |
| Base spectral library reference | `AAAA-README-spectroscopy-setup.txt` mentions `library06` and `rlib06` | Legacy setup expects an external spectral library source before convolution |
| Specpr support files | `r1`, `r1.main`, `r1.splib06b` | Legacy specpr-managed record files used in library workflows |
| Metadata / manual | `AAA.README.splib06b.txt`, `AAA.README.the.manual.specpr.way.txt` | Explain how the base library and manual specpr operations work |

The practical takeaway is:

- the old system depended on a pre-existing material library universe maintained outside the scene itself
- that external library was then convolved into sensor-specific forms

## 4. Examples of sensor-specific convolved libraries

The file:

- `spectroscopy-tetracorder/sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt`

explicitly documents how a new convolved instrument library is prepared. It names many sensor/library codes.

Representative examples from that document and directory include:

| Code | Example file | Sensor / meaning |
| --- | --- | --- |
| `s06av95a` | `conv.s06av95a.cmds` | AVIRIS 1995-style convolved library |
| `s06a525a` | `conv.s06a525a.cmds` | AVIRIS 5 2025-style convolved library |
| `s06pr01a` | `conv.s06pr01a.cmds` | PRISMA-style convolved library |
| `s06crj3a` | `conv.s06crj3a.cmds` | CRISM merged V+IR-style convolved library |
| `s06mm09c` | `conv.s06mm09c.cmds` | Moon Mineralogy Mapper global wavelengths |
| `s06vm07a` | `conv.s06vm07a.cmds` | Cassini VIMS wavelengths |
| `s06emita` / `s06emitc` | `conv.s06emita.cmds`, `conv.s06emitc.cmds` | EMIT-style convolved libraries |
| `s06an14a` / `s06an15a` | `conv.s06an14a.cmds`, `conv.s06an15a.cmds` | AVIRIS-NG variants |
| `s06hy07a` | `conv.s06hy07a.cmds` | HyMap-style convolved library |
| `s06gn20a` / `s06gn30a` | `conv.s06gn20a.cmds`, `conv.s06gn30a.cmds` | Generic bandpass libraries |

This is the key legacy idea:

- the external library is not used raw
- it is transformed into a library whose wavelengths and bandpass correspond to the sensor

## 5. How the old legacy stack processes an unlabeled cube

The following is a practical reconstruction from the legacy file layout and code comments.

### 5.1 Catalog and command entry points

Important legacy files:

- `tetracorder5.27/group.names.txt`
- `tetracorder5.27/readforcedisable.r`
- `tetracorder5.27/getlibrecs.r`
- `tetracorder5.27/getifeat.r`
- `tetracorder5.27/getnotfeat.r`
- `tetracorder5.27/wrtgcsetup.r`
- `tetracorder5.27/wrtspcrdrout.r`
- `tetracorder5.27/wrtcrdrout.r`

What they do at a high level:

| File | Role |
| --- | --- |
| `group.names.txt` | declares legacy group names and case names |
| `readforcedisable.r` | reads forced group/case disables |
| `getlibrecs.r` | reads library-record definitions from command workflow |
| `getifeat.r` | parses normal diagnostic feature definitions |
| `getnotfeat.r` | parses `NOT` features and constraints |
| `wrtgcsetup.r` | writes group/case setup summaries |
| `wrtspcrdrout.r` / `wrtcrdrout.r` | write diagnostic outputs for spectrum/cube workflows |

### 5.2 Group and case handling

Legacy group and case names are declared in:

- [`spectroscopy-tetracorder/tetracorder5.27/group.names.txt`](../../spectroscopy-tetracorder/tetracorder5.27/group.names.txt)

The current Python parser for those names lives in:

- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) lines 34-47
- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) lines 52-84 for groups
- [`backend/app/legacy_catalog.py`](../backend/app/legacy_catalog.py) lines 88-130 for cases

The old compiled workflow additionally reads forced disable logic from:

- [`spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r`](../../spectroscopy-tetracorder/tetracorder5.27/readforcedisable.r)

That file shows:

- group and case enable/disable arrays
- parsing of disable directives
- final enable masks that gate interpretation

### 5.3 Library record definitions

Legacy library record setup is handled in:

- [`spectroscopy-tetracorder/tetracorder5.27/getlibrecs.r`](../../spectroscopy-tetracorder/tetracorder5.27/getlibrecs.r)

This is where the expert-system workflow defines which library data file is being used and how alternate library entries are treated.

### 5.4 Diagnostic / must-have / optional / weak features

The strongest direct evidence is in:

- [`spectroscopy-tetracorder/tetracorder5.27/getifeat.r`](../../spectroscopy-tetracorder/tetracorder5.27/getifeat.r)

That file contains explicit handling for:

- diagnostic features
- must-be-present diagnostic features
- optional features
- weak features

and later enable/disable logic for individual features.

`NOT` feature logic is separated into:

- [`spectroscopy-tetracorder/tetracorder5.27/getnotfeat.r`](../../spectroscopy-tetracorder/tetracorder5.27/getnotfeat.r)

That is important because it means the legacy stack was not just asking:

- does the target feature exist?

It was also asking:

- is a contradictory feature present?
- is a must-have feature absent?
- should the candidate be suppressed because the wrong auxiliary feature appeared?

## 6. How the current Python stack processes the same ideas

### 6.1 Scene-wide scene-local prototype path

Current main scene pipeline:

- [`backend/app/engine.py`](../backend/app/engine.py) lines 146-282

Important stages:

| File / lines | What happens |
| --- | --- |
| `engine.py` 155-166 | load cube, flatten scene, read GT, derive labelled set |
| `engine.py` 167-180 | choose `legacy` vs `modern_eval` split behavior |
| `engine.py` 182-188 | build prototype library from labelled pixels |
| `engine.py` 191-199 | apply disabled group/case filtering to the prototype set |
| `engine.py` 200-203 | score every pixel and pick winning prototype |
| `engine.py` 248-253 | write confidence and fit/depth/fd products |
| `engine.py` 264-279 | write metadata and run manifest |

The core numeric classifier is:

- `_prototype_library()` in `engine.py` lines 57-78
- `_score_pixels()` in `engine.py` lines 81-101

Algorithmically, it does:

1. sample stored reference spectra from labelled pixels
2. compare every pixel to every stored reference spectrum
3. compute whole-spectrum shape agreement
4. compute diagnostic feature-depth agreement
5. blend them
6. choose the top score

### 6.2 Pixel-level library search path

Pixel-level interpretation expands the story:

- [`backend/app/advanced.py`](../backend/app/advanced.py) lines 99-140
- [`backend/app/library.py`](../backend/app/library.py) lines 52-79
- [`backend/app/library.py`](../backend/app/library.py) lines 86-110
- [`backend/app/rules.py`](../backend/app/rules.py) lines 21-56
- [`backend/app/unmixing.py`](../backend/app/unmixing.py)

The sequence is:

1. `advanced_pixel_analysis()` builds a searchable reference library
2. `search_library()` ranks top matches using blended similarity
3. `evaluate_rules()` rejects matches whose group/case are disabled and reports diagnostic windows
4. `unmix_spectrum()` performs NNLS mixture analysis

### 6.3 How `Fit`, `Depth`, `FD`, and `Confidence` are computed

The Python implementation uses:

- [`backend/app/spectral.py`](../backend/app/spectral.py) lines 16-71
- [`backend/app/advanced.py`](../backend/app/advanced.py) lines 71-96

Interpretation:

| Product | Current Python meaning |
| --- | --- |
| `Fit` | spectral-angle similarity to the winning prototype |
| `Depth` | continuum-style feature-depth similarity to the winning prototype |
| `FD` | `Fit * Depth` |
| `Confidence` | winning blended score, currently `0.6 * fit + 0.4 * feature_similarity` |

The legacy system used richer compiled feature logic and external convolved records, but conceptually these four outputs are the Python browser-facing analogues of:

- global agreement
- diagnostic feature agreement
- joint confidence
- scene-wide match quality

## 7. What does `legacy_external_convolved` mean in the current UI?

It means the user is asking to interpret the run through the historical external-library lens.

Today that affects:

- UI wording
- run metadata
- the prominence of the parsed legacy catalog
- documentation pathways and user guidance

Today it does **not yet** mean:

- that the backend reads binary `specpr` convolved spectral vectors directly and swaps them into the main scene classifier

That is the missing technical bridge for fully unlabeled scene execution in the historical sense.

## 8. Why unlabeled EO-1 or unlabeled Pavia is the hard case

Because the current default classifier assumes:

- labelled support pixels exist
- those labels are enough to construct the active reference library

Without labels:

- there is no scene-local prototype construction source
- there is no train/test split source in `modern_eval`
- the current backend cannot derive class names from the scene alone

That is exactly why the historical external convolved-library workflow matters so much: it was built for this problem.

## 9. Practical user guidance today

If you are working with an unlabeled cube today:

1. switch the UI mentally to `Legacy external`
2. inspect the `Legacy Catalog` panel
3. use this report and the winning-prototype report to understand the intended historical path
4. treat the current Python scene-wide run as a labelled-scene workflow unless the backend has been extended to ingest external convolved vectors directly

## 10. What would need to be implemented next for full legacy-style unlabeled support

The next concrete engineering steps are:

1. import or parse legacy external convolved spectra into Python arrays
2. associate those spectra with material ids, groups, cases, and feature definitions
3. map sensor wavelengths for a user-uploaded cube to the chosen convolved library
4. port more of the diagnostic / must-have / not-feature execution semantics from the legacy command system
5. allow scene-wide matching to run with no scene labels at all

## 11. Bottom line

Old legacy Tetracorder could operate on unlabeled scenes because its primary reference source was an external, sensor-convolved spectral library plus expert-system rules.

Current `py-tetracorder` still defaults to a labelled-scene prototype workflow for full-scene execution.

The new UI and docs now make that distinction explicit:

- `Scene-local` = current executable labelled-scene path
- `Legacy external` = historical external-library interpretation path, catalog surfaced in UI, full direct numeric scene execution still to be completed

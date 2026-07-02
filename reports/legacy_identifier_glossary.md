# Legacy Identifier Glossary

Navigation:

- [README.md](../README.md)
- [README_ko.md](../README_ko.md)
- [Korean version](legacy_identifier_glossary_ko.md)
- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)
- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

This document expands the short legacy identifiers shown in the UI and maps them back to the actual files in the historical repository.

## Why this glossary exists

The old Tetracorder ecosystem was built around RATFOR, specpr, command files, restart files, and convolved-library lists. As a result, the browser UI can surface compact strings that are technically accurate but hard to read.

Examples:

- `GDS33`
- `s06av18a`
- `Legacy candidate cluster 2`
- `cmds.start.t5.26a`
- `getifeat.r`
- `Alunite AL706 Na__ s06av18a=b`
- `Kerogen BK-Cornell s06av18a=a`

The goal here is to translate those strings into plain language and to show which legacy files actually define or carry them.

## Quick glossary

| Identifier | Where you see it | Meaning | How to read it |
| --- | --- | --- | --- |
| `GDS33` | legacy material titles | USGS / sample identifier | Treat it as a specimen code, not a class probability |
| `AL706` | legacy material titles | Alunite sample code | A sample ID under the material name `Alunite` |
| `BK-Cornell` | legacy material titles | Kerogen sample/source tag | Not a benchmark class label |
| `IH91-2` | legacy material titles | Fir_Tree sample ID | A specimen tag, not a probability |
| `s06av18a` | convolved titles and list files | sensor-specific convolved library family code | “AVIRIS 2018 convolved library family” |
| `=a`, `=b`, `=bbb` | convolved title suffixes | sub-entry / variant suffixes | Variants within one title family |
| `Legacy candidate cluster 2` | unlabeled legacy-external output | Python-side temporary unsupervised cluster label | A temporary scene bucket, not a historical material name |
| `groupname`, `casename` | `group.names.txt` | legacy group / case catalog declarations | Expert-system buckets |
| `getifeat.r` | source-file inspector | RATFOR parser for ordinary features | Reads diagnostic / must-have feature declarations |
| `getnotfeat.r` | source-file inspector | RATFOR parser for NOT features | Reads exclusionary logic |
| `readforcedisable.r` | source-file inspector | disable-mask reader | Reads group/case disable masks |
| `cmds.start.t5.26a` | source-file inspector | startup command file | Runtime bootstrap entry point |

## Local legacy-source mirror for quick GitHub navigation

The following files are now copied into this repository so a reader can jump straight to the historical source from GitHub.

| Purpose | Copied file |
| --- | --- |
| naming / convolved-library rules | [AAAA.README-add-new-instrument-library.txt](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt) |
| AVIRIS 2018 convolved title list | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) |
| AVIRIS 2018 convolution command file | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) |
| runtime restart binding | [r1-av18a](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/restart_files/r1-av18a) |
| base library list | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) |
| base library reference list | [splib06a.list.ref.txt](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list.ref.txt) |
| major rule-block file | [cmd.lib.setup.t5.2e1](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.lib.setup.t5.2e1) |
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

## First clarification: `s06av18a` is not primarily defined in an `.r` file

From a user point of view it is natural to expect everything to live in `.r` files, but `s06av18a` is actually managed in a different layer of the repository.

| File layer | Example file | Role |
| --- | --- | --- |
| naming / workflow notes | `sl1/usgs/library06.conv/AAAA.README-add-new-instrument-library.txt` | explains how names like `s06av18a` are formed |
| restart file | `tetracorder.cmds/tetracorder5.27g.cmds/restart_files/r1-av18a` | binds a specpr device to the convolved library |
| convolved list file | `sl1/usgs/library06.conv/s06av18a.list` | lists the actual records inside the `s06av18a` family |
| convolve command file | `sl1/usgs/library06.conv/conv.s06av18a.cmds` | shows how base records are converted into `s06av18a` records |
| base reference library | `tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list` | original library entries and their `AREF`, `DESCRIPT`, `FEATANL` records |
| feature / rule parser | `getifeat.r`, `getnotfeat.r`, `reflsetup.r` | reads and applies diagnostic and exclusionary rules |

So:

- `s06av18a` is not best thought of as a RATFOR variable
- it is best thought of as a historical convolved-library family name

The `.r` files then interpret features and rules on top of these prepared entries.

## How to read `s06av18a` correctly

The legacy README states that convolved library names must fit within 8 characters and follow the pattern `annccyyd`.

Using `AAAA.README-add-new-instrument-library.txt`:

| Segment | Meaning | Value in `s06av18a` |
| --- | --- | --- |
| `a` | spectral-library prefix | `s` |
| `nn` | library version number | `06` |
| `cc` | convolved spectrometer model/type | `av` = AVIRIS |
| `yy` | year or code | `18` |
| `d` | variant inside that year/code | `a` |

Operationally, `s06av18a` means:

- a USGS library06-derived family
- convolved to the AVIRIS 2018 224-channel wavelength grid
- stored as one specific variant

## File 1. `AAAA.README-add-new-instrument-library.txt`

This is the most human-readable upstream explanation of `s06av18a`.

### Key items

| Item | Content | User takeaway |
| --- | --- | --- |
| naming rule | `annccyyd` | `s06av18a` is a structured code, not a random string |
| code legend | `av = aviris` | `av` is the AVIRIS family marker |
| example | `s06av18a` | the exact UI sensor code is listed as a valid legacy example |
| command example | `./make.new.convol.library.start.file s06av18a 224 ...` | confirms that this family is a 224-channel AVIRIS 2018 library |

## File 2. `restart_files/r1-av18a`

This file shows how specpr runtime binds device names to actual files.

### Key fields

| Field | Value | Meaning |
| --- | --- | --- |
| `iwfl` | `/sl1/usgs/rlib06/r06av18a` | wavelength/resolution-side file binding |
| `iyfl` | `/sl1/usgs/library06.conv/s06av18a` | the `y` device opens the convolved library itself |
| `iwdgt` | `r06av18a` | short name for device `w` |
| `inmy` | `s06av18a` | short name for device `y` |
| `nchans` | `224` | confirms the 224-channel grid |
| `itrol(1)` | `Y` | active wavelength file ID |
| `itrol(2)` | `6` | active wavelength record |

This matters because the UI string `s06av18a` is not just a label. In the historical runtime it is the short name of the convolved library bound to a real specpr device.

## File 3. `s06av18a.list`

This file lists the actual convolved records stored in the `s06av18a` family.

### Header records

| Record | Title | Meaning |
| --- | --- | --- |
| 1 | `USGS Digital Spectral Library: s06av18a` | family name |
| 2 | `Convolved AVIRIS 2018 224 ch library` | sensor and channel count |
| 6 | `Wavelengths in microns 224 ch AVIRIS18a` | wavelength-axis record |
| 12 | `Resolution in microns 224 ch AVIRIS18a` | spectral resolution record |
| 18 | `Data value = channel number (224 ch)` | channel-index helper record |

From this header alone, a user can infer that all titles in this file are compared on the same 224-channel AVIRIS 2018 grid.

## File 4. `conv.s06av18a.cmds`

This file shows how the convolved titles are produced.

### Common command fields

| Field | Example | Meaning |
| --- | --- | --- |
| `==[FILEID]y` | `y` | identifies the working/output device family |
| `==[Fout]v` | `v` | output destination device |
| `==[outwave]V6` | `V6` | output wavelength record |
| `==[outres]v12 s` | `v12` | output resolution record |
| `==[inwave]Y6` or `Y60` | `Y6` | input wavelength record |
| `==[inres]y17` or `y72` | `y17` | input resolution record |
| `==[Recnum]` | `98`, `109`, ... | base library record number |
| `==[Title]...` | `Alunite AL706 Na__ s06av18a=b` | title assigned to the convolved output |
| `<work/convolve.cmds.work` | include file | invokes the actual convolution work block |

This file is the practical proof that legacy Tetracorder:

1. starts from a base spectral-library record
2. selects input wavelength/resolution metadata
3. converts to a target sensor grid
4. stores the result as a new title such as `... s06av18a=...`

## File 5. `splib06a.list` and `splib06a.list.ref.txt`

These files expose the original base reference identity behind the convolved title.

### Base reference records

| Material title | `splib06a.list.ref.txt` record | `splib06a.list` companion records | Meaning |
| --- | --- | --- | --- |
| `Alunite AL706 Na__ W1R1Bb AREF` | `966` | `962 DESCRIPT`, `970 FEATANL` | base reference entry for sample `AL706` |
| `Europium_Oxide GDS33 W1R1Ba AREF` | `7755` | `7750 DESCRIPT`, `7759 FEATANL` | base reference entry for sample `GDS33` |
| `Kerogen BK-Cornell W1R1Ba AREF` | `28209` | `28205 DESCRIPT`, `28213 FEATANL` | base reference entry for `BK-Cornell` |
| `Fir_Tree IH91-2 W1R1Ba AREF` | `29889` | `29885 DESCRIPT`, `29893 FEATANL` | base reference entry for sample `IH91-2` |

### Meaning of `DESCRIPT`, `AREF`, `FEATANL`

| Tag | Meaning | User-facing interpretation |
| --- | --- | --- |
| `DESCRIPT` | text description record | prose description of the sample |
| `AREF` | spectral reflectance reference | the actual reference spectrum |
| `FEATANL` | feature-analysis record | derived absorption-feature information |

So a single legacy material entry is really a small family of linked records.

## File 6. `DESCRIPT/*.html`

These HTML files confirm that the short tokens are sample IDs, not probabilities.

### Sample-ID table

| File | Title | Sample ID |
| --- | --- | --- |
| `DESCRIPT/M/alunite_al706.html` | `Alunite AL706 DESCRIPT` | `AL706` |
| `DESCRIPT/M/euoxide_gds33.html` | `Europium_Oxide GDS33 DESCRIPT` | `GDS33` |
| `DESCRIPT/A/kerogen_bk-cornell.html` | `Kerogen BK-Cornell DESCRIPT` | `BK-...` |
| `DESCRIPT/V/firtree_ih91-2.html` | `Fir_Tree IH91-2 DESCRIPT` | `IH91-2` |

These records make it clear that:

- `AL706`, `GDS33`, `BK-Cornell`, and `IH91-2` are specimen identifiers
- they are not class IDs or probabilities

## Representative titles and their actual legacy group/case rule blocks

This section answers the harder question: once a title appears in the UI, where does it connect into old legacy Tetracorder rule logic?

### Summary table

| Title | Base ref record | Convolved `s06av18a` record | Old legacy group block | Old legacy case block | Notes |
| --- | --- | --- | --- | --- | --- |
| `Alunite AL706 Na__ s06av18a=b` | `966` | `228` | `group 14` (`1.4-1.5 nrw`) | no direct case hit confirmed in the copied excerpts | sulfate / alunite narrow OH doublet logic |
| `Europium_Oxide GDS33 s06av18a=a` | `7755` | `1722` | no dedicated direct hit confirmed in the copied rule excerpts | none | library / convolved / record-database evidence is strong, but the exact rule block still needs separate tracing |
| `Kerogen BK-Cornell s06av18a=a` | `28209` | `6600` | no direct hit confirmed in the copied rule excerpts | none | library / convolved / record-database evidence is strong, but the exact rule block still needs separate tracing |
| `Fir_Tree IH91-2 s06av18a=a` | `29889` | `7170` | appears historically in `group 0`, and also as a NOT-reference context for rare-earth searches | `case 2`, `case 3`, `case 4`, `case 5` | used as vegetation-type and band-depth reference, and as an exclusion cue |

### Why `Europium_Oxide` and `Kerogen` do not resolve into one neat rule block here

- Their title provenance is explicit in `splib06a.list`, `s06av18a.list`, and `conv.s06av18a.cmds`.
- But not every title is surfaced as a neat one-title/one-block entry in the copied `cmd.lib.setup.t5.2e1` excerpt.
- Some are spread across other sensor families, other command sets, historical logs, or cross-reference files.

So the correct documentation stance is:

- title provenance: confirmed
- rule-block provenance: not directly exposed in the currently mirrored excerpt set

## Separate direct rule hits from cross-reference hits and library-only evidence

The old repository does not surface every title in the same way. It is more accurate to separate evidence into three levels.

| Evidence level | Meaning | Example |
| --- | --- | --- |
| direct rule hit | the title appears inside a concrete `group` or `case` block in a rule-setup file | `Alunite`, `Fir_Tree` |
| cross-reference hit | the title appears in historical mapping files, record databases, or change logs that prove operational use | `Europium_Oxide`, `Kerogen` |
| library-only hit | the title is clearly present in base libraries and convolved lists, but no direct rule block is exposed in the mirrored setup excerpt | current `Europium_Oxide` / `Kerogen` status |

### Additional evidence for `Europium_Oxide GDS33`

| File | Verified content | Meaning |
| --- | --- | --- |
| [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | `splib04t 306 Europium_Oxide GDS33 =a FS358.1` | registered in the historical record-number database |
| [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | `record 1722` | also present in the historical AVIRIS95 convolved family |
| [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=Europium_Oxide GDS33 s06av18a=a` | explicit AVIRIS18 title-generation rule |

Summary:

- `Europium_Oxide GDS33` is a real legacy title.
- It is regenerated across multiple sensor-convolved families.
- But the mirrored `cmd.lib.setup.t5.2e1` excerpt does not currently expose a neat dedicated diagnostic block for it.

### Additional evidence for `Kerogen BK-Cornell`

| File | Verified content | Meaning |
| --- | --- | --- |
| [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | `splib04t 502 Kerogen BK-Cornell =a FS358.1` | historical record-database registration |
| [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | `record 6600` | stable presence in the historical AVIRIS95 convolved family |
| [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=Kerogen BK-Cornell s06av18a=a` | explicit AVIRIS18 title-generation rule |

Summary:

- `Kerogen BK-Cornell` is also a valid legacy title family.
- It is regenerated for multiple sensor families.
- But its exact diagnostic rule block is not directly exposed in the mirrored setup excerpt.

### What was searched more broadly in this phase

This phase extended the search to:

| Search scope | Result |
| --- | --- |
| full `tetracorder.cmds` grep | `Europium_Oxide` and `Kerogen` recur across many convolved command/list files |
| `cmd.lib.setup*`, `history`, `changes-documentation`, `find.rec.numbers` | title provenance and record mappings are repeatedly confirmed |
| multiple version families (`5.26e`, `5.27a`, `5.27a2`, `5.27c`, `5.27e`, `5.27f`, `5.27g`) | direct hits cluster in convolved lists, record databases, and cross-reference files rather than in one neat diagnostic block |

The most accurate conclusion at this point is:

- `Europium_Oxide GDS33` and `Kerogen BK-Cornell` were definitely used inside the legacy workflow.
- But unlike `Alunite`, they do not yet surface as clean, human-readable dedicated diagnostic rule blocks in the currently tracked setup paths.
- So the right statement is not “they had no rule block,” but “their diagnostic-block provenance is more distributed in the accessible legacy command ecosystem.”

## Reading the real rule block for `Alunite AL706 Na__ s06av18a=b`

| Field | Verified content | Meaning |
| --- | --- | --- |
| group | `group 14` | mapped to `1.4-1.5 nrw` |
| algorithm | `tricorder-primary` | primary expert-rule matcher |
| material title | `TITLE=Alunite AL706 Na__ s06av95a=b` and related `s06crj3a=b` lines | the same family appears in multiple sensor-specific convolved variants |
| output title | `alunite AL706 Na__` | human-facing output title |
| features | windows around `1.355-1.375`, `1.385-1.415`, `1.453-1.473` | narrow OH / sulfate doublet windows |
| constraints | `FD-FIT`, `DEPTH-FIT`, `FITALL` | acceptance thresholds |
| outputs | `fit depth fd` | generated scene products |

This title is therefore not just a library label. It is a full diagnostic entry that combines:

1. base sample `AL706`
2. narrow OH / sulfate absorption logic
3. group-14 placement
4. fit/depth/fd output generation

## Reading the real rule blocks for `Fir_Tree IH91-2 s06av18a=a`

This title is reused in several old legacy contexts.

### `case 2` vegetation type

| Field | Verified content | Meaning |
| --- | --- | --- |
| case | `case 2` | vegetation type classification |
| base record | `[splib06] 7170` | Fir_Tree base reference record |
| output title | `vegetation.type3 ( fir_tree IH91-2)` | vegetation subtype label |
| features | `DLw 0.522 0.552 0.737 0.767` | visible/NIR vegetation signature |
| constraints | `FD-FIT>0.3 0.5`, `DEPTH-FIT>0.3 0.5`, `FITALL` | scoring thresholds |

### `case 3`, `case 4`, `case 5`

| Case | Output title | Feature window | Meaning |
| --- | --- | --- | --- |
| `case 3` | `veg 0.9um-band depth` | `0.870 0.900 1.063 1.093` | 0.9um vegetation band-depth |
| `case 4` | `veg 1.2um-band depth` | `1.063 1.093 1.265 1.305` | 1.2um band-depth |
| `case 5` | `veg 1.4um-band depth` | `1.265 1.305 1.654 1.690` | 1.4um / water-related vegetation band-depth |

### Rare-earth search: NOT-reference role

| Location | Meaning |
| --- | --- |
| `group 20`, `group 21` comments referencing `NOTGREENVEG` and Fir_Tree | the vegetation signature is used as an exclusion cue to avoid rare-earth false positives |
| `.683` NOT-feature note | historical vegetation guard rail |

So `Fir_Tree IH91-2` is simultaneously:

- a positive vegetation-type reference
- a positive band-depth reference for several vegetation cases
- an exclusion reference in rare-earth search logic

## What the `.r` files actually do

When a user asks for “the `.r` file that defines `s06av18a`,” the accurate answer is:

- the identifier string itself lives in list/cmd/restart files
- the `.r` files define how feature and rule syntax is parsed and applied

### `getifeat.r`

| Field | Content | User takeaway |
| --- | --- | --- |
| subroutine | `getifeat` | feature-block parser |
| role | parses `define features` blocks | understands `f1a Dw ...`, `weight`, `ignore`, `mode`, `move` |
| importance characters | `O`, `W`, `D`, `M`, `?` | optional / weak / diagnostic / must-have style roles |
| NOT handling | returns control for `n` lines | hands NOT-feature parsing off to `getnotfeat` |

### `getnotfeat.r`

| Field | Content | User takeaway |
| --- | --- | --- |
| subroutine | `getnotfeat` | NOT-feature parser |
| example syntax | `n1a NOT [NOTGREENVEG] 1 0.50a 0.5` | if a disqualifying feature is present, reject the current material |
| role | parses exclusion references | this is the layer that supports vegetation-style exclusion logic |

### `readforcedisable.r`

| Field | Content | User takeaway |
| --- | --- | --- |
| subroutine | `readforcedisable` | reads `DISABLE/force-disable.txt` |
| core arrays | `groupfdisable`, `casefdisable` | explicit legacy disable masks |
| UI relevance | ancestor of the current `Disable groups` / `Disable cases` idea | old Tetracorder already had forced-disable mechanics |

### `reflsetup.r`

| Field | Content | User takeaway |
| --- | --- | --- |
| subroutine | `reflsetup` | reference-library setup engine |
| role | configures alternate libraries and outputs | the front-end of legacy reference parsing |
| significance | does not literally define title names, but decides which reference setup is active | one of the main entry routines for rule setup |

## One more compressed view by title and file type

### `Alunite AL706 Na__ ...`

| File type | Actual file | What it contains |
| --- | --- | --- |
| sample description | [alunite_al706.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/M/alunite_al706.html) | sample ID `AL706` |
| base reference | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) | `AREF`, `DESCRIPT`, `FEATANL` |
| convolved title | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | record `228` |
| convolve recipe | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=... s06av18a=b` |
| diagnostic rule block | [cmd.lib.setup.t5.2e1](../legacy_reference/spectroscopy-tetracorder/cuprite95/test5.26e1/cmd.lib.setup.t5.2e1) | group-14 narrow OH / sulfate rule |

### `Kerogen BK-Cornell ...`

| File type | Actual file | What it contains |
| --- | --- | --- |
| sample description | [kerogen_bk-cornell.html](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06/DESCRIPT/A/kerogen_bk-cornell.html) | sample/source description |
| base reference | [splib06a.list](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27g.cmds/WORK/splib06a.list) | `28209 AREF`, nearby `DESCRIPT`, `FEATANL` |
| convolved title | [s06av18a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av18a.list) | record `6600` |
| historical AVIRIS95 title | [s06av95a.list](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/s06av95a.list) | record `6600`, AVIRIS95 persistence |
| convolve recipe | [conv.s06av18a.cmds](../legacy_reference/spectroscopy-tetracorder/sl1/usgs/library06.conv/conv.s06av18a.cmds) | `TITLE=... s06av18a=a` |
| record database | [spectra.record.database](../legacy_reference/spectroscopy-tetracorder/tetracorder.cmds/tetracorder5.27e.cmds/find.rec.numbers/spectra.record.database) | FS358.1-era historical mapping |
| exact rule block | not directly surfaced in the copied representative excerpts | provenance confirmed, exact rule-block tracing still open |

## The specific titles the user asked about

### A. `Alunite AL706 Na__ s06av18a=b`

| File | Verified value | Meaning |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `966` | base `AREF` entry |
| `WORK/splib06a.list` | `966 AREF`, `962 DESCRIPT`, `970 FEATANL` | full base record family |
| `sl1/usgs/library06/DESCRIPT/M/alunite_al706.html` | `SAMPLE_ID: AL706` | `AL706` is a sample code |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Alunite AL706 Na__ s06av18a=b` | title-generation rule for AVIRIS18a |
| `sl1/usgs/library06.conv/s06av18a.list` | record `228` | final convolved record |

Interpretation:

- `Alunite` = material name
- `AL706` = sample ID
- `Na__` = title-side descriptor
- `s06av18a` = AVIRIS 2018 convolved family
- `=b` = sub-entry suffix

### B. `Europium_Oxide GDS33 s06av18a=a`

| File | Verified value | Meaning |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `7755` | base `AREF` entry |
| `WORK/splib06a.list` | `7755 AREF`, `7750 DESCRIPT`, `7759 FEATANL` | full base record family |
| `sl1/usgs/library06/DESCRIPT/M/euoxide_gds33.html` | `SAMPLE_ID: GDS33` | `GDS33` is a sample ID |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Europium_Oxide GDS33 s06av18a=a` | convolved title generation |
| `sl1/usgs/library06.conv/s06av18a.list` | record `1722` | final convolved record |

Interpretation:

- `GDS33` is not a score
- it is the sample identifier attached to the Europium Oxide reference

### C. `Kerogen BK-Cornell s06av18a=a`

| File | Verified value | Meaning |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `28209` | base `AREF` entry |
| `WORK/splib06a.list` | `28209 AREF`, `28205 DESCRIPT`, `28213 FEATANL` | full base record family |
| `sl1/usgs/library06/DESCRIPT/A/kerogen_bk-cornell.html` | `TITLE: Kerogen BK-Cornell DESCRIPT` | `BK-Cornell` is a sample/source tag |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Kerogen BK-Cornell s06av18a=a` | convolved title generation |
| `sl1/usgs/library06.conv/s06av18a.list` | record `6600` | final convolved record |

### D. `Fir_Tree IH91-2 s06av18a=a`

| File | Verified value | Meaning |
| --- | --- | --- |
| `WORK/splib06a.list.ref.txt` | record `29889` | base `AREF` entry |
| `WORK/splib06a.list` | `29889 AREF`, `29885 DESCRIPT`, `29893 FEATANL` | full base record family |
| `sl1/usgs/library06/DESCRIPT/V/firtree_ih91-2.html` | `SAMPLE_ID: IH91-2` | `IH91-2` is the specimen ID |
| `sl1/usgs/library06.conv/conv.s06av18a.cmds` | `==[Title]Fir_Tree IH91-2 s06av18a=a` | convolved title generation |
| `sl1/usgs/library06.conv/s06av18a.list` | record `7170` | final convolved record |

## What do suffixes like `=a`, `=b`, `=bbb` mean?

Across the repository, the same title family appears with suffixes such as:

- `=a`
- `=b`
- `=c`
- `=bbb`
- `=bb_`
- `=cc_`

These are not documented like a modern JSON schema. In practice they behave like title-level variant markers inside one processed / convolved family.

Safe interpretation:

| Suffix | Safe reading |
| --- | --- |
| `=a`, `=b`, `=c` | major convolved variants within one material-title family |
| `=bbb`, `=bb_`, `=cc_` | additional processed / auxiliary variants |

Users should not read them as probability ranks.

## Why the `.r` files still matter

The strings above mostly live in list, command, restart, and HTML description files, but the `.r` files are still essential because:

- `getifeat.r` reads diagnostic / must-have feature definitions
- `getnotfeat.r` reads NOT-feature logic
- `readforcedisable.r` reads group/case disable masks
- `reflsetup.r` explains `D`, `M`, `O`, `W`, and exclusion structures

So:

- the identifier names live in the list/cmd/restart ecosystem
- the rule semantics live in the RATFOR parser ecosystem

## How to read these strings in the current Python UI

### `Legacy external candidates`

These titles preserve the historical naming as much as possible, so they are intentionally closer to the original repository titles than to cleaned-up benchmark labels.

| UI string | Recommended reading |
| --- | --- |
| `Europium_Oxide GDS33 s06av18a=a` | Europium Oxide, sample `GDS33`, AVIRIS18a convolved variant |
| `Alunite AL706 Na__ s06av18a=b` | Alunite, sample `AL706`, descriptor `Na__`, AVIRIS18a convolved variant |
| `Kerogen BK-Cornell s06av18a=a` | Kerogen, sample/source tag `BK-Cornell` |
| `Fir_Tree IH91-2 s06av18a=a` | Fir_Tree, sample `IH91-2` |

### `Legacy candidate cluster N`

This is different:

- it is not a library title
- it is a temporary Python cluster label for unlabeled scene seeding

## Practical reading tips

When reading the current UI:

- treat `GDS33`, `AL706`, `BK-Cornell`, and `IH91-2` as sample/specimen tags
- treat `s06av18a` as a sensor-convolved library family code
- treat `=a`, `=b`, `=bbb` as sub-entry suffixes
- treat `Legacy candidate cluster N` as a temporary scene bucket
- treat group/case scores as heuristic ranking scores, not probabilities

## Continue reading

- [Winning Prototype Deep Dive](winning_prototype_deep_dive.md)
- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)
- [Korean glossary](legacy_identifier_glossary_ko.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

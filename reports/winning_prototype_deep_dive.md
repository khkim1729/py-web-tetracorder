# Winning Prototype Deep Dive

Navigation:

- [Back to README.md](../README.md)
- [Back to README_ko.md](../README_ko.md)
- [Korean version of this note](winning_prototype_deep_dive_ko.md)
- [Unlabelled Scene and External Library Workflow](unlabelled_external_library_workflow.md)
- [무라벨 장면과 외부 라이브러리 워크플로](unlabelled_external_library_workflow_ko.md)
- [Legacy Benchmark Walkthrough](legacy_benchmark_58class_walkthrough.md)
- [Legacy Benchmark Walkthrough Korean](legacy_benchmark_58class_walkthrough_ko.md)

This note explains, in a more implementation-oriented way, what `Winning prototype` means in `py-tetracorder`, how it differs from the historical legacy Tetracorder workflow, and how the clicked pixel spectrum is compared against both the winning prototype and the rest of the `Top library matches`.

## At a glance

![Winning prototype comparison](assets/winning_prototype_comparison.svg)

The orange line is the clicked pixel spectrum.

The blue dashed line is the winning prototype.

The important point is that the winning prototype is not a generic class label. It is one specific stored reference spectrum selected from the internal prototype library created during the current run.

## 1. What exactly is the winning prototype?

`py-tetracorder` builds an internal reference set from labelled scene pixels.

That internal reference set is not one mean vector per class. Instead, it is a small set of real spectra sampled from labelled pixels for each class, stored separately, and then reused as reference entries.

In practical terms:

1. the backend flattens the scene cube into `(pixels x bands)`
2. it finds labelled pixels for each class
3. it samples up to `max_train_per_class` real spectra from that class
4. it sorts those sampled spectra by mean intensity
5. it keeps them as separate stored spectra rather than averaging them into one curve
6. every scene pixel is compared against all stored reference spectra
7. the best-scoring stored spectrum becomes the `winning prototype`

So when the UI says `Winning prototype`, it means:

- one concrete stored spectrum
- from one concrete labelled pixel group
- chosen because it produced the highest blended similarity score for the clicked pixel

## 2. Why not just use one class average?

Because a single class can still contain large spectral variability.

For example, one class such as `Wheat` or `Asphalt` may include:

- brighter and darker instances
- mixture with nearby materials
- illumination differences
- moisture differences
- subtle within-class chemistry differences

If the system reduced the class to a single mean curve:

- the reference could become too smooth
- narrow absorption details could get washed out
- the class would become more brittle for real pixels

Keeping several real stored spectra per class preserves:

- local shape differences
- feature-depth differences
- realistic within-class diversity

That is what the earlier README phrase `keeps multiple representative spectra` was trying to say. More precisely, it means:

- the backend keeps several sampled real spectra from each class
- each one remains an independent stored reference entry
- those entries compete against one another during matching

## 3. How the clicked pixel is compared to the winning prototype

The comparison is not done by one single number alone.

The current Python pipeline combines two score families:

1. `spectral-angle similarity`
2. `feature similarity`

The final blended score is:

```text
blended_similarity = 0.6 * spectral_angle_similarity + 0.4 * feature_similarity
```

### 3.1 Spectral-angle similarity

This compares the overall shape of the clicked spectrum and the reference spectrum.

Implementation idea:

- normalize both spectra
- compute cosine similarity
- convert the angle into a score in `[0, 1]`

Meaning:

- high score: the whole curve shape is globally similar
- low score: the overall spectral trend differs

### 3.2 Feature similarity

This compares diagnostic absorption behavior.

Implementation idea:

1. detect important local minima in the reference spectrum
2. choose the strongest `feature windows`
3. compute continuum-style absorption depth in those windows
4. compare the clicked pixel's depth against the reference depth
5. convert the depth differences into a similarity score

Meaning:

- high score: the clicked spectrum expresses the important absorption features at similar strengths
- low score: the overall shape may look similar, but the key diagnostic features are not reproduced well

### 3.3 Blended winner selection

Every candidate stored spectrum receives:

- one global shape score
- one diagnostic feature score
- one blended score

The spectrum with the highest blended score becomes:

- the `winning prototype` in the spectrum panel
- the winning class assignment source for that pixel
- the source for `Fit`, `Depth`, `FD`, and `Confidence` interpretation

## 4. How this differs from old legacy Tetracorder

The old legacy `spectroscopy-tetracorder` was built around:

- externally prepared spectral libraries
- convolved instrument-specific libraries
- expert-system command files
- groups and cases
- diagnostic and must-have feature logic

The current Python implementation is different in one major way:

- instead of starting from an externally prepared convolved library file as the main classifier source, it constructs a scene-local prototype/reference set from labelled pixels

That means:

- legacy Tetracorder was primarily external-library and rule driven
- current `py-tetracorder` is prototype-library and score driven, with rule-style filtering layered on top

So the present winning prototype is not a direct one-to-one legacy `specpr` library record by default.

### What the new `Reference source` UI toggle means

The current UI now exposes two mental models:

- `Scene-local`
  This is the current default executable Python path. It builds the active reference set from labelled scene pixels and uses that set for scene-wide matching.
- `Legacy external`
  This switches the user's interpretation frame toward the historical Tetracorder path, where the main reference source comes from external spectral libraries and their sensor-convolved variants.

Important limitation:

- the current Python UI can now expose the historical catalog, groups, cases, and instrument-library command inventory
- the scene-wide numeric engine is still the Python vectorized matcher by default
- direct ingestion of full legacy `specpr` convolved library vectors as the main scene classifier source is documented and surfaced in the UI, but not yet a byte-for-byte replacement of the legacy compiled path

It is a Python-native stored reference spectrum that plays a similar operational role inside the modernized pipeline.

## 5. How `Top library matches` relates to the winning prototype

`Top library matches` is the ranked list of the best-scoring stored reference spectra.

The important distinction is:

- `Top library matches` shows several strong candidates
- `Winning prototype` is only the top candidate among them

So if the top four entries are:

- `#1 Wheat 1.000`
- `#2 Wheat 0.981`
- `#3 Wheat 0.980`
- `#4 Wheat 0.963`

then:

- all four are valid strong candidate spectra
- all four come from different stored reference entries
- the first one becomes the winning prototype because it received the highest blended score

## 6. What the graph is telling the user

The spectrum graph in the UI answers:

- is the clicked pixel close to the selected reference globally?
- where do the curves diverge?
- are the absorption dips aligned?
- is the match strong in shape only, or also in diagnostic features?

When reading the graph:

- orange = measured pixel
- blue = chosen reference
- small gap almost everywhere = strong whole-spectrum agreement
- aligned dips at diagnostic bands = strong feature agreement
- broad agreement but mismatched dips = likely high `Fit` but weaker `Depth`

## 7. Fit, Depth, FD, and Confidence

![Fit depth FD explainer](assets/fit_depth_fd_explainer.svg)

These maps are all derived from the clicked pixel's relation to the winning prototype.

### Fit

`Fit` is the whole-spectrum similarity to the winning prototype.

It is the scene-wide per-pixel winner score taken from the spectral-angle style comparison.

Use it to answer:

- does the overall curve look like the winning reference?

### Depth

`Depth` is the diagnostic absorption similarity to the winning prototype.

It is the scene-wide per-pixel winner score taken from the feature-depth comparison in the strongest reference windows.

Use it to answer:

- are the important absorption features reproduced strongly enough?

### FD

`FD` is:

```text
FD = Fit * Depth
```

Use it to answer:

- where is the pixel strong in both the global curve shape and the diagnostic feature behavior?

### Confidence

`Confidence` is the winning blended score:

```text
Confidence = 0.6 * Fit_like_component + 0.4 * Depth_like_component
```

Use it to answer:

- how strong is the final winning decision after both score families are combined?

## 8. A practical reading order for users

If a user clicks one pixel, a good interpretation order is:

1. read the predicted class and GT class
2. compare `Clicked pixel` and `Winning prototype` in the spectrum graph
3. inspect `Top library matches` to see whether the winner is clearly separated from the rest
4. inspect `Fit`, `Depth`, and `FD`
5. inspect `Confidence`
6. inspect rule interpretation and feature windows
7. inspect mixture components if the match seems mixed

That sequence helps the user understand:

- whether the match is clean
- whether it is ambiguous
- whether a second-ranked entry is nearly as plausible
- whether the issue is global curve mismatch or feature mismatch

## 9. What users should remember

The winning prototype is:

- a stored reference spectrum
- selected from several candidate stored spectra
- chosen by blended scoring
- not just a class name
- not just a mean signature

That is why it is useful for interpretation. It gives the user a concrete spectral object to compare against the clicked pixel, instead of only a categorical label.

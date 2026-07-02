from __future__ import annotations


FEATURE_MATRIX = [
    {
        "no": 1,
        "feature": "Single-spectrum identification",
        "status": "Supported",
        "description": "Users can inspect any clicked pixel as an independent spectrum, run ranked library matching, evaluate rule-filtered candidates, and view prototype comparison inside the UI.",
    },
    {
        "no": 2,
        "feature": "Image cube mapping",
        "status": "Supported",
        "description": "The backend classifies full hyperspectral scenes pixel-by-pixel and produces GT, classification, fit, depth, fd, and confidence artifacts.",
    },
    {
        "no": 3,
        "feature": "Extensible material / class library space",
        "status": "Supported",
        "description": "The engine can build a spectral library with many per-class exemplars from the dataset and search across all entries. The current shipped datasets are small, but the library/search code scales to larger material spaces.",
    },
    {
        "no": 4,
        "feature": "Mineral / material classification",
        "status": "Supported",
        "description": "Classes are predicted for every pixel and surfaced as GT-vs-prediction comparisons, scene summaries, and class-wise search results.",
    },
    {
        "no": 5,
        "feature": "Mixture-aware interpretation",
        "status": "Supported",
        "description": "For each clicked spectrum the UI shows NNLS-based component abundances and residual error, enabling practical mixture interpretation.",
    },
    {
        "no": 6,
        "feature": "Spectral unmixing / abundance modeling",
        "status": "Supported",
        "description": "The backend performs non-negative least-squares unmixing against the active library and reports abundance fractions plus reconstructed spectra.",
    },
    {
        "no": 7,
        "feature": "Rule-based expert interpretation",
        "status": "Supported",
        "description": "Library matches are filtered through Python rule modules with group/case disabling, diagnostic window checks, and explicit accepted vs rejected match reporting.",
    },
    {
        "no": 8,
        "feature": "Continuum removal / absorption feature analysis",
        "status": "Supported",
        "description": "Continuum-style feature depth windows are computed for ranking, fit/depth/fd scene products, and rule diagnostics.",
    },
    {
        "no": 9,
        "feature": "Library matching / spectral search",
        "status": "Supported",
        "description": "Any clicked spectrum can be searched against the generated spectral library and the top matches are ranked by blended spectral-angle and feature-depth similarity.",
    },
    {
        "no": 10,
        "feature": "Multi-group / multi-case processing",
        "status": "Supported",
        "description": "Matches are organized into Python-defined groups and cases, with per-group summaries and case-specific rule handling surfaced in the UI.",
    },
    {
        "no": 11,
        "feature": "Group / case disabling",
        "status": "Supported",
        "description": "Users can disable whole groups or cases before a run to emulate legacy selective processing and to study the effect on scene outputs and spectrum interpretation.",
    },
    {
        "no": 12,
        "feature": "Fit / depth / fd products",
        "status": "Supported",
        "description": "The scene pipeline writes dedicated fit, depth, and fd raster products and the UI displays them as inspectable panels.",
    },
    {
        "no": 13,
        "feature": "Custom color-coded maps",
        "status": "Supported",
        "description": "The UI provides GT segmentation, quicklook, classification, confidence, fit, depth, and fd maps with consistent palettes and direct pixel inspection.",
    },
    {
        "no": 14,
        "feature": "Audio output for spectrum interpretation",
        "status": "Supported",
        "description": "The UI can speak the clicked pixel interpretation in the browser using speech synthesis so users can hear the predicted material and confidence summary.",
    },
    {
        "no": 15,
        "feature": "Grain-size / feature-strength interpretation",
        "status": "Supported",
        "description": "The rule and feature modules expose diagnostic window depths and fd-style products, giving users a practical proxy for feature-strength-sensitive interpretation.",
    },
    {
        "no": 16,
        "feature": "Relative abundance / feature-strength interpretation",
        "status": "Supported",
        "description": "Confidence, depth, fd, and NNLS abundance components are exposed together so users can interpret both match strength and mixture fractions.",
    },
]

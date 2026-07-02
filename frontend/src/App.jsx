import React, { useEffect, useMemo, useRef, useState } from "react";

const SIMPLE_GROUP_PRESETS = [
  {
    id: "simple-water",
    label: "Water / Moisture / Cryo",
    description: "Water, OH, moisture, and cryogenic-style families bundled into one easy control.",
    groupIds: [13, 14, 15, 17, 19]
  },
  {
    id: "simple-vegetation",
    label: "Vegetation",
    description: "Plant detection and vegetation-dominant behavior.",
    groupIds: [3]
  },
  {
    id: "simple-built",
    label: "Built / Urban Materials",
    description: "Broad man-made and hard-surface style absorptions.",
    groupIds: [4, 5, 12]
  },
  {
    id: "simple-mineral",
    label: "Mineral / Soil / Rare Earth",
    description: "Electronic, mineral, soil, UV, and rare-earth style material families.",
    groupIds: [0, 1, 2, 6, 7, 8, 9, 10, 11, 16, 18, 20, 21, 22]
  }
];

const SIMPLE_CASE_PRESETS = [
  {
    id: "case-red-edge",
    label: "Vegetation Red-Edge",
    description: "Simplified vegetation edge behavior.",
    caseIds: [1]
  },
  {
    id: "case-veg-type",
    label: "Vegetation Type",
    description: "Coarse vegetation-type separation.",
    caseIds: [2]
  },
  {
    id: "case-veg-bands",
    label: "Vegetation Water Bands",
    description: "Vegetation absorption templates around 0.9, 1.2, and 1.4 um.",
    caseIds: [3, 4, 5]
  },
  {
    id: "case-mineral",
    label: "Mineral / Carbonate",
    description: "Mineral, chlorite-calcite, and carbonate-style rule templates.",
    caseIds: [6, 7]
  }
];

const PIXEL_COLORS = ["#d64242", "#f08c2e", "#f2c14e", "#2f9e44", "#1c7ed6", "#7b5cff"];
const RATIO_COMPARE_COLORS = ["#b5179e", "#0f9d58"];

const api = async (path, options) => {
  const response = await fetch(path, options);
  if (!response.ok) {
    const payload = await response.json().catch(async () => {
      const text = await response.text().catch(() => "");
      return { detail: text || "Request failed" };
    });
    if (response.status === 504) {
      throw new Error("Analysis timed out at the web proxy. The request may still finish in the backend. Please retry after a moment.");
    }
    throw new Error(payload.detail || `Request failed (${response.status})`);
  }
  return response.json();
};

const formatMetric = (value) => `${(value * 100).toFixed(2)}%`;
const formatScore = (value) => value.toFixed(3);
const formatInteger = (value) => (typeof value === "number" ? value.toLocaleString() : "n/a");
const formatMarsCoord = (lat, lon) => {
  if (lat == null || lon == null) return "Unknown location";
  const latText = `${Math.abs(lat).toFixed(2)}°${lat >= 0 ? "N" : "S"}`;
  const lonText = `${Number(lon).toFixed(2)}°E`;
  return `${latText}, ${lonText}`;
};

const buildLegacyPredictionSummary = (pixel) => {
  const top = pixel?.legacy_external_candidates?.matches?.[0];
  if (!top) {
    return {
      title: "No ranked legacy external title",
      group: pixel?.legacy_group_case_breakdown?.inferred_group || "n/a",
      caseName: pixel?.legacy_group_case_breakdown?.inferred_case || "n/a",
      cluster: pixel?.predicted_class_id ?? "n/a",
      score: null,
      sensorCode: null,
    };
  }
  return {
    title: top.title,
    group: pixel?.legacy_group_case_breakdown?.inferred_group || top.group_name,
    caseName: pixel?.legacy_group_case_breakdown?.inferred_case || top.case_name,
    cluster: pixel?.predicted_class_id ?? "n/a",
    score: top.score,
    sensorCode: top.sensor_code || null,
  };
};

const axisTicks = (min, max, count) => {
  if (count <= 1) return [min];
  return Array.from({ length: count }, (_, index) => min + ((max - min) * index) / (count - 1));
};

const buildPath = (xs, ys, width, height, padding) => {
  if (!xs?.length || !ys?.length) return "";
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const usableWidth = width - padding * 2;
  const usableHeight = height - padding * 2;
  return xs
    .map((x, index) => {
      const px = padding + ((x - minX) / Math.max(maxX - minX, 1e-6)) * usableWidth;
      const py = height - padding - ((ys[index] - minY) / Math.max(maxY - minY, 1e-6)) * usableHeight;
      return `${index === 0 ? "M" : "L"} ${px.toFixed(2)} ${py.toFixed(2)}`;
    })
    .join(" ");
};

const buildPathRange = (xs, ys, width, height, padding, domain) => {
  if (!xs?.length || !ys?.length || !domain) return "";
  const usableWidth = width - padding * 2;
  const usableHeight = height - padding * 2;
  const points = [];
  for (let index = 0; index < xs.length; index += 1) {
    const x = xs[index];
    const y = ys[index];
    if (x < domain.minX || x > domain.maxX || !Number.isFinite(y)) continue;
    const px = padding + ((x - domain.minX) / Math.max(domain.maxX - domain.minX, 1e-6)) * usableWidth;
    const py = height - padding - ((y - domain.minY) / Math.max(domain.maxY - domain.minY, 1e-6)) * usableHeight;
    points.push(`${points.length === 0 ? "M" : "L"} ${px.toFixed(2)} ${py.toFixed(2)}`);
  }
  return points.join(" ");
};

const smoothSeries = (values, windowSize) => {
  if (!values?.length || windowSize <= 1) return values || [];
  const radius = Math.floor(windowSize / 2);
  return values.map((_, index) => {
    let total = 0;
    let count = 0;
    for (let offset = -radius; offset <= radius; offset += 1) {
      const probe = index + offset;
      if (probe < 0 || probe >= values.length) continue;
      total += values[probe];
      count += 1;
    }
    return total / Math.max(count, 1);
  });
};

const zoomRange = (min, max, factor) => {
  const center = (min + max) / 2;
  const half = ((max - min) * factor) / 2;
  return { min: center - half, max: center + half };
};

const nearestIndexForX = (xs, target) => {
  if (!xs?.length) return 0;
  let bestIndex = 0;
  let bestDistance = Number.POSITIVE_INFINITY;
  xs.forEach((value, index) => {
    const distance = Math.abs(value - target);
    if (distance < bestDistance) {
      bestDistance = distance;
      bestIndex = index;
    }
  });
  return bestIndex;
};

const normalizeDomain = (domain, fallback, minSpanX = 8, minSpanY = 1e-4) => {
  const safe = { ...(domain || fallback) };
  if (!Number.isFinite(safe.minX) || !Number.isFinite(safe.maxX) || safe.maxX - safe.minX < minSpanX) {
    const centerX = Number.isFinite(safe.minX) && Number.isFinite(safe.maxX) ? (safe.minX + safe.maxX) / 2 : (fallback.minX + fallback.maxX) / 2;
    safe.minX = centerX - minSpanX / 2;
    safe.maxX = centerX + minSpanX / 2;
  }
  if (!Number.isFinite(safe.minY) || !Number.isFinite(safe.maxY) || safe.maxY - safe.minY < minSpanY) {
    const centerY = Number.isFinite(safe.minY) && Number.isFinite(safe.maxY) ? (safe.minY + safe.maxY) / 2 : (fallback.minY + fallback.maxY) / 2;
    safe.minY = centerY - minSpanY / 2;
    safe.maxY = centerY + minSpanY / 2;
  }
  if (safe.minX < fallback.minX) {
    const shift = fallback.minX - safe.minX;
    safe.minX += shift;
    safe.maxX += shift;
  }
  if (safe.maxX > fallback.maxX) {
    const shift = safe.maxX - fallback.maxX;
    safe.minX -= shift;
    safe.maxX -= shift;
  }
  if (safe.minX < fallback.minX) safe.minX = fallback.minX;
  if (safe.maxX > fallback.maxX) safe.maxX = fallback.maxX;
  return safe;
};

const zoomDomainAtPoint = (domain, fallback, anchorX, anchorY, factor) => {
  const spanX = domain.maxX - domain.minX;
  const spanY = domain.maxY - domain.minY;
  const next = {
    minX: anchorX - (anchorX - domain.minX) * factor,
    maxX: anchorX + (domain.maxX - anchorX) * factor,
    minY: anchorY - (anchorY - domain.minY) * factor,
    maxY: anchorY + (domain.maxY - anchorY) * factor,
  };
  return normalizeDomain(next, fallback, Math.min(Math.max(spanX * 0.08, 8), fallback.maxX - fallback.minX), Math.max(spanY * 0.05, 1e-4));
};

function CollapsiblePanel({ title, subtitle, defaultOpen = true, children, className = "" }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <section className={`panel collapsible ${className}`.trim()}>
      <button type="button" className="panel-toggle" onClick={() => setOpen((value) => !value)}>
        <div>
          <h2>{title}</h2>
          {subtitle ? <p className="mini">{subtitle}</p> : null}
        </div>
        <span className="panel-toggle-icon">{open ? "−" : "+"}</span>
      </button>
      {open ? <div className="panel-body">{children}</div> : null}
    </section>
  );
}

function CheckboxGroup({ label, helper, options, selected, onToggle }) {
  return (
    <div className="checklist-block">
      <div className="field-head">
        <p className="field-hint">{label}</p>
        <span className="count-pill">{options.length}</span>
      </div>
      <p className="mini">{helper}</p>
      <div className="checklist">
        {options.map((option) => (
          <label key={option.key || option.value} className="check-item">
            <input
              type="checkbox"
              checked={selected.includes(option.value)}
              onChange={() => onToggle(option.value)}
            />
            <span>
              <strong>{option.label}</strong>
              {option.description ? <small>{option.description}</small> : null}
            </span>
          </label>
        ))}
      </div>
    </div>
  );
}

function SegmentedToggle({ label, value, options, onChange }) {
  return (
    <div className="segmented-block">
      <p className="field-hint">{label}</p>
      <div className="segmented">
        {options.map((option) => (
          <button
            key={option.value}
            type="button"
            className={`segment ${value === option.value ? "segment-active" : ""}`}
            onClick={() => onChange(option.value)}
          >
            <strong>{option.label}</strong>
            <small>{option.description}</small>
          </button>
        ))}
      </div>
    </div>
  );
}

function ToggleCard({ title, description, open, onToggle, children, count }) {
  return (
    <div className="toggle-card">
      <div className="toggle-card-head">
        <div>
          <p className="field-hint">{title}</p>
          <p className="mini">{description}</p>
        </div>
        <div className="toggle-card-actions">
          <span className="count-pill">{count}</span>
          <button type="button" className="ghost-button" onClick={onToggle}>
            {open ? "Hide" : "Show"}
          </button>
        </div>
      </div>
      {open ? children : null}
    </div>
  );
}

function WorkflowCard({ referenceSource, forceUnlabelled }) {
  if (referenceSource !== "legacy_external_convolved") return null;
  const steps = [
    "Load historical external reference libraries and the nearest sensor-convolved family.",
    "Read the legacy group, case, and command inventory to recover the expert-system context.",
    forceUnlabelled
      ? "Force unlabeled execution and seed the scene with unsupervised spectral candidates instead of GT-derived prototypes."
      : "Keep labelled support available to the Python matcher while still exposing the historical external-library context.",
    "Score pixels against the working candidates, then map them back to the parsed external library catalog.",
    "Apply group/case disabling plus diagnostic and must-have style checks to keep rule-consistent material families.",
    "Write scene products and expose per-pixel external candidates, rules, feature windows, and mixture cues.",
  ];
  return (
    <div className="info-note workflow-card">
      <strong>Legacy external workflow</strong>
      <p className="mini">
        This mode follows the original Tetracorder reasoning order more closely: external material library first,
        sensor-specific convolution second, rule logic third, scene interpretation last.
      </p>
      <ol className="workflow-list">
        {steps.map((step, index) => (
          <li key={step} className="mini">
            <span className="workflow-step">{index + 1}.</span> {step}
          </li>
        ))}
      </ol>
      <p className="mini">
        In this Python port, the closest unlabeled analogue is `Legacy external` plus `Force unlabeled legacy execution`.
      </p>
    </div>
  );
}

function StatChip({ label, value }) {
  return (
    <div className="stat-chip">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function StatusBanner({ loading, error, result }) {
  if (error) {
    return (
      <div className="status-banner status-error">
        <strong>Analysis issue</strong>
        <p>{error}</p>
      </div>
    );
  }
  if (loading) {
    return (
      <div className="status-banner status-loading">
        <strong>Running analysis</strong>
        <p>The backend is loading data, building the spectral library, scoring the scene, and writing map products.</p>
      </div>
    );
  }
  if (result) {
    return (
      <div className="status-banner status-ok">
        <strong>Latest run ready</strong>
        <p>
          {result.display_name} is loaded. Click the map to inspect spectra, matches, rules, and mixture components.
        </p>
      </div>
    );
  }
  return (
    <div className="status-banner">
      <strong>Ready</strong>
      <p>Select a scene and run the pipeline. The browser will show scene products and pixel-level interpretation together.</p>
    </div>
  );
}

function DatasetOverview({ dataset, sceneName }) {
  if (!dataset) return null;
  const sceneMeta = dataset.scene_details?.[sceneName] || null;
  return (
    <div className="overview-card">
      <div>
        <p className="mini">Current dataset</p>
        <h3>{dataset.display_name}</h3>
        {sceneName ? <p className="mini">Scene: {sceneName}</p> : null}
        {sceneMeta?.source_name ? <p className="mini">Source: {sceneMeta.source_name}</p> : null}
        {sceneMeta?.location_label ? <p className="mini">Mars location: {sceneMeta.location_label}</p> : null}
      </div>
      <div className="overview-grid">
        <StatChip label="Scenes" value={dataset.scenes.length} />
        <StatChip label="Classes" value={dataset.classes} />
        <StatChip label="GT" value={dataset.has_ground_truth ? "Available" : "None"} />
      </div>
    </div>
  );
}

function MarsSceneAtlas({ dataset, activeSceneName, onSelectScene }) {
  if (!dataset || dataset.name !== "mars_crism_sources") return null;
  const scenes = Object.entries(dataset.scene_details || {})
    .filter(([, meta]) => meta?.center_lat_deg != null && meta?.center_lon_deg != null)
    .map(([name, meta]) => ({ name, ...meta }));
  if (!scenes.length) return null;

  return (
    <div className="overview-card mars-atlas-card">
      <div className="section-head">
        <div>
          <h3>Mars Scene Atlas</h3>
          <p className="mini">Scene selector mapped onto an approximate Mars globe so you can see which region each CRISM scene covers.</p>
        </div>
        <span className="count-pill">{scenes.length} scenes</span>
      </div>
      <div className="mars-atlas-grid">
        <div className="mars-globe">
          <div className="mars-globe-grid" />
          {scenes.map((scene) => {
            const x = (scene.center_lon_deg / 360) * 100;
            const y = ((90 - scene.center_lat_deg) / 180) * 100;
            const active = scene.name === activeSceneName;
            return (
              <button
                key={scene.name}
                type="button"
                className={`mars-scene-dot ${active ? "mars-scene-dot-active" : ""}`.trim()}
                style={{ left: `${x}%`, top: `${y}%` }}
                title={`${scene.name} | ${scene.location_label || formatMarsCoord(scene.center_lat_deg, scene.center_lon_deg)}`}
                onClick={() => onSelectScene?.(scene.name)}
              />
            );
          })}
        </div>
        <div className="mars-scene-list">
          {scenes.map((scene) => (
            <article key={scene.name} className={`mars-scene-item ${scene.name === activeSceneName ? "mars-scene-item-active" : ""}`.trim()} onClick={() => onSelectScene?.(scene.name)} role="button" tabIndex={0}>
              <strong>{scene.name}</strong>
              <p className="mini">{scene.region_name || "CRISM targeted scene"}</p>
              <p className="mini">{scene.location_label || formatMarsCoord(scene.center_lat_deg, scene.center_lon_deg)}</p>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}

function ClassificationColorLegend({ result, selectedPoints, comparisonPoints }) {
  if (!result) return null;
  const classLegend = result.class_legend || [];
  const materialLegend = classLegend.filter((item) => item.legacy_material_label || item.legacy_material_title);
  return (
    <aside className="map-legend-card">
      <div className="artifact-head">
        <h3>Color Guide</h3>
        <p className="mini">Classification colors are categorical labels, not a numeric heat scale.</p>
      </div>
      <div className="map-legend-section">
        <strong>Selected reference pixels</strong>
        <div className="map-legend-list">
          {(selectedPoints || []).map((point, index) => (
            <span key={point.id} className="map-legend-item">
              <i className="legend-chip" style={{ background: point.color }} />
              Pixel {index + 1} ({point.x}, {point.y})
            </span>
          ))}
          {(comparisonPoints || []).map((point, index) => (
            <span key={point.id} className="map-legend-item">
              <i className="legend-chip legend-chip-outline" style={{ borderColor: point.color }} />
              Shift pair {index + 1} ({point.x}, {point.y})
            </span>
          ))}
          {!selectedPoints?.length && !comparisonPoints?.length ? (
            <p className="mini">Click the map to register reference colors here.</p>
          ) : null}
        </div>
      </div>
      {materialLegend.length ? (
        <div className="map-legend-section">
          <strong>Tetracorder-style material legend</strong>
          <p className="mini">Everest-style reading aid. Each map color is paired with the representative legacy material title currently attached to that class or cluster.</p>
          <div className="map-legend-list scroll material-legend-list">
            {materialLegend.map((item) => (
              <span key={`material-${item.class_id}-${item.label}`} className="map-legend-item map-legend-item-wide material-legend-item">
                <i className="legend-chip" style={{ background: item.color }} />
                <span>
                  <strong>{item.legacy_material_label || item.label}</strong>
                  <small>{item.legacy_material_title || item.label}</small>
                  <small>{item.legacy_group_name || "Unknown group"} | {item.legacy_case_name || "Unknown case"}</small>
                </span>
              </span>
            ))}
          </div>
        </div>
      ) : null}
      <div className="map-legend-section">
        <strong>Classification classes / clusters</strong>
        <div className="map-legend-list scroll">
          {classLegend.map((item) => (
            <span key={`${item.class_id}-${item.label}`} className="map-legend-item map-legend-item-wide">
              <i className="legend-chip" style={{ background: item.color }} />
              <span>{item.label}</span>
              <small>{item.pixel_count.toLocaleString()} px</small>
            </span>
          ))}
        </div>
      </div>
    </aside>
  );
}

function LibraryComparisonCard({ referenceSource, activeDataset, pixel, result }) {
  const librarySummary = result?.legacy_library_summary;
  const knownSide = referenceSource === "legacy_external_convolved"
    ? {
        title: "Known material spectral library",
        text: "Parsed legacy convolved material titles and historical group/case rules. This is the Tetracorder-style known reference side."
      }
    : {
        title: "Known material spectral library",
        text: "Scene-local prototype/reference spectra sampled from labelled support pixels. This is the Python convenience path."
      };

  const unknownSide = pixel
    ? {
        title: "Unknown scene spectrum",
        text: `Active pixel (${pixel.x}, ${pixel.y}) is the current unknown spectrum being compared against the known library.`
      }
    : {
        title: "Unknown scene spectrum",
        text: activeDataset?.has_ground_truth === false
          ? "The unknown side is the unlabeled Cuprite scene. Click any pixel to treat that pixel spectrum as the current unknown target."
          : "The unknown side is the scene pixel you click in the classification map."
      };

  return (
    <div className="hero-library-card">
      <div className="section-head">
        <h3>Known library vs unknown spectrum</h3>
        <span className="count-pill">{referenceSource === "legacy_external_convolved" ? "Legacy frame" : "Python frame"}</span>
      </div>
      <div className="hero-library-grid">
        <article className="hero-library-side">
          <strong>{knownSide.title}</strong>
          <p className="mini">{knownSide.text}</p>
        </article>
        <article className="hero-library-side">
          <strong>{unknownSide.title}</strong>
          <p className="mini">{unknownSide.text}</p>
        </article>
      </div>
      {librarySummary ? (
        <div className="hero-library-stats">
          <span><strong>{formatInteger(librarySummary.total_entries)}</strong> parsed convolved reference spectra</span>
          <span><strong>{formatInteger(librarySummary.total_material_labels)}</strong> material labels across all sensor families</span>
          <span><strong>{librarySummary.sensor_family_count}</strong> sensor families mirrored from legacy Tetracorder</span>
          <span><strong>{librarySummary.active_sensor_code || "n/a"}</strong> active family for this scene</span>
          <span><strong>{formatInteger(librarySummary.active_entry_count)}</strong> active convolved entries for this scene</span>
          <span><strong>{formatInteger(librarySummary.active_material_label_count)}</strong> active material labels for this scene</span>
        </div>
      ) : null}
      <p className="mini">
        Tetracorder is fundamentally a comparison system: it compares an unknown measured spectrum against a known material library, then filters the candidate list through group/case and feature logic. The UI now keeps that comparison visible in the first panel.
      </p>
      {result?.metrics?.unlabelled_execution ? (
        <p className="mini">
          Current run is in unlabeled execution mode, so no GT-derived prototype construction is used to seed the reference side.
        </p>
      ) : null}
      {activeDataset?.name === "mars_crism_sources" ? (
        <p className="mini">
          Mars CRISM note: ratioed I/F interpretation is denominator-aware. The suggested CRISM type spectra use a spectrally bland local denominator from the same observation and detector column, not a fixed global Mars reference site.
        </p>
      ) : null}
    </div>
  );
}

function CapabilityPanel({ capabilities }) {
  if (!capabilities.length) return null;
  return (
    <CollapsiblePanel
      title="Feature Matrix"
      subtitle="What this Python stack exposes today"
      defaultOpen={false}
    >
      <div className="capability-list">
        {capabilities.map((item) => (
          <article key={item.no} className="capability-item">
            <div className="capability-top">
              <strong>{item.no}. {item.feature}</strong>
              <span className={`capability-badge capability-${item.status.toLowerCase()}`}>{item.status}</span>
            </div>
            <p className="mini">{item.description}</p>
          </article>
        ))}
      </div>
    </CollapsiblePanel>
  );
}

function LegacyCatalogPanel({ catalog }) {
  if (!catalog) return null;
  return (
    <CollapsiblePanel
      title="Legacy Catalog"
      subtitle="Parsed from historical Tetracorder groups, cases, .r routines, and library command sets"
      defaultOpen={false}
    >
      <div className="legacy-summary">
        <StatChip label="Groups" value={catalog.summary.group_count} />
        <StatChip label="Cases" value={catalog.summary.case_count} />
        <StatChip label="Libraries" value={catalog.summary.instrument_library_count} />
        <StatChip label="Source files" value={catalog.summary.source_file_count || 0} />
      </div>
      <div className="info-note">
        <strong>What this means</strong>
        <p className="mini">
          The app now loads the legacy rule catalog directly from the historical Tetracorder repository. Disabling a
          group or case removes rule-accepted matches assigned to that legacy family. Some benchmark datasets will only
          exercise a subset of the full catalog because their labelled classes do not span every historical material domain.
        </p>
        <p className="mini">
          This panel also shows which legacy `.r` or command files are currently being read for catalog, rule, and
          external-library context. It is meant to make the Python UI less opaque for users who want to audit the legacy sources.
        </p>
        <p className="mini">
          <a href="https://github.com/hyperspectral-imaging-AI-project/py-tetracorder/blob/main/reports/legacy_identifier_glossary.md" target="_blank" rel="noreferrer">Open the legacy identifier glossary</a>
          {" · "}
          <a href="https://github.com/hyperspectral-imaging-AI-project/py-tetracorder/blob/main/reports/legacy_identifier_glossary_ko.md" target="_blank" rel="noreferrer">한국어 용어집</a>
        </p>
      </div>
      <div className="legacy-section">
        <div className="section-head">
          <h3>Loaded legacy source files</h3>
          <span className="count-pill">{catalog.sources?.length || 0}</span>
        </div>
        <div className="legacy-list">
          {(catalog.sources || []).map((item) => (
            <article key={item.path} className="legacy-item">
              <strong>{item.label}</strong>
              <p className="mini">{item.role}</p>
              <p className="mini">File: {item.path}</p>
              <p className="mini">Type: {item.kind}</p>
              {(item.snippets || []).length ? (
                <div className="snippet-list">
                  {item.snippets.map((snippet) => (
                    <p key={`${item.path}-${snippet.line}`} className="mini snippet-line">
                      <span>L{snippet.line}</span> {snippet.text}
                    </p>
                  ))}
                </div>
              ) : null}
            </article>
          ))}
        </div>
      </div>
      <div className="legacy-section">
        <div className="section-head">
          <h3>Rule legend</h3>
          <span className="count-pill">{catalog.rule_legends?.length || 0}</span>
        </div>
        <div className="legacy-list">
          {(catalog.rule_legends || []).map((item) => (
            <article key={`${item.code}-${item.source_path}`} className="legacy-item">
              <strong>{item.code} · {item.name}</strong>
              <p className="mini">{item.meaning}</p>
              <p className="mini">Source: {item.source_path}:{item.source_line}</p>
            </article>
          ))}
        </div>
      </div>
      <div className="legacy-section">
        <div className="section-head">
          <h3>Groups</h3>
          <span className="count-pill">{catalog.groups.length}</span>
        </div>
        <div className="legacy-list">
          {catalog.groups.map((group) => (
            <article key={group.group_id} className="legacy-item">
              <strong>{group.group_id}. {group.short_name}</strong>
              <p className="mini">{group.description}</p>
              {group.directory ? <p className="mini">Legacy dir: {group.directory}</p> : null}
            </article>
          ))}
        </div>
      </div>
      <div className="legacy-section">
        <div className="section-head">
          <h3>Cases</h3>
          <span className="count-pill">{catalog.cases.length}</span>
        </div>
        <div className="legacy-list">
          {catalog.cases.map((item) => (
            <article key={item.case_id} className="legacy-item">
              <strong>{item.case_id}. {item.short_name}</strong>
              <p className="mini">{item.description}</p>
              {item.directory ? <p className="mini">Legacy dir: {item.directory}</p> : null}
            </article>
          ))}
        </div>
      </div>
      <div className="legacy-section">
        <div className="section-head">
          <h3>Convolved instrument-library records</h3>
          <span className="count-pill">{catalog.instrument_libraries?.length || 0}</span>
        </div>
        <div className="legacy-list">
          {(catalog.instrument_libraries || []).slice(0, 24).map((item) => (
            <article key={item.file_name} className="legacy-item">
              <strong>{item.library_id}</strong>
              <p className="mini">Command file: {item.file_name}</p>
            </article>
          ))}
        </div>
        {(catalog.instrument_libraries || []).length > 24 ? (
          <p className="mini">Only the first 24 convolved instrument-library command records are shown here to keep the panel readable.</p>
        ) : null}
      </div>
    </CollapsiblePanel>
  );
}

function ArtifactCard({ title, subtitle, description, src }) {
  return (
    <article className="small-card">
      <div className="artifact-head">
        <h3>{title}</h3>
        {subtitle ? <p className="mini">{subtitle}</p> : null}
      </div>
      {description ? <p className="mini">{description}</p> : null}
      <img src={src} alt={title} />
    </article>
  );
}

function ImageWithMarker({ src, alt, selectedPoints, shape, className = "" }) {
  return (
    <div className={`image-marker-frame ${className}`.trim()}>
      <img src={src} alt={alt} />
      {selectedPoints?.length && shape ? (
        <svg
          className="marker-layer"
          viewBox={`0 0 ${shape[1]} ${shape[0]}`}
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {selectedPoints.map((point) => (
            <rect
              key={point.id}
              x={point.x - 0.5}
              y={point.y - 0.5}
              width="1"
              height="1"
              fill={point.color}
              stroke={point.color}
              strokeWidth="0.4"
            />
          ))}
        </svg>
      ) : null}
    </div>
  );
}

function InteractiveSceneImage({
  title,
  description,
  baseSrc,
  overlaySrc = null,
  result,
  selectedPoints,
  comparisonPoints,
  hoveredCoord,
  setHoveredCoord,
  getMapCoordinates,
  inspectPixel,
}) {
  if (!result) return null;
  return (
    <section className="map-card">
      <div className="map-head">
        <div>
          <h2>{title}</h2>
          <p>{description}</p>
        </div>
        <div className="map-head-side">
          <p className="mini map-hover-readout">
            {hoveredCoord ? `Hover pixel (${hoveredCoord.x}, ${hoveredCoord.y})` : "Hover to read live pixel coordinates."}
          </p>
        </div>
      </div>
      <div className="map-card-body map-card-body-single">
        <div
          className={`map-stack ${overlaySrc ? "" : "quicklook-stack"}`.trim()}
          onClick={inspectPixel}
          onMouseMove={(event) => setHoveredCoord(getMapCoordinates(event))}
          onMouseLeave={() => setHoveredCoord(null)}
        >
          <img src={baseSrc} alt={title} className="quicklook" />
          {overlaySrc ? <img src={overlaySrc} alt={`${title} overlay`} className="overlay" /> : null}
          {hoveredCoord ? <div className="hover-chip">({hoveredCoord.x}, {hoveredCoord.y})</div> : null}
          <svg
            className="marker-layer"
            viewBox={`0 0 ${result.shape[1]} ${result.shape[0]}`}
            preserveAspectRatio="none"
            aria-hidden="true"
          >
            {selectedPoints.map((point) => (
              <rect
                key={point.id}
                x={point.x - 0.5}
                y={point.y - 0.5}
                width="1"
                height="1"
                fill={point.color}
                stroke={point.color}
                strokeWidth="0.4"
              />
            ))}
            {comparisonPoints.map((point) => (
              <rect
                key={point.id}
                x={point.x - 0.65}
                y={point.y - 0.65}
                width="1.3"
                height="1.3"
                fill="none"
                stroke={point.color}
                strokeWidth="0.8"
              />
            ))}
          </svg>
        </div>
      </div>
    </section>
  );
}

function MarkerArtifactCard({ title, subtitle, description, src, selectedPoints, shape, sizeMode }) {
  return (
    <article className={`small-card ${sizeMode === "compact" ? "small-card-compact" : ""}`.trim()}>
      <div className="artifact-head">
        <h3>{title}</h3>
        {subtitle ? <p className="mini">{subtitle}</p> : null}
      </div>
      {description ? <p className="mini">{description}</p> : null}
      <ImageWithMarker src={src} alt={title} selectedPoints={selectedPoints} shape={shape} />
    </article>
  );
}

function SceneProductShowcase({ result, selectedKey, onSelect, selectedPoints, showCompare, onToggleCompare, sizeMode }) {
  if (!result) return null;

  const products = [
    {
      key: "classification",
      title: "Classification Map",
      subtitle: "Winning class per pixel",
      description: "The main hard-decision map. Use this to see which class wins at each pixel before drilling into confidence or diagnostic products.",
      src: result.artifacts.classification
    },
    {
      key: "confidence",
      title: "Confidence",
      subtitle: "Blended match strength",
      description: "Confidence is the winning blended similarity score. It combines global spectral-angle agreement and diagnostic absorption-feature agreement.",
      src: result.artifacts.confidence
    },
    {
      key: "fit",
      title: "Fit",
      subtitle: "Global spectral-shape agreement",
      description: "Fit highlights how closely the full pixel spectrum follows the winning prototype over all bands. High values mean the overall spectral shape is consistent.",
      src: result.artifacts.fit
    },
    {
      key: "depth",
      title: "Depth",
      subtitle: "Absorption-feature agreement",
      description: "Depth emphasizes diagnostic feature strength. It measures how well the pixel reproduces the winning prototype's strongest continuum-style absorption depths.",
      src: result.artifacts.depth
    },
    {
      key: "fd",
      title: "FD",
      subtitle: "Combined fit × depth score",
      description: "FD multiplies fit and depth, so bright regions are pixels that agree with the winning prototype both globally and in the most diagnostic feature windows.",
      src: result.artifacts.fd
    },
    {
      key: "red_edge_shift",
      title: "Red-edge Shift",
      subtitle: "Vegetation red-edge position relative to green grass",
      description: "Inspired by the legacy nvres red-edge display. Warm colors indicate a stronger shift to shorter wavelength; black means weak or non-vegetated red-edge response.",
      src: result.artifacts.red_edge_shift
    },
    {
      key: "quicklook",
      title: "Quicklook",
      subtitle: "RGB orientation view",
      description: "Quicklook stretches three scene bands into RGB so users can orient themselves spatially before inspecting classification or spectral-fit products.",
      src: result.artifacts.quicklook
    },
    {
      key: "gt_segmentation",
      title: "GT Segmentation",
      subtitle: "Annotated reference labels",
      description: "Ground-truth label mask. These are the labelled pixels used for prototype construction and held-out evaluation.",
      src: result.artifacts.gt_segmentation
    }
  ];

  const active = products.find((item) => item.key === selectedKey) || products[1];

  const compareProducts = products.filter((item) => ["fit", "depth", "fd"].includes(item.key));

  return (
    <section className={`panel showcase-card ${sizeMode === "compact" ? "showcase-card-compact" : ""}`.trim()}>
      <div className="showcase-head">
        <div>
          <p className="eyebrow">Scene products</p>
          <h2>{showCompare ? "Fit / Depth / FD Compare" : active.title}</h2>
          <p className="mini">{showCompare ? "Synchronized side-by-side comparison for the three diagnostic products." : active.subtitle}</p>
        </div>
        <div className="showcase-actions">
          <span className="count-pill">Fit / Depth / FD focus</span>
          <button type="button" className="ghost-button" onClick={() => onToggleCompare((value) => !value)}>
            {showCompare ? "Single view" : "Compare mode"}
          </button>
        </div>
      </div>
      {showCompare ? (
        <>
          <p className="lede showcase-copy">
            Compare the three diagnostic rasters side by side. The same clicked pixel marker is drawn in all three views so you can judge whether a region is strong in whole-spectrum fit, in absorption-feature depth, or only in the combined `FD` product.
          </p>
          <div className="compare-grid">
            {compareProducts.map((product) => (
              <article key={product.key} className="compare-card">
                <div className="artifact-head">
                  <h3>{product.title}</h3>
                  <p className="mini">{product.subtitle}</p>
                </div>
                <ImageWithMarker
                  src={product.src}
                  alt={product.title}
                  selectedPoints={selectedPoints}
                  shape={result.shape}
                  className="showcase-image"
                />
                <p className="mini compare-copy">{product.description}</p>
              </article>
            ))}
          </div>
        </>
      ) : (
        <>
          <p className="lede showcase-copy">{active.description}</p>
          <ImageWithMarker
            src={active.src}
            alt={active.title}
            selectedPoints={selectedPoints}
            shape={result.shape}
            className="showcase-image"
          />
          <div className="showcase-tabs">
            {products.map((product) => (
              <button
                key={product.key}
                type="button"
                className={`showcase-tab ${selectedKey === product.key ? "showcase-tab-active" : ""}`}
                onClick={() => onSelect(product.key)}
              >
                <strong>{product.title}</strong>
                <small>{product.subtitle}</small>
              </button>
            ))}
          </div>
        </>
      )}
      <div className="info-note">
        <strong>How to read the highlighted products</strong>
        <p className="mini">
          `Fit` measures whole-spectrum agreement, `Depth` measures whether the strongest diagnostic absorptions are expressed at the expected strength, and `FD` combines both. If a region is bright in `Fit` but weak in `Depth`, the overall curve looks right but the diagnostic absorptions are not strong enough. If it is bright in `Depth` but weak in `Fit`, local absorptions may match while the broader spectrum does not.
        </p>
      </div>
    </section>
  );
}

function SpectrumChart({ pixel, selectedPixels = [], comparisonPixels = [], compact = false }) {
  const [smoothingWindow, setSmoothingWindow] = useState(1);
  const [spectrumZoom, setSpectrumZoom] = useState(null);
  const [ratioZoom, setRatioZoom] = useState(null);
  const [hoverSpectrum, setHoverSpectrum] = useState(null);
  const [hoverRatio, setHoverRatio] = useState(null);
  const [isDraggingSpectrum, setIsDraggingSpectrum] = useState(false);
  const [isDraggingRatio, setIsDraggingRatio] = useState(false);
  const spectrumDragRef = useRef(null);
  const ratioDragRef = useRef(null);

  useEffect(() => {
    setSpectrumZoom(null);
    setRatioZoom(null);
    setHoverSpectrum(null);
    setHoverRatio(null);
    setIsDraggingSpectrum(false);
    setIsDraggingRatio(false);
    spectrumDragRef.current = null;
    ratioDragRef.current = null;
  }, [pixel?.id, comparisonPixels.length, selectedPixels.length]);

  useEffect(() => {
    const handleMouseUp = () => {
      spectrumDragRef.current = null;
      ratioDragRef.current = null;
      setIsDraggingSpectrum(false);
      setIsDraggingRatio(false);
    };
    window.addEventListener("mouseup", handleMouseUp);
    return () => window.removeEventListener("mouseup", handleMouseUp);
  }, []);

  if (!pixel) {
    return (
      <div className={`panel chart-card ${compact ? "chart-card-compact" : ""}`.trim()}>
        <div className="chart-head">
          <div>
            <h2>Spectrum</h2>
            <p>Click a pixel to dock its spectrum here.</p>
          </div>
          <p>No pixel</p>
        </div>
        <div className="spectrum-empty">
          <p className="mini">
            The clicked pixel spectrum and the winning prototype spectrum will appear here so you can compare shape and
            intensity without scrolling below the map.
          </p>
        </div>
      </div>
    );
  }
  const width = compact ? 440 : 780;
  const height = compact ? 252 : 340;
  const padding = compact ? 46 : 58;
  const allSpectra = (selectedPixels.length ? selectedPixels : [{ ...pixel, color: PIXEL_COLORS[0] }]).map((item) => ({
    ...item,
    smoothedSpectrum: smoothSeries(item.spectrum, smoothingWindow),
  }));
  const smoothedPrototype = smoothSeries(pixel.prototype_preview, smoothingWindow);
  const minX = Math.min(...pixel.wavelengths_nm);
  const maxX = Math.max(...pixel.wavelengths_nm);
  const allY = [...smoothedPrototype, ...allSpectra.flatMap((item) => item.smoothedSpectrum || [])];
  const fullSpectrumDomain = {
    minX,
    maxX,
    minY: Math.min(...allY),
    maxY: Math.max(...allY),
  };
  const spectrumDomain = normalizeDomain(spectrumZoom || fullSpectrumDomain, fullSpectrumDomain);
  const xTicks = axisTicks(spectrumDomain.minX, spectrumDomain.maxX, 6);
  const yTicks = axisTicks(spectrumDomain.minY, spectrumDomain.maxY, 5);
  const plotWidth = width - padding * 2;
  const plotHeight = height - padding * 2;
  const prototypePath = buildPathRange(pixel.wavelengths_nm, smoothedPrototype, width, height, padding, spectrumDomain);
  const ratioPair = allSpectra.length >= 2 ? allSpectra.slice(0, 2) : null;
  const ratioSpectrum = ratioPair
    ? ratioPair[1].smoothedSpectrum.map((value, index) => value / Math.max(Math.abs(ratioPair[0].smoothedSpectrum[index]), 1e-6))
    : null;
  const comparisonSpectra = comparisonPixels.length
    ? comparisonPixels.map((item) => ({ ...item, smoothedSpectrum: smoothSeries(item.spectrum, smoothingWindow) }))
    : [];
  const secondaryRatioPair = comparisonSpectra.length === 2 ? comparisonSpectra : null;
  const smoothedComparisonPair = secondaryRatioPair
    ? secondaryRatioPair.map((item) => ({ ...item }))
    : null;
  const secondaryRatioSpectrum = secondaryRatioPair
    ? smoothedComparisonPair[1].smoothedSpectrum.map((value, index) => value / Math.max(Math.abs(smoothedComparisonPair[0].smoothedSpectrum[index]), 1e-6))
    : null;
  const combinedRatioValues = [ratioSpectrum || [], secondaryRatioSpectrum || []].flat();
  const fullRatioDomain = {
    minX,
    maxX,
    minY: combinedRatioValues.length ? Math.min(...combinedRatioValues) : 0,
    maxY: combinedRatioValues.length ? Math.max(...combinedRatioValues) : 1,
  };
  const currentRatioDomain = normalizeDomain(ratioZoom || fullRatioDomain, fullRatioDomain);
  const ratioYTicks = (ratioSpectrum || secondaryRatioSpectrum) ? axisTicks(currentRatioDomain.minY, currentRatioDomain.maxY, 5) : [];
  const ratioHeight = compact ? 228 : 288;
  const ratioPlotHeight = ratioHeight - padding * 2;
  const clipSpectrumId = `spectrum-clip-${pixel.x}-${pixel.y}-${selectedPixels.length}-${comparisonPixels.length}`;
  const clipRatioId = `ratio-clip-${pixel.x}-${pixel.y}-${selectedPixels.length}-${comparisonPixels.length}`;
  const ratioPath = ratioSpectrum
    ? buildPathRange(ratioPair[0].wavelengths_nm, ratioSpectrum, width, ratioHeight, padding, currentRatioDomain)
    : "";
  const secondaryRatioPath = secondaryRatioSpectrum
    ? buildPathRange(secondaryRatioPair[0].wavelengths_nm, secondaryRatioSpectrum, width, ratioHeight, padding, currentRatioDomain)
    : "";

  const hoverSpectrumIndex = hoverSpectrum != null ? nearestIndexForX(pixel.wavelengths_nm, hoverSpectrum) : null;
  const hoverRatioIndex = hoverRatio != null ? nearestIndexForX(pixel.wavelengths_nm, hoverRatio) : null;
  const hoverSpectrumX = hoverSpectrumIndex != null ? pixel.wavelengths_nm[hoverSpectrumIndex] : null;
  const hoverRatioX = hoverRatioIndex != null ? pixel.wavelengths_nm[hoverRatioIndex] : null;
  const hoverSpectrumPx = hoverSpectrumX != null
    ? padding + ((hoverSpectrumX - spectrumDomain.minX) / Math.max(spectrumDomain.maxX - spectrumDomain.minX, 1e-6)) * plotWidth
    : null;
  const hoverRatioPx = hoverRatioX != null
    ? padding + ((hoverRatioX - currentRatioDomain.minX) / Math.max(currentRatioDomain.maxX - currentRatioDomain.minX, 1e-6)) * plotWidth
    : null;

  const adjustDomain = (domain, fallback, axis, factor) => {
    if (!domain) return domain;
    const next = { ...domain };
    const target = axis === "x"
      ? zoomRange(domain.minX, domain.maxX, factor)
      : zoomRange(domain.minY, domain.maxY, factor);
    if (axis === "x") {
      next.minX = target.min;
      next.maxX = target.max;
    } else {
      next.minY = target.min;
      next.maxY = target.max;
    }
    return normalizeDomain(next, fallback);
  };

  const handleWheelZoom = (event, domain, fallback, setDomain) => {
    event.preventDefault();
    event.stopPropagation();
    const rect = event.currentTarget.getBoundingClientRect();
    const xRatio = (event.clientX - rect.left) / rect.width;
    const yRatio = (event.clientY - rect.top) / rect.height;
    const anchorX = domain.minX + xRatio * (domain.maxX - domain.minX);
    const anchorY = domain.maxY - yRatio * (domain.maxY - domain.minY);
    const factor = event.deltaY < 0 ? 0.88 : 1.14;
    setDomain(zoomDomainAtPoint(domain, fallback, anchorX, anchorY, factor));
  };

  const beginDrag = (event, domain, setDragging, dragRef) => {
    if (event.button !== 0) return;
    event.preventDefault();
    dragRef.current = {
      startX: event.clientX,
      startY: event.clientY,
      domain: { ...domain },
    };
    setDragging(true);
  };

  const updateDrag = (event, fallback, setDomain, dragRef) => {
    if (!dragRef.current) return;
    event.preventDefault();
    const rect = event.currentTarget.getBoundingClientRect();
    const deltaX = event.clientX - dragRef.current.startX;
    const deltaY = event.clientY - dragRef.current.startY;
    const startDomain = dragRef.current.domain;
    const xSpan = startDomain.maxX - startDomain.minX;
    const ySpan = startDomain.maxY - startDomain.minY;
    const dataShiftX = -(deltaX / Math.max(rect.width, 1)) * xSpan;
    const dataShiftY = (deltaY / Math.max(rect.height, 1)) * ySpan;
    setDomain(normalizeDomain({
      minX: startDomain.minX + dataShiftX,
      maxX: startDomain.maxX + dataShiftX,
      minY: startDomain.minY + dataShiftY,
      maxY: startDomain.maxY + dataShiftY,
    }, fallback));
  };

  const endDrag = (setDragging, dragRef) => {
    dragRef.current = null;
    setDragging(false);
  };

  const smoothingLabel = smoothingWindow === 1 ? "Raw" : `Smooth ${smoothingWindow}`;
  return (
    <div className={`panel chart-card ${compact ? "chart-card-compact" : ""}`.trim()}>
      <div className="chart-head">
        <div>
          <h2>Spectrum</h2>
          <p>Active pixel ({pixel.x}, {pixel.y}) {selectedPixels.length > 1 ? `| Comparing ${selectedPixels.length} pixels` : ""}</p>
        </div>
        <p>{pixel.wavelengths_nm.length} bands</p>
      </div>
      <div className="chart-toolbar">
        <div className="chart-toolbar-group">
          <span className="mini chart-toolbar-label">Noise control</span>
          {[1, 5, 9].map((size) => (
            <button
              key={size}
              type="button"
              className={`mini-chip ${smoothingWindow === size ? "mini-chip-active" : ""}`}
              onClick={() => setSmoothingWindow(size)}
            >
              {size === 1 ? "Raw" : `Smooth ${size}`}
            </button>
          ))}
        </div>
        <div className="chart-toolbar-group">
          <span className="mini chart-toolbar-label">Spectrum zoom</span>
          <button type="button" className="mini-chip" onClick={() => setSpectrumZoom((current) => adjustDomain(current || fullSpectrumDomain, fullSpectrumDomain, "x", 0.75))}>X+</button>
          <button type="button" className="mini-chip" onClick={() => setSpectrumZoom((current) => adjustDomain(current || fullSpectrumDomain, fullSpectrumDomain, "x", 1.25))}>X-</button>
          <button type="button" className="mini-chip" onClick={() => setSpectrumZoom((current) => adjustDomain(current || fullSpectrumDomain, fullSpectrumDomain, "y", 0.75))}>Y+</button>
          <button type="button" className="mini-chip" onClick={() => setSpectrumZoom((current) => adjustDomain(current || fullSpectrumDomain, fullSpectrumDomain, "y", 1.25))}>Y-</button>
          <button type="button" className="mini-chip" onClick={() => setSpectrumZoom(null)}>Reset</button>
        </div>
      </div>
      <p className="mini chart-toolbar-note">Current view: {smoothingLabel}. Hover the graph to read wavelength and value. Use the mouse wheel to zoom, drag with the left mouse button to pan, and double-click the chart to reset.</p>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="chart-svg"
        role="img"
        aria-label="Pixel spectrum chart"
        onDoubleClick={() => setSpectrumZoom(null)}
        onWheelCapture={(event) => {
          event.preventDefault();
          event.stopPropagation();
        }}
      >
        <rect x="0" y="0" width={width} height={height} rx="22" className="chart-bg" />
        <defs>
          <clipPath id={clipSpectrumId}>
            <rect x={padding} y={padding} width={plotWidth} height={plotHeight} rx="10" ry="10" />
          </clipPath>
        </defs>
        {xTicks.map((tick) => {
          const x = padding + ((tick - spectrumDomain.minX) / Math.max(spectrumDomain.maxX - spectrumDomain.minX, 1e-6)) * plotWidth;
          return (
            <g key={`x-${tick}`}>
              <line x1={x} y1={padding} x2={x} y2={height - padding} className="chart-grid" />
              <text x={x} y={height - padding + 20} textAnchor="middle" className="chart-tick">
                {tick.toFixed(0)} nm
              </text>
            </g>
          );
        })}
        {yTicks.map((tick) => {
          const y = height - padding - ((tick - spectrumDomain.minY) / Math.max(spectrumDomain.maxY - spectrumDomain.minY, 1e-6)) * plotHeight;
          return (
            <g key={`y-${tick}`}>
              <line x1={padding} y1={y} x2={width - padding} y2={y} className="chart-grid" />
              <text x={padding - 12} y={y + 4} textAnchor="end" className="chart-tick">
                {tick.toFixed(2)}
              </text>
            </g>
          );
        })}
        <line x1={padding} y1={height - padding} x2={width - padding} y2={height - padding} className="chart-axis" />
        <line x1={padding} y1={padding} x2={padding} y2={height - padding} className="chart-axis" />
        <g clipPath={`url(#${clipSpectrumId})`}>
          <path d={prototypePath} className="chart-line chart-line-prototype" />
          {allSpectra.map((item) => (
            <path
              key={item.id || `${item.x}-${item.y}`}
              d={buildPathRange(item.wavelengths_nm, item.smoothedSpectrum, width, height, padding, spectrumDomain)}
              className="chart-line"
              style={{ stroke: item.color || PIXEL_COLORS[0], opacity: item.id === pixel.id ? 1 : 0.78 }}
            />
          ))}
          {hoverSpectrumPx != null ? <line x1={hoverSpectrumPx} y1={padding} x2={hoverSpectrumPx} y2={height - padding} className="chart-cursor" /> : null}
        </g>
        <text x={width / 2} y={height - 12} textAnchor="middle" className="chart-label">
          Wavelength (nm)
        </text>
        <text
          x="18"
          y={height / 2}
          textAnchor="middle"
          transform={`rotate(-90 18 ${height / 2})`}
          className="chart-label"
        >
          Reflectance / Intensity
        </text>
        <rect
          x={padding}
          y={padding}
          width={plotWidth}
          height={plotHeight}
          fill="transparent"
          className={`chart-hitbox ${isDraggingSpectrum ? "chart-hitbox-dragging" : "chart-hitbox-draggable"}`}
          onMouseDown={(event) => beginDrag(event, spectrumDomain, setIsDraggingSpectrum, spectrumDragRef)}
          onMouseMove={(event) => {
            const rect = event.currentTarget.getBoundingClientRect();
            const ratio = (event.clientX - rect.left) / rect.width;
            setHoverSpectrum(spectrumDomain.minX + ratio * (spectrumDomain.maxX - spectrumDomain.minX));
            updateDrag(event, fullSpectrumDomain, setSpectrumZoom, spectrumDragRef);
          }}
          onMouseLeave={() => {
            setHoverSpectrum(null);
            endDrag(setIsDraggingSpectrum, spectrumDragRef);
          }}
          onMouseUp={() => endDrag(setIsDraggingSpectrum, spectrumDragRef)}
          onWheel={(event) => handleWheelZoom(event, spectrumDomain, fullSpectrumDomain, setSpectrumZoom)}
        />
      </svg>
      <div className="chart-legend">
        {allSpectra.map((item, index) => (
          <span key={item.id || `${item.x}-${item.y}`}>
            <i className="legend-chip" style={{ background: item.color || PIXEL_COLORS[index % PIXEL_COLORS.length] }} /> Pixel {index + 1} ({item.x}, {item.y})
          </span>
        ))}
        <span><i className="legend-chip prototype" /> Winning prototype</span>
      </div>
      {hoverSpectrumIndex != null ? (
        <div className="hover-values-card">
          <strong>{hoverSpectrumX.toFixed(2)} nm</strong>
          <span>Prototype {smoothedPrototype[hoverSpectrumIndex].toFixed(4)}</span>
          {allSpectra.map((item, index) => (
            <span key={`hover-spectrum-${item.id || index}`} style={{ color: item.color || PIXEL_COLORS[index % PIXEL_COLORS.length] }}>
              Pixel {index + 1}: {item.smoothedSpectrum[hoverSpectrumIndex].toFixed(4)}
            </span>
          ))}
        </div>
      ) : null}
      <div className="ratio-block">
        <div className="chart-head ratio-head">
          <div>
            <h3>Ratio</h3>
            <p>
              {ratioPair
                ? `Pixel 2 (${ratioPair[1].x}, ${ratioPair[1].y}) / Pixel 1 (${ratioPair[0].x}, ${ratioPair[0].y})`
                : "Select at least two pixels to compute a ratioed spectrum."}
            </p>
          </div>
          {ratioPair ? <p>{ratioPair[0].wavelengths_nm.length} bands</p> : null}
        </div>
        <div className="chart-toolbar">
          <div className="chart-toolbar-group">
            <span className="mini chart-toolbar-label">Ratio zoom</span>
            <button type="button" className="mini-chip" onClick={() => setRatioZoom((current) => adjustDomain(current || fullRatioDomain, fullRatioDomain, "x", 0.75))} disabled={!ratioPair}>X+</button>
            <button type="button" className="mini-chip" onClick={() => setRatioZoom((current) => adjustDomain(current || fullRatioDomain, fullRatioDomain, "x", 1.25))} disabled={!ratioPair}>X-</button>
            <button type="button" className="mini-chip" onClick={() => setRatioZoom((current) => adjustDomain(current || fullRatioDomain, fullRatioDomain, "y", 0.75))} disabled={!ratioPair}>Y+</button>
            <button type="button" className="mini-chip" onClick={() => setRatioZoom((current) => adjustDomain(current || fullRatioDomain, fullRatioDomain, "y", 1.25))} disabled={!ratioPair}>Y-</button>
            <button type="button" className="mini-chip" onClick={() => setRatioZoom(null)} disabled={!ratioPair}>Reset</button>
          </div>
        </div>
        {ratioPair ? (
          <>
            <p className="mini ratio-copy">
              Ratioed view for geoscience interpretation. Values above 1 mean Pixel 2 is stronger than Pixel 1 at that wavelength.
              Values below 1 mean Pixel 2 is weaker than Pixel 1.
            </p>
            <svg
              viewBox={`0 0 ${width} ${ratioHeight}`}
              className="chart-svg"
              role="img"
              aria-label="Ratioed spectrum chart"
              onDoubleClick={() => setRatioZoom(null)}
              onWheelCapture={(event) => {
                event.preventDefault();
                event.stopPropagation();
              }}
            >
              <rect x="0" y="0" width={width} height={ratioHeight} rx="22" className="chart-bg" />
              <defs>
                <clipPath id={clipRatioId}>
                  <rect x={padding} y={padding} width={plotWidth} height={ratioPlotHeight} rx="10" ry="10" />
                </clipPath>
              </defs>
              {xTicks.map((tick) => {
                const x = padding + ((tick - currentRatioDomain.minX) / Math.max(currentRatioDomain.maxX - currentRatioDomain.minX, 1e-6)) * plotWidth;
                return (
                  <g key={`ratio-x-${tick}`}>
                    <line x1={x} y1={padding} x2={x} y2={ratioHeight - padding} className="chart-grid" />
                    <text x={x} y={ratioHeight - padding + 20} textAnchor="middle" className="chart-tick">
                      {tick.toFixed(0)} nm
                    </text>
                  </g>
                );
              })}
              {ratioYTicks.map((tick) => {
                const y = ratioHeight - padding - ((tick - currentRatioDomain.minY) / Math.max(currentRatioDomain.maxY - currentRatioDomain.minY, 1e-6)) * ratioPlotHeight;
                return (
                  <g key={`ratio-y-${tick}`}>
                    <line x1={padding} y1={y} x2={width - padding} y2={y} className="chart-grid" />
                    <text x={padding - 12} y={y + 4} textAnchor="end" className="chart-tick">
                      {tick.toFixed(2)}
                    </text>
                  </g>
                );
              })}
              <line x1={padding} y1={ratioHeight - padding} x2={width - padding} y2={ratioHeight - padding} className="chart-axis" />
              <line x1={padding} y1={padding} x2={padding} y2={ratioHeight - padding} className="chart-axis" />
              <g clipPath={`url(#${clipRatioId})`}>
                <path d={ratioPath} className="chart-line chart-line-ratio" />
                {secondaryRatioPath ? <path d={secondaryRatioPath} className="chart-line chart-line-ratio-compare" /> : null}
                {hoverRatioPx != null ? <line x1={hoverRatioPx} y1={padding} x2={hoverRatioPx} y2={ratioHeight - padding} className="chart-cursor" /> : null}
              </g>
              <text x={width / 2} y={ratioHeight - 12} textAnchor="middle" className="chart-label">
                Wavelength (nm)
              </text>
              <text
                x="18"
                y={ratioHeight / 2}
                textAnchor="middle"
                transform={`rotate(-90 18 ${ratioHeight / 2})`}
                className="chart-label"
              >
                Ratioed signal (Pixel 2 / Pixel 1)
              </text>
              <rect
                x={padding}
                y={padding}
                width={plotWidth}
                height={ratioPlotHeight}
                fill="transparent"
                className={`chart-hitbox ${isDraggingRatio ? "chart-hitbox-dragging" : "chart-hitbox-draggable"}`}
                onMouseDown={(event) => beginDrag(event, currentRatioDomain, setIsDraggingRatio, ratioDragRef)}
                onMouseMove={(event) => {
                  const rect = event.currentTarget.getBoundingClientRect();
                  const ratio = (event.clientX - rect.left) / rect.width;
                  setHoverRatio(currentRatioDomain.minX + ratio * (currentRatioDomain.maxX - currentRatioDomain.minX));
                  updateDrag(event, fullRatioDomain, setRatioZoom, ratioDragRef);
                }}
                onMouseLeave={() => {
                  setHoverRatio(null);
                  endDrag(setIsDraggingRatio, ratioDragRef);
                }}
                onMouseUp={() => endDrag(setIsDraggingRatio, ratioDragRef)}
                onWheel={(event) => handleWheelZoom(event, currentRatioDomain, fullRatioDomain, setRatioZoom)}
              />
            </svg>
            <div className="chart-legend ratio-legend">
              <span><i className="legend-chip ratio-primary" /> Ratio A: Pixel 2 / Pixel 1</span>
              {secondaryRatioPair ? <span><i className="legend-chip ratio-secondary" /> Ratio B: Shift Pixel 2 / Shift Pixel 1</span> : null}
            </div>
            {hoverRatioIndex != null ? (
              <div className="hover-values-card">
                <strong>{hoverRatioX.toFixed(2)} nm</strong>
                <span>Ratio A {ratioSpectrum[hoverRatioIndex].toFixed(4)}</span>
                {secondaryRatioSpectrum ? <span>Ratio B {secondaryRatioSpectrum[hoverRatioIndex].toFixed(4)}</span> : null}
              </div>
            ) : null}
          </>
        ) : (
          <div className="ratio-empty">
            <p className="mini">
              Ctrl + Click at least two pixels on the Quicklook or Classification Map to add a ratio chart under the spectrum panel. The first two Ctrl-selected pixels define Ratio A.
            </p>
          </div>
        )}
        {secondaryRatioPair ? (
          <div className="ratio-empty ratio-compare-copy">
            <p className="mini">
              Shift pair B is active: ({secondaryRatioPair[0].x}, {secondaryRatioPair[0].y}) → ({secondaryRatioPair[1].x}, {secondaryRatioPair[1].y}).
              The violet line is Ratio A and the green line is Ratio B so you can compare two geologic contrast pairs in one place.
            </p>
          </div>
        ) : null}
      </div>
    </div>
  );
}

function SummaryHero({
  result,
  activeDataset,
  activeSceneMeta,
  disabledGroups,
  disabledCases,
  legacyCatalog,
  pixel,
  selectedPixels,
  comparisonPixels,
  filterMode,
  autoApply,
  analysisMode,
  referenceSource,
  forceUnlabelled
}) {
  const [showHeuristicOverlay, setShowHeuristicOverlay] = useState(false);
  const chips = result
    ? (analysisMode === "modern_eval"
      ? [
          ["Accuracy", formatMetric(result.metrics.overall_accuracy)],
          ["F1-Score", formatMetric(result.metrics.weighted_f1)],
          ["Macro F1", formatMetric(result.metrics.macro_f1)],
          ["Runtime", `${result.elapsed_seconds}s`]
        ]
      : [
          ["Mode", "Legacy"],
          ["Prototypes", result.metrics.prototype_count],
          ["Labelled", result.metrics.labelled_pixels.toLocaleString()],
          ...(result.legacy_library_summary
            ? [["Legacy refs", formatInteger(result.legacy_library_summary.active_entry_count)]]
            : []),
          ["Runtime", `${result.elapsed_seconds}s`]
        ])
    : [
        ["Dataset", activeDataset?.display_name || "None"],
        ["Scenes", activeDataset?.scenes.length || 0],
        ["Groups", legacyCatalog?.summary.group_count || 0],
        ["Cases", legacyCatalog?.summary.case_count || 0]
      ];

  return (
    <section className="hero-card">
      <div className="hero-primary">
        <div className="hero-copy">
          <p className="eyebrow">Live spectral interpretation workspace</p>
          <h2>{result ? result.display_name : "Scene analysis dashboard"}</h2>
          <p className="lede">
            Run full-scene analysis, compare class outputs to GT, then inspect one pixel at a time with spectral search,
            rule filtering, feature windows, and mixture components.
          </p>
        </div>
        <div className="hero-meta">
          <div className="hero-chip-grid">
            {chips.map(([label, value]) => (
              <StatChip key={label} label={label} value={value} />
            ))}
          </div>
          <LibraryComparisonCard
            referenceSource={referenceSource}
            activeDataset={activeDataset}
            pixel={pixel}
            result={result}
          />
          {selectedPixels?.length ? (
            <div className="hero-legacy-predictions">
              <div className="section-head">
                <div>
                  <h3>Tetracorder-style interpretation</h3>
                  <p className="mini">
                    Default view emphasizes interpreted legacy title context plus fit/depth/fd. Python heuristic ranking is optional.
                  </p>
                </div>
                <div className="section-head-actions">
                  <span className="count-pill">{selectedPixels.length}</span>
                  <button
                    type="button"
                    className={`ghost-button ${showHeuristicOverlay ? "ghost-button-active" : ""}`.trim()}
                    onClick={() => setShowHeuristicOverlay((value) => !value)}
                  >
                    {showHeuristicOverlay ? "Hide Python heuristic" : "Show Python heuristic"}
                  </button>
                </div>
              </div>
              <p className="mini">
                The cards below are arranged as a Tetracorder-style reading aid: first the interpreted legacy title and its group/case context, then the pixel-level fit/depth/fd diagnostics. The Python heuristic title-rank score is hidden until you explicitly ask for it.
              </p>
              <LegacyStrengthGuide />
              <div className="hero-legacy-grid">
                {selectedPixels.map((item, index) => {
                  const summary = buildLegacyPredictionSummary(item);
                  return (
                    <article
                      key={item.id || `${item.x}-${item.y}`}
                      className="legacy-prediction-card hero-legacy-card"
                      style={{ borderLeft: `6px solid ${item.color || PIXEL_COLORS[index % PIXEL_COLORS.length]}` }}
                    >
                      <div className="metric-row">
                        <span>Pixel {index + 1} ({item.x}, {item.y})</span>
                        <strong>{item.sensor_code || summary.sensorCode || "legacy"}</strong>
                      </div>
                      <p className="mini legacy-prediction-text"><strong>{summary.title}</strong></p>
                      <p className="mini">
                        Group {summary.group} | Case {summary.caseName} | Cluster {summary.cluster}
                      </p>
                      <div className="hero-fit-grid">
                        <span>Fit <strong>{formatScore(item.fit_value ?? 0)}</strong></span>
                        <span>Depth <strong>{formatScore(item.depth_value ?? 0)}</strong></span>
                        <span>FD <strong>{formatScore(item.fd_value ?? 0)}</strong></span>
                      </div>
                      {item.feature_diagnostics?.length ? (
                        <details className="explain-toggle">
                          <summary>Feature-level fit / depth / fd</summary>
                          <p className="mini">
                            These rows show which diagnostic wavelength windows of the winning prototype contributed most strongly. `Fit` is local shape agreement, `Depth` is local absorption-depth agreement, and `FD` is their combined local score.
                          </p>
                          <div className="feature-diagnostic-list">
                            {item.feature_diagnostics.map((feature) => (
                              <div key={`${feature.center_nm}-${feature.reference_depth}`} className="feature-diagnostic-card">
                                <p className="mini">
                                  <strong>{feature.left_nm.toFixed(1)} - {feature.center_nm.toFixed(1)} - {feature.right_nm.toFixed(1)} nm</strong>
                                </p>
                                <p className="mini">
                                  Prototype depth {formatScore(feature.reference_depth)} | Pixel depth {formatScore(feature.observed_depth)}
                                </p>
                                <div className="hero-fit-grid feature-fit-grid">
                                  <span>Fit <strong>{formatScore(feature.local_fit)}</strong></span>
                                  <span>Depth <strong>{formatScore(feature.depth_score)}</strong></span>
                                  <span>FD <strong>{formatScore(feature.local_fd)}</strong></span>
                                </div>
                              </div>
                            ))}
                          </div>
                        </details>
                      ) : null}
                      <p className="mini">
                        Real pixel label {item.gt_class_name || "없음"} | Legacy cluster {item.predicted_class_name} | Internal winning cluster {item.predicted_class_id}
                      </p>
                      {showHeuristicOverlay ? (
                        <details className="explain-toggle" open>
                          <summary>Python heuristic overlay</summary>
                          <p className="mini">
                            This overlay is specific to the current Python port. It is not the original Tetracorder fit score.
                          </p>
                          <p className="mini">
                            Heuristic rank {summary.score !== null ? formatScore(summary.score) : "n/a"}
                          </p>
                          <p className="mini">
                            It ranks historical legacy titles using token overlap, internal-match hints, and inferred group/case agreement after the main pixel interpretation has already been formed.
                          </p>
                        </details>
                      ) : null}
                    </article>
                  );
                })}
              </div>
            </div>
          ) : null}
          <div className="hero-notes">
            <p className="mini">
              Active filters: {disabledGroups.length + disabledCases.length
                ? `${disabledGroups.length} group filters and ${disabledCases.length} case filters applied`
                : "No group or case filters applied"}
            </p>
            <p className="mini">
              Mode: {filterMode === "simple" ? "Simple 4-group / 4-case" : `${legacyCatalog?.summary.group_count || 0} legacy groups / ${legacyCatalog?.summary.case_count || 0} legacy cases`}
            </p>
            <p className="mini">
              Analysis: {analysisMode === "legacy" ? "Legacy-style scene interpretation (default)" : "Modern evaluation with train/test metrics"}
            </p>
            <p className="mini">
              Reference source: {referenceSource === "scene_local_prototype"
                ? "Scene-local prototype library built from labelled support pixels"
                : "Legacy external-convolved library catalog view enabled"}
            </p>
            {(result?.source_name || activeSceneMeta?.source_name) ? (
              <p className="mini">
                Data source: {result?.source_name || activeSceneMeta?.source_name}
                {result?.product_id ? ` | Product ${result.product_id}` : activeSceneMeta?.product_id ? ` | Product ${activeSceneMeta.product_id}` : ""}
              </p>
            ) : null}
            <p className="mini">
              Unlabeled execution: {result?.metrics?.unlabelled_execution || forceUnlabelled
                ? "On. GT is ignored for reference construction and the run follows the legacy external interpretation frame."
                : "Off. Labelled support remains available to the Python engine."}
            </p>
            <p className="mini">
              Auto-apply: {autoApply ? "On. Filter clicks trigger a debounced re-run that reuses RAM-cached datasets and prior matching results when possible." : "Off. Use Run analysis manually."}
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

function MetricsPanel({ result }) {
  if (!result) return null;
  const analysisMode = result.analysis_mode || result.metrics.analysis_mode || "legacy";
  return (
    <CollapsiblePanel title="Metrics" subtitle={`${result.display_name} | ${result.scene_name}`} defaultOpen={true} className="metrics">
      <div className="metric-row">
        <span>Analysis mode</span>
        <strong>{analysisMode === "legacy" ? "Legacy-style" : "Modern evaluation"}</strong>
      </div>
      <div className="metric-row">
        <span>Labelled pixels</span>
        <strong>{result.metrics.labelled_pixels.toLocaleString()}</strong>
      </div>
      <div className="metric-row">
        <span>Annotated classes</span>
        <strong>{result.metrics.annotated_classes}</strong>
      </div>
      <div className="metric-row">
        <span>Prototype pixels</span>
        <strong>{result.metrics.prototype_pixels.toLocaleString()}</strong>
      </div>
      <div className="metric-row">
        <span>Prototype count</span>
        <strong>{result.metrics.prototype_count}</strong>
      </div>
      <div className="metric-row">
        <span>Reference source</span>
        <strong>{result.metrics.reference_source === "legacy_external_convolved" ? "Legacy external" : "Scene-local"}</strong>
      </div>
      <div className="metric-row">
        <span>Unlabeled execution</span>
        <strong>{result.metrics.unlabelled_execution ? "Yes" : "No"}</strong>
      </div>
      <div className="metric-row">
        <span>Shape</span>
        <strong>{result.shape.join(" x ")}</strong>
      </div>
      <div className="metric-row">
        <span>Runtime</span>
        <strong>{result.elapsed_seconds}s</strong>
      </div>
      {analysisMode === "modern_eval" ? (
        <>
          <div className="metric-row">
            <span>Accuracy</span>
            <strong>{formatMetric(result.metrics.overall_accuracy)}</strong>
          </div>
          <div className="metric-row">
            <span>F1-Score</span>
            <strong>{formatMetric(result.metrics.weighted_f1)}</strong>
          </div>
          <div className="metric-row">
            <span>Macro F1</span>
            <strong>{formatMetric(result.metrics.macro_f1)}</strong>
          </div>
          <div className="metric-row">
            <span>Train / Test</span>
            <strong>{result.metrics.train_pixels} / {result.metrics.test_pixels}</strong>
          </div>
          <div className="explanation-block">
            <p className="mini strongish">Modern evaluation pipeline</p>
            <p className="mini">
              This mode computes benchmark metrics per labelled pixel. The backend stratifies the labelled set into
              train and test partitions, builds prototypes from the train split, predicts the scene, and scores only the
              held-out test pixels against ground-truth labels.
            </p>
            <p className="mini">
              Accuracy is exact class agreement. Weighted F1 averages class-wise F1 by class frequency. Macro F1 averages
              class-wise F1 equally, so rare classes are not hidden by dominant ones.
            </p>
          </div>
        </>
      ) : (
        <div className="explanation-block">
          <p className="mini strongish">Legacy-style interpretation mode</p>
          <p className="mini">
            This default mode does not perform a benchmark train/test split. It uses the full labelled scene support to
            assemble the current run's internal prototype/reference set, then produces scene maps and pixel-level
            interpretation outputs in a way that is closer in spirit to the historical library-and-rule workflow.
          </p>
          <p className="mini">
            In this mode, `Train / Test`, Accuracy, and F1 are intentionally hidden because they belong to the optional
            modern evaluation workflow rather than the default legacy-style processing path.
          </p>
        </div>
      )}
    </CollapsiblePanel>
  );
}

function LegacyStrengthGuide() {
  const rows = [
    {
      label: "zero",
      cue: "Confidence, fit, depth, and FD all stay weak",
      meaning: "Almost no usable detection signal."
    },
    {
      label: "none",
      cue: "One value may move a little, but FD stays weak",
      meaning: "A weak candidate that is hard to trust."
    },
    {
      label: "maybe",
      cue: "Fit can look decent while depth or FD remains uneven",
      meaning: "Something is there, but the evidence is still mixed."
    },
    {
      label: "Great",
      cue: "Fit and depth are both reasonably strong, so FD stays bright",
      meaning: "A solid legacy-style candidate."
    },
    {
      label: "WOW",
      cue: "Fit, depth, FD, and local feature windows all line up strongly",
      meaning: "A very strong legacy-style hit."
    }
  ];

  return (
    <details className="legacy-strength-guide" open>
      <summary>Legacy strength guide for the current UI</summary>
      <p className="mini">
        Historical Cuprite tables use quick human labels like <code>zero</code>, <code>none</code>, <code>maybe</code>, <code>Great</code>, and <code>WOW</code>.
        The current Python UI does not reproduce those exact words. Instead, read them through the combination of <code>confidence</code>, <code>fit</code>, <code>depth</code>, and <code>FD</code>.
      </p>
      <p className="mini">
        This is a reading aid, not a strict conversion formula. The legacy labels and the Python metrics are related in spirit, not numerically identical.
      </p>
      <div className="legacy-strength-grid">
        {rows.map((row) => (
          <article key={row.label} className="legacy-strength-item">
            <strong>{row.label}</strong>
            <p className="mini">{row.cue}</p>
            <p className="mini">{row.meaning}</p>
          </article>
        ))}
      </div>
      <p className="mini">
        Practical order: check <code>confidence</code> first, then <code>fit</code>, then <code>depth</code>, then <code>FD</code>, then open the feature-window diagnostics if you need to know which wavelength regions made the candidate survive.
      </p>
    </details>
  );
}

function PixelPanel({ pixel, selectedPixels = [], onSpeak }) {
  if (!pixel) {
    return (
      <section className="panel pixel-placeholder">
        <h2>Pixel Analysis</h2>
        <p className="mini">Click the classification map to open pixel-level GT, prediction, spectrum, library matches, rules, and mixture outputs here.</p>
      </section>
    );
  }

  return (
    <CollapsiblePanel title="Pixel Analysis" subtitle={`Pixel (${pixel.x}, ${pixel.y})`} defaultOpen={true} className="pixel-card">
      <div className="metric-row">
        <span>GT</span>
        <strong>{pixel.gt_class_name || "Unlabelled"}</strong>
      </div>
      <div className="metric-row">
        <span>Prediction</span>
        <strong>{pixel.predicted_class_name}</strong>
      </div>
      <div className="metric-row">
        <span>Confidence</span>
        <strong>{formatMetric(pixel.confidence)}</strong>
      </div>
      {pixel.red_edge_position_nm != null ? (
        <div className="metric-row">
          <span>Red-edge position</span>
          <strong>{pixel.red_edge_position_nm.toFixed(1)} nm</strong>
        </div>
      ) : null}
      {pixel.red_edge_shift_nm != null ? (
        <div className="metric-row">
          <span>Shift to shorter λ</span>
          <strong>{pixel.red_edge_shift_nm.toFixed(2)} nm</strong>
        </div>
      ) : null}
      <p className="mini">
        Pixel ({pixel.x}, {pixel.y}) GT {pixel.gt_class_name || "Unlabelled"} Prediction {pixel.predicted_class_name}
      </p>
      <button type="button" className="secondary-button" onClick={onSpeak}>
        Speak interpretation
      </button>

      <div className="pixel-section">
        <div className="section-head">
          <h3>Top library matches</h3>
          <span className="count-pill">{pixel.top_matches?.length || 0}</span>
        </div>
        <p className="mini">
          Ranked at the exemplar-entry level, not deduplicated by class name. Repeated class names mean multiple stored exemplars from the same class are strong matches.
        </p>
        {pixel.top_matches?.length ? (
          pixel.top_matches.map((match) => (
            <div key={match.entry_id} className="match-card">
              <div className="metric-row">
                <span>#{match.rank} {match.class_name}</span>
                <strong>{formatScore(match.score)}</strong>
              </div>
              <p className="mini">
                Group {match.group_name} | Case {match.case_name}
              </p>
            </div>
          ))
        ) : (
          <p className="mini">No library matches available.</p>
        )}
      </div>

      {pixel.legacy_external_candidates ? (
        <div className="pixel-section">
          <div className="section-head">
            <h3>Legacy external candidates</h3>
            <span className="count-pill">{pixel.legacy_external_candidates.matches?.length || 0}</span>
          </div>
          <p className="mini">
            These are ranked from parsed historical convolved-library list files for the nearest sensor family, then
            refined by inferred group/case and diagnostic-feature cues from the clicked pixel.
          </p>
          <div className="metric-row">
            <span>Sensor family</span>
            <strong>{pixel.legacy_external_candidates.sensor_code}</strong>
          </div>
          <div className="metric-row">
            <span>Inferred group</span>
            <strong>{pixel.legacy_external_candidates.inferred_group}</strong>
          </div>
          <div className="metric-row">
            <span>Inferred case</span>
            <strong>{pixel.legacy_external_candidates.inferred_case}</strong>
          </div>
          {pixel.legacy_external_candidates.matches?.length ? (
            pixel.legacy_external_candidates.matches.map((match, index) => (
              <div key={`${match.sensor_code}-${match.title}-${index}`} className="match-card">
                <div className="metric-row">
                  <span>#{index + 1} {match.title}</span>
                  <strong>{formatScore(match.score)}</strong>
                </div>
                <p className="mini">
                  {match.group_name} | {match.case_name} | {match.band_count} bands | token hits {match.token_hits}
                </p>
              </div>
            ))
          ) : (
            <p className="mini">No legacy external candidates survived the current ranking heuristics.</p>
          )}
          {(pixel.legacy_external_candidates.rationale || []).map((line) => (
            <p key={line} className="mini">{line}</p>
          ))}
        </div>
      ) : null}

      {pixel.mars_ratio_reference_suggestions?.matches?.length ? (
        <div className="pixel-section">
          <div className="section-head">
            <h3>CRISM ratio references</h3>
            <span className="count-pill">{pixel.mars_ratio_reference_suggestions.matches.length}</span>
          </div>
          <p className="mini">
            Suggested MRO CRISM Type Spectra Library references for Mars ratioed interpretation. These are denominator-aware follow-up references, not hard class labels.
          </p>
          {(pixel.mars_ratio_reference_suggestions.rationale || []).map((line) => (
            <p key={line} className="mini">{line}</p>
          ))}
          {pixel.mars_ratio_reference_suggestions.matches.map((match) => (
            <div key={match.slug} className="match-card">
              <div className="metric-row">
                <span>{match.name}</span>
                <strong>{formatScore(match.score)}</strong>
              </div>
              <p className="mini">{match.category}</p>
              <p className="mini">
                The ratioed view uses a local bland denominator from the same observation and detector column.
              </p>
              <p className="mini">
                <a href={match.library_url} target="_blank" rel="noreferrer">Open library</a>
                {" · "}
                <a href={match.label_url} target="_blank" rel="noreferrer">Label</a>
                {" · "}
                <a href={match.data_url} target="_blank" rel="noreferrer">TAB data</a>
              </p>
            </div>
          ))}
        </div>
      ) : null}

      <div className="pixel-section">
        <h3>Rule interpretation</h3>
        <p className="mini">
          Rules filter spectral matches through the currently enabled group/case logic. The feature-window values below are diagnostic strengths for the accepted best match.
        </p>
        {pixel.rule_based_interpretation?.best_rule_match ? (
          <>
            <p className="mini">
              Best accepted match: {pixel.rule_based_interpretation.best_rule_match.class_name}
            </p>
            {pixel.rule_based_interpretation.best_rule_match.rule_checks?.map((check) => (
              <div key={`${check.center_nm}-${check.diagnostic_strength}`} className="metric-row">
                <span>{check.center_nm.toFixed(1)} nm</span>
                <strong>{formatScore(check.diagnostic_strength)}</strong>
              </div>
            ))}
          </>
        ) : (
          <p className="mini">No rule-accepted match after the current group/case filters.</p>
        )}
      </div>

      <div className="pixel-section">
        <h3>Mixture analysis</h3>
        <p className="mini">
          Abundances come from a non-negative least-squares fit against the active reference library. They help explain mixed pixels that are not well summarized by a single hard class.
        </p>
        {pixel.mixture_analysis?.components?.length ? (
          pixel.mixture_analysis.components.map((component) => (
            <div key={component.entry_id} className="metric-row">
              <span>{component.class_name}</span>
              <strong>{formatMetric(component.abundance)}</strong>
            </div>
          ))
        ) : (
          <p className="mini">No non-zero components were selected in the NNLS mixture model.</p>
        )}
        {typeof pixel.mixture_analysis?.residual === "number" ? (
          <p className="mini">Residual error {formatScore(pixel.mixture_analysis.residual)}</p>
        ) : null}
      </div>

      <div className="pixel-section">
        <h3>Feature windows</h3>
        <p className="mini">
          These are the continuum-style diagnostic absorption windows used to explain why the best reference spectrum was favored.
        </p>
        {pixel.feature_windows?.length ? (
          pixel.feature_windows.map((window) => (
            <div key={`${window.center_nm}-${window.reference_depth}`} className="metric-row">
              <span>{window.left_nm.toFixed(1)} - {window.center_nm.toFixed(1)} - {window.right_nm.toFixed(1)} nm</span>
              <strong>{formatScore(window.reference_depth)}</strong>
            </div>
          ))
        ) : (
          <p className="mini">No diagnostic continuum windows were extracted.</p>
        )}
      </div>
    </CollapsiblePanel>
  );
}

function LegacyBreakdownPanel({ selectedPixels = [] }) {
  if (!selectedPixels.length) return null;
  return (
    <CollapsiblePanel
      title="Group / Case Breakdown"
      subtitle="Best surviving match per active legacy group and case for each selected pixel"
      defaultOpen={true}
      className="pixel-card"
    >
      {selectedPixels.map((pixel, pixelIndex) => {
        const groups = (pixel.legacy_group_case_breakdown?.groups || []).filter((item) => !item.disabled);
        const cases = (pixel.legacy_group_case_breakdown?.cases || []).filter((item) => !item.disabled);
        return (
          <div
            key={pixel.id || `${pixel.x}-${pixel.y}`}
            className="pixel-breakdown-card"
            style={{ borderLeft: `6px solid ${pixel.color}` }}
          >
            <div className="section-head">
              <h3>Pixel {pixelIndex + 1} ({pixel.x}, {pixel.y})</h3>
              <span className="count-pill">{groups.length + cases.length}</span>
            </div>
            <p className="mini">
              Disabled groups and cases are omitted here so the list reads as the active legacy interpretation space only.
              Expected group: <strong>{pixel.legacy_group_case_breakdown?.inferred_group || "n/a"}</strong>.
              Expected case: <strong>{pixel.legacy_group_case_breakdown?.inferred_case || "n/a"}</strong>.
            </p>
            <details className="explain-toggle">
              <summary>How these scores are computed</summary>
              {(pixel.legacy_group_case_breakdown?.score_explanation || []).map((line) => (
                <p key={line} className="mini">{line}</p>
              ))}
              <p className="mini"><code>score = token_hits + 1.5 * hint_hits + group_bonus + case_bonus</code></p>
              <p className="mini">
                In other words, this panel is trying to answer: "If this were an unlabeled pixel and I forced it through
                the legacy external interpretation frame, which one external-library material title would rank highest inside each group and case bucket?"
              </p>
            </details>
            <div className="breakdown-columns">
              <div>
                <p className="field-hint">Groups</p>
                <div className="legacy-list">
                  {groups.map((item) => (
                    <article key={`g-${pixel.id}-${item.id}`} className="legacy-item compact-legacy-item">
                      <strong>{item.label}{item.expected ? " · expected group" : ""}</strong>
                      {item.top_match ? (
                        <>
                          <p className="mini">{item.top_match.title}</p>
                          <p className="mini">Score {formatScore(item.top_match.score)}</p>
                          <details className="explain-toggle">
                            <summary>Show score parts</summary>
                            <p className="mini">
                              <code>{formatScore(item.top_match.score)} = {item.top_match.token_hits} + 1.5 * {item.top_match.hint_hits} + {item.top_match.group_bonus} + {item.top_match.case_bonus}</code>
                            </p>
                            <p className="mini">token_hits: keyword overlap between clicked-pixel feature family and legacy material title.</p>
                            <p className="mini">hint_hits: keyword overlap between current top internal scene matches and legacy material title.</p>
                            <p className="mini">group_bonus: +2 when the legacy title falls in the inferred group.</p>
                            <p className="mini">case_bonus: +1 when the legacy title falls in the inferred case.</p>
                          </details>
                          <p className="mini">Matched legacy group {item.top_match.group_name}</p>
                        </>
                      ) : (
                        <details className="explain-toggle">
                          <summary>No scored legacy title for this group</summary>
                          <p className="mini">{item.empty_reason || "No legacy title in the current sensor family mapped into this group."}</p>
                        </details>
                      )}
                    </article>
                  ))}
                </div>
              </div>
              <div>
                <p className="field-hint">Cases</p>
                <div className="legacy-list">
                  {cases.map((item) => (
                    <article key={`c-${pixel.id}-${item.id}`} className="legacy-item compact-legacy-item">
                      <strong>{item.label}{item.expected ? " · expected case" : ""}</strong>
                      {item.top_match ? (
                        <>
                          <p className="mini">{item.top_match.title}</p>
                          <p className="mini">Score {formatScore(item.top_match.score)}</p>
                          <details className="explain-toggle">
                            <summary>Show score parts</summary>
                            <p className="mini">
                              <code>{formatScore(item.top_match.score)} = {item.top_match.token_hits} + 1.5 * {item.top_match.hint_hits} + {item.top_match.group_bonus} + {item.top_match.case_bonus}</code>
                            </p>
                            <p className="mini">token_hits: keyword overlap between clicked-pixel feature family and legacy material title.</p>
                            <p className="mini">hint_hits: keyword overlap between current top internal scene matches and legacy material title.</p>
                            <p className="mini">group_bonus: +2 when the legacy title falls in the inferred group.</p>
                            <p className="mini">case_bonus: +1 when the legacy title falls in the inferred case.</p>
                          </details>
                          <p className="mini">Matched legacy case {item.top_match.case_name}</p>
                        </>
                      ) : (
                        <details className="explain-toggle">
                          <summary>No scored legacy title for this case</summary>
                          <p className="mini">{item.empty_reason || "No legacy title in the current sensor family mapped into this case."}</p>
                        </details>
                      )}
                    </article>
                  ))}
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </CollapsiblePanel>
  );
}

function expandPresetSelections(options, selectedKeys) {
  const values = new Set();
  options.forEach((option) => {
    if (selectedKeys.includes(option.value)) {
      option.members.forEach((item) => values.add(item));
    }
  });
  return Array.from(values);
}

export function App() {
  const [datasets, setDatasets] = useState([]);
  const [capabilities, setCapabilities] = useState([]);
  const [legacyCatalog, setLegacyCatalog] = useState(null);
  const [selectedDataset, setSelectedDataset] = useState("indian_pines");
  const [selectedScene, setSelectedScene] = useState("");
  const [analysisMode, setAnalysisMode] = useState("legacy");
  const [referenceSource, setReferenceSource] = useState("legacy_external_convolved");
  const [forceUnlabelled, setForceUnlabelled] = useState(false);
  const [filterMode, setFilterMode] = useState("legacy");
  const [panelSize, setPanelSize] = useState("comfortable");
  const [selectedGroupFilters, setSelectedGroupFilters] = useState([]);
  const [selectedCaseFilters, setSelectedCaseFilters] = useState([]);
  const [showGroupFilters, setShowGroupFilters] = useState(false);
  const [showCaseFilters, setShowCaseFilters] = useState(false);
  const [autoApply, setAutoApply] = useState(true);
  const [filtersTouched, setFiltersTouched] = useState(false);
  const [result, setResult] = useState(null);
  const [selectedProduct, setSelectedProduct] = useState("confidence");
  const [showCompareMode, setShowCompareMode] = useState(false);
  const [pixel, setPixel] = useState(null);
  const [selectedPoints, setSelectedPoints] = useState([]);
  const [comparisonPoints, setComparisonPoints] = useState([]);
  const [hoveredCoord, setHoveredCoord] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const initialAutoApplySkip = useRef(true);
  const lastAutoApplySignature = useRef("");

  useEffect(() => {
    Promise.all([api("/api/datasets"), api("/api/capabilities"), api("/api/legacy/catalog")])
      .then(([items, featureRows, catalog]) => {
        setDatasets(items);
        setCapabilities(featureRows);
        setLegacyCatalog(catalog);
        if (items.length > 0) {
          setSelectedDataset(items[0].name);
          setSelectedScene(items[0].scenes[0]);
        }
      })
      .catch((err) => setError(err.message));
  }, []);

  const activeDataset = useMemo(
    () => datasets.find((item) => item.name === selectedDataset),
    [datasets, selectedDataset]
  );
  const resolvedScene = useMemo(() => {
    if (!activeDataset) return selectedScene;
    return activeDataset.scenes.includes(selectedScene) ? selectedScene : (activeDataset.scenes[0] || "");
  }, [activeDataset, selectedScene]);
  const resolvedSceneMeta = useMemo(
    () => activeDataset?.scene_details?.[resolvedScene] || null,
    [activeDataset, resolvedScene]
  );

  const handleDatasetChange = (datasetName) => {
    const nextDataset = datasets.find((item) => item.name === datasetName);
    setSelectedDataset(datasetName);
    setSelectedScene(nextDataset?.scenes?.[0] || "");
    setResult(null);
    setPixel(null);
    setSelectedPoints([]);
    setComparisonPoints([]);
    setError("");
  };

  const groupOptions = useMemo(
    () =>
      (legacyCatalog?.groups || []).map((group) => ({
        key: `group-${group.group_id}`,
        value: group.description,
        label: `${group.group_id}. ${group.short_name}`,
        description: group.description
      })),
    [legacyCatalog]
  );

  const caseOptions = useMemo(
    () =>
      (legacyCatalog?.cases || []).map((item) => ({
        key: `case-${item.case_id}`,
        value: item.description,
        label: `${item.case_id}. ${item.short_name}`,
        description: item.directory ? `${item.description} | ${item.directory}` : item.description
      })),
    [legacyCatalog]
  );

  const simpleGroupOptions = useMemo(() => {
    const descriptionById = new Map((legacyCatalog?.groups || []).map((group) => [group.group_id, group.description]));
    return SIMPLE_GROUP_PRESETS.map((preset) => ({
      value: preset.id,
      label: preset.label,
      description: preset.description,
      members: preset.groupIds.map((groupId) => descriptionById.get(groupId)).filter(Boolean)
    })).filter((option) => option.members.length > 0);
  }, [legacyCatalog]);

  const simpleCaseOptions = useMemo(() => {
    const descriptionById = new Map((legacyCatalog?.cases || []).map((item) => [item.case_id, item.description]));
    return SIMPLE_CASE_PRESETS.map((preset) => ({
      value: preset.id,
      label: preset.label,
      description: preset.description,
      members: preset.caseIds.map((caseId) => descriptionById.get(caseId)).filter(Boolean)
    })).filter((option) => option.members.length > 0);
  }, [legacyCatalog]);

  const visibleGroupOptions = filterMode === "simple" ? simpleGroupOptions : groupOptions;
  const visibleCaseOptions = filterMode === "simple" ? simpleCaseOptions : caseOptions;

  const disabledGroups = useMemo(
    () => (filterMode === "simple"
      ? expandPresetSelections(simpleGroupOptions, selectedGroupFilters)
      : selectedGroupFilters),
    [filterMode, simpleGroupOptions, selectedGroupFilters]
  );

  const disabledCases = useMemo(
    () => (filterMode === "simple"
      ? expandPresetSelections(simpleCaseOptions, selectedCaseFilters)
      : selectedCaseFilters),
    [filterMode, simpleCaseOptions, selectedCaseFilters]
  );
  const autoApplySignature = JSON.stringify({
    dataset: selectedDataset,
    scene: resolvedScene,
    analysisMode,
    referenceSource,
    forceUnlabelled,
    mode: filterMode,
    groups: disabledGroups,
    cases: disabledCases
  });

  useEffect(() => {
    if (!activeDataset) return;
    if (!activeDataset.scenes.includes(selectedScene)) {
      setSelectedScene(activeDataset.scenes[0] || "");
    }
  }, [activeDataset, selectedScene]);

  useEffect(() => {
    if (!activeDataset) return;
    if (!activeDataset.has_ground_truth) {
      setAnalysisMode("legacy");
      setReferenceSource("legacy_external_convolved");
      setForceUnlabelled(true);
      setFilterMode("legacy");
    }
  }, [activeDataset]);

  useEffect(() => {
    setSelectedGroupFilters([]);
    setSelectedCaseFilters([]);
  }, [filterMode]);

  useEffect(() => {
    if (referenceSource === "legacy_external_convolved") {
      setForceUnlabelled(true);
    }
  }, [referenceSource]);

  const getMapCoordinates = (event) => {
    if (!result) return null;
    const rect = event.currentTarget.getBoundingClientRect();
    const relativeX = (event.clientX - rect.left) / rect.width;
    const relativeY = (event.clientY - rect.top) / rect.height;
    const x = Math.max(0, Math.min(result.shape[1] - 1, Math.round(relativeX * (result.shape[1] - 1))));
    const y = Math.max(0, Math.min(result.shape[0] - 1, Math.round(relativeY * (result.shape[0] - 1))));
    return { x, y };
  };

  const toggleItem = (current, setter, value) => {
    setter(current.includes(value) ? current.filter((item) => item !== value) : [...current, value]);
  };

  const runAnalysis = async (overrides = {}) => {
    const groups = overrides.disabledGroups ?? disabledGroups;
    const cases = overrides.disabledCases ?? disabledCases;
    const effectiveDatasetName = overrides.datasetName ?? activeDataset?.name ?? selectedDataset;
    const datasetForRun = datasets.find((item) => item.name === effectiveDatasetName) || activeDataset;
    const sceneForRun = overrides.sceneName
      ?? (datasetForRun?.name === activeDataset?.name
        ? resolvedScene
        : (datasetForRun?.scenes?.[0] || ""));
    setLoading(true);
    setError("");
    setPixel(null);
    setSelectedPoints([]);
    setComparisonPoints([]);
    try {
      const payload = await api("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          dataset_name: effectiveDatasetName,
          scene_name: sceneForRun,
          analysis_mode: analysisMode,
          reference_source: referenceSource,
          force_unlabelled: forceUnlabelled,
          disabled_groups: groups,
          disabled_cases: cases
        })
      });
      setResult(payload);
      setSelectedProduct("confidence");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialAutoApplySkip.current) {
      initialAutoApplySkip.current = false;
      return;
    }
    if (!autoApply || !filtersTouched || loading || !selectedDataset || !resolvedScene) return undefined;
    if (lastAutoApplySignature.current === autoApplySignature) return undefined;
    const timer = window.setTimeout(() => {
      lastAutoApplySignature.current = autoApplySignature;
      runAnalysis();
    }, 450);
    return () => window.clearTimeout(timer);
  }, [autoApply, autoApplySignature, filtersTouched, loading, selectedDataset, resolvedScene, disabledGroups, disabledCases, analysisMode]);

  const inspectPixel = async (event) => {
    if (!result) return;
    const coords = getMapCoordinates(event);
    if (!coords) return;
    const { x, y } = coords;
    setError("");
    try {
      const payload = await api(`/api/results/${result.run_id}/pixel?x=${x}&y=${y}`);
      const additive = event.ctrlKey || event.metaKey;
      const ratioCompare = event.shiftKey;
      const targetSetter = ratioCompare ? setComparisonPoints : setSelectedPoints;
      const colorScale = ratioCompare ? RATIO_COMPARE_COLORS : PIXEL_COLORS;
      targetSetter((current) => {
        const color = additive || ratioCompare ? colorScale[current.length % colorScale.length] : colorScale[0];
        const enriched = { ...payload, id: `${x}-${y}-${Date.now()}`, x, y, color };
        let next = additive || ratioCompare ? [...current, enriched] : [enriched];
        const deduped = [];
        const seen = new Set();
        for (const item of next) {
          const key = `${item.x}-${item.y}`;
          if (!seen.has(key)) {
            seen.add(key);
            deduped.push(item);
          } else {
            const idx = deduped.findIndex((existing) => `${existing.x}-${existing.y}` === key);
            deduped[idx] = item;
          }
        }
        const limit = ratioCompare ? 2 : 6;
        const trimmed = ratioCompare ? deduped.slice(-limit) : deduped.slice(0, limit);
        const recolored = trimmed.map((item, index) => ({ ...item, color: colorScale[index % colorScale.length] }));
        setPixel(recolored[recolored.length - 1] || null);
        return recolored;
      });
    } catch (err) {
      setError(err.message);
    }
  };

  const speakInterpretation = () => {
    if (!pixel?.speech_text || !window.speechSynthesis) return;
    const utterance = new SpeechSynthesisUtterance(
      `${pixel.speech_text}. Ground truth ${pixel.gt_class_name || "unlabelled"}. Confidence ${formatMetric(pixel.confidence)}.`
    );
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  };

  const clearPixelSelections = () => {
    setSelectedPoints([]);
    setComparisonPoints([]);
    setPixel(null);
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-brand">
          <p className="eyebrow">Python port of legacy tetracorder concepts</p>
          <h1>py-tetracorder</h1>
        </div>
        <nav className="topbar-nav">
          <a href="http://gnew-office.tplinkdns.com:25023/" target="_blank" rel="noreferrer">Live app</a>
          <a href="https://github.com/khkim1729/py-web-tetracorder.git" target="_blank" rel="noreferrer">Repository</a>
        </nav>
      </header>

      <div className="shell">
        <aside className="sidebar">
          <StatusBanner loading={loading} error={error} result={result} />
          <CollapsiblePanel title="Run Setup" subtitle="Scene selection and one-click execution" defaultOpen={true}>
            <label>Dataset</label>
            <select value={selectedDataset} onChange={(e) => handleDatasetChange(e.target.value)}>
              {datasets.map((item) => (
                <option key={item.name} value={item.name}>
                  {item.display_name}
                </option>
              ))}
            </select>

            <label>Scene</label>
            <select value={resolvedScene} onChange={(e) => setSelectedScene(e.target.value)}>
              {(activeDataset?.scenes || []).map((scene) => (
                <option key={scene} value={scene}>
                  {scene}
                </option>
              ))}
            </select>
            {resolvedSceneMeta?.source_name ? (
              <div className="info-note">
                <strong>{resolvedSceneMeta.source_name}</strong>
                <p className="mini">
                  {resolvedSceneMeta.product_id ? `Product ${resolvedSceneMeta.product_id}. ` : ""}
                  {resolvedSceneMeta.source_note || "External-source Mars scene mirrored locally for py-tetracorder."}
                </p>
                {resolvedSceneMeta.location_label ? (
                  <p className="mini">
                    Approx Mars location: {resolvedSceneMeta.location_label}
                    {resolvedSceneMeta.region_name ? ` | ${resolvedSceneMeta.region_name}` : ""}
                  </p>
                ) : null}
                {resolvedSceneMeta.source_url ? (
                  <p className="mini">
                    <a href={resolvedSceneMeta.source_url} target="_blank" rel="noreferrer">Open source portal</a>
                  </p>
                ) : null}
              </div>
            ) : null}
            <button onClick={runAnalysis} disabled={loading}>
              {loading ? "Running analysis..." : "Run analysis"}
            </button>
          </CollapsiblePanel>
          <DatasetOverview dataset={activeDataset} sceneName={resolvedScene} />
          <MarsSceneAtlas dataset={activeDataset} activeSceneName={resolvedScene} onSelectScene={setSelectedScene} />

          <CollapsiblePanel title="Analysis Controls" subtitle="Processing mode and active filters" defaultOpen={true}>
            <SegmentedToggle
              label="Analysis mode"
              value={analysisMode}
              onChange={(value) => {
                setAnalysisMode(value);
                setFiltersTouched(true);
              }}
              options={[
                {
                  value: "legacy",
                  label: "Legacy default",
                  description: "No train/test split. Closer to historical scene interpretation."
                },
                {
                  value: "modern_eval",
                  label: "Modern evaluation",
                  description: "Adds train/test split and benchmark metrics."
                }
              ]}
            />

            <SegmentedToggle
              label="Filter mode"
              value={filterMode}
              onChange={(value) => {
                setFilterMode(value);
                setFiltersTouched(true);
              }}
              options={[
                {
                  value: "legacy",
                  label: "Legacy",
                  description: "Use the full historical Tetracorder catalog."
                },
                {
                  value: "simple",
                  label: "Simple",
                  description: "Use 4 easy groups and 4 easy cases."
                }
              ]}
            />

            <SegmentedToggle
              label="Reference source"
              value={referenceSource}
              onChange={(value) => {
                setReferenceSource(value);
                setFiltersTouched(true);
              }}
              options={[
                {
                  value: "legacy_external_convolved",
                  label: "Legacy external",
                  description: "Use the historical external-convolved-library interpretation frame."
                },
                {
                  value: "scene_local_prototype",
                  label: "Scene-local",
                  description: "Build the working reference set from labelled scene pixels."
                }
              ]}
            />

            {referenceSource === "legacy_external_convolved" ? (
              <div className="info-note">
                <strong>Legacy external execution</strong>
                <p className="mini">
                  This path tries to mirror the old unlabeled-scene reasoning order: external reference library, sensor
                  convolution family, command/rule load, then pixel interpretation.
                </p>
                <label className="switch-row">
                  <input
                    type="checkbox"
                    checked={forceUnlabelled}
                    onChange={(e) => {
                      setForceUnlabelled(e.target.checked);
                      setFiltersTouched(true);
                    }}
                  />
                  <span>Force unlabeled legacy execution</span>
                </label>
                <p className="mini">
                  When enabled, GT is ignored during reference construction. The backend seeds the scene with
                  unsupervised candidates, then ranks parsed historical external-library entries against each clicked pixel.
                </p>
              </div>
            ) : null}

            <SegmentedToggle
              label="Panel size"
              value={panelSize}
              onChange={setPanelSize}
              options={[
                {
                  value: "compact",
                  label: "Compact",
                  description: "Shrink map and product panels."
                },
                {
                  value: "comfortable",
                  label: "Comfortable",
                  description: "Keep the default larger panels."
                }
              ]}
            />

            <div className="info-note">
              <strong>Fast apply</strong>
              <p className="mini">
                Filter clicks are applied automatically with a short debounce. The backend keeps dataset loads in RAM and
                reuses cached analysis requests when the same dataset, scene, and filter combination is requested again.
              </p>
              <p className="mini">
                `Legacy default` is the standard path now. `Modern evaluation` is the optional improved mode that adds
                train/test metrics for labelled benchmark datasets.
              </p>
              <p className="mini">
                `Scene-local` uses the current Python pixel library assembled from labelled support pixels. `Legacy external`
                switches the UI wording toward the historical convolved-library path and surfaces the parsed catalog,
                instrument-library command inventory, and rule context. With `Force unlabeled legacy execution`, the run
                also ignores GT during reference construction so the default behavior is closer to the legacy external path.
              </p>
              <p className="mini">
                Clicking one pixel also links that marker across Classification, GT Segmentation, Quicklook, Confidence, Fit, Depth, and FD so product comparison behaves more like a synchronized Tetracorder interpretation workspace.
              </p>
              {!activeDataset?.has_ground_truth ? (
                <p className="mini">
                  This dataset has no GT. The UI therefore keeps you on the legacy external + unlabeled path, which is the closer match to the original external-library-first Tetracorder workflow.
                </p>
              ) : null}
              <label className="switch-row">
                <input
                  type="checkbox"
                  checked={autoApply}
                  onChange={(e) => setAutoApply(e.target.checked)}
                />
                <span>Automatically apply filter changes</span>
              </label>
            </div>

            <WorkflowCard referenceSource={referenceSource} forceUnlabelled={forceUnlabelled} />

            <ToggleCard
              title="Disable groups"
              description={filterMode === "simple"
                ? "Easy mode bundles the historical catalog into 4 practical buckets."
                : `Legacy mode exposes ${legacyCatalog?.summary.group_count || 0} historical groups.`}
              open={showGroupFilters}
              onToggle={() => setShowGroupFilters((value) => !value)}
              count={visibleGroupOptions.length}
            >
              <CheckboxGroup
                label="Disable groups"
                helper={filterMode === "simple"
                  ? "Simple mode keeps group control short and easier to understand."
                  : `Disable legacy Tetracorder material groups before analysis. Only groups assigned to active library entries will affect the current run.`}
                options={visibleGroupOptions}
                selected={selectedGroupFilters}
                onToggle={(value) => {
                  setFiltersTouched(true);
                  toggleItem(selectedGroupFilters, setSelectedGroupFilters, value);
                }}
              />
            </ToggleCard>

            <ToggleCard
              title="Disable cases"
              description={filterMode === "simple"
                ? "Easy mode bundles the historical case logic into 4 practical templates."
                : `Legacy mode exposes ${legacyCatalog?.summary.case_count || 0} historical cases.`}
              open={showCaseFilters}
              onToggle={() => setShowCaseFilters((value) => !value)}
              count={visibleCaseOptions.length}
            >
              <CheckboxGroup
                label="Disable cases"
                helper={filterMode === "simple"
                  ? "Simple mode keeps case control short and easier to scan."
                  : "Disable legacy case templates before rule acceptance. Only mapped cases will influence the current scene."}
                options={visibleCaseOptions}
                selected={selectedCaseFilters}
                onToggle={(value) => {
                  setFiltersTouched(true);
                  toggleItem(selectedCaseFilters, setSelectedCaseFilters, value);
                }}
              />
            </ToggleCard>

            <div className="info-note">
              <strong>How to read these controls</strong>
              <p className="mini">
                `Simple` mode is meant for fast browsing. `Legacy` mode is meant for full historical naming. A
                benchmark scene may still activate only a subset of the historical families because the current
                reference library is built from the labelled classes present in the selected dataset.
              </p>
              <p className="mini">
                `Legacy external` is the better explanatory mode for users studying the historical convolved-library
                workflow. It now adds a forced unlabeled path and pixel-level external candidate ranking from parsed
                historical list files, but it is still not a byte-for-byte specpr spectral-vector execution path.
              </p>
            </div>

          </CollapsiblePanel>

          <LegacyCatalogPanel catalog={legacyCatalog} />
          <CapabilityPanel capabilities={capabilities} />
        </aside>

        <main className="workspace">
          <SummaryHero
            result={result}
            activeDataset={activeDataset}
            activeSceneMeta={resolvedSceneMeta}
            disabledGroups={disabledGroups}
            disabledCases={disabledCases}
            legacyCatalog={legacyCatalog}
            pixel={pixel}
            selectedPixels={selectedPoints}
            comparisonPixels={comparisonPoints}
            filterMode={filterMode}
            autoApply={autoApply}
            analysisMode={analysisMode}
            referenceSource={referenceSource}
            forceUnlabelled={forceUnlabelled}
          />

          <div className="workspace-grid">
            <section className="workspace-main">
              {result ? (
                <>
                  <section className="scene-analysis-grid">
                    <InteractiveSceneImage
                      title="Quicklook"
                      description="Click here or in the Classification Map. Both views are synchronized and register the same pixel selection."
                      baseSrc={result.artifacts.quicklook}
                      result={result}
                      selectedPoints={selectedPoints}
                      comparisonPoints={comparisonPoints}
                      hoveredCoord={hoveredCoord}
                      setHoveredCoord={setHoveredCoord}
                      getMapCoordinates={getMapCoordinates}
                      inspectPixel={inspectPixel}
                    />
                    <SpectrumChart pixel={pixel} selectedPixels={selectedPoints} comparisonPixels={comparisonPoints} compact={false} />
                  </section>
                  <section className={`map-card ${panelSize === "compact" ? "map-card-compact" : ""}`.trim()}>
                    <div className="map-head">
                      <div>
                        <h2>Classification Map</h2>
                        <p>Click a pixel to inspect spectra, library matches, rules, abundance, and diagnostic windows.</p>
                      </div>
                      <div className="map-head-side">
                        <p className="mini">
                          Click to inspect one pixel. Ctrl + Click builds the primary spectrum set. Shift + Click builds a second two-pixel ratio pair for side-by-side geologic ratio comparison.
                        </p>
                        <p className="mini map-hover-readout">
                          {hoveredCoord ? `Hover pixel (${hoveredCoord.x}, ${hoveredCoord.y})` : "Hover to read live pixel coordinates."}
                        </p>
                        <button type="button" className="ghost-button" onClick={clearPixelSelections} disabled={!selectedPoints.length && !comparisonPoints.length}>
                          Clear clicked pixels
                        </button>
                      </div>
                    </div>
                    <div className="map-card-body">
                      <div
                        className="map-stack"
                        onClick={inspectPixel}
                        onMouseMove={(event) => setHoveredCoord(getMapCoordinates(event))}
                        onMouseLeave={() => setHoveredCoord(null)}
                      >
                        <img src={result.artifacts.quicklook} alt="Quicklook" className="quicklook" />
                        <img src={result.artifacts.classification} alt="Classification overlay" className="overlay" />
                        {hoveredCoord ? <div className="hover-chip">({hoveredCoord.x}, {hoveredCoord.y})</div> : null}
                        <svg
                          className="marker-layer"
                          viewBox={`0 0 ${result.shape[1]} ${result.shape[0]}`}
                          preserveAspectRatio="none"
                          aria-hidden="true"
                        >
                          {selectedPoints.map((point) => (
                            <rect
                              key={point.id}
                              x={point.x - 0.5}
                              y={point.y - 0.5}
                              width="1"
                              height="1"
                              fill={point.color}
                              stroke={point.color}
                              strokeWidth="0.4"
                            />
                          ))}
                          {comparisonPoints.map((point) => (
                            <rect
                              key={point.id}
                              x={point.x - 0.65}
                              y={point.y - 0.65}
                              width="1.3"
                              height="1.3"
                              fill="none"
                              stroke={point.color}
                              strokeWidth="0.8"
                            />
                          ))}
                        </svg>
                      </div>
                      <ClassificationColorLegend result={result} selectedPoints={selectedPoints} comparisonPoints={comparisonPoints} />
                    </div>
                  </section>
                  <SceneProductShowcase
                    result={result}
                    selectedKey={selectedProduct}
                    onSelect={setSelectedProduct}
                    selectedPoints={selectedPoints}
                    showCompare={showCompareMode}
                    onToggleCompare={setShowCompareMode}
                    sizeMode={panelSize}
                  />
                  <section className={`grid ${panelSize === "compact" ? "grid-compact" : ""}`.trim()}>
                    <MarkerArtifactCard
                      title="GT Segmentation"
                      subtitle={`Annotated pixels ${result.metrics.labelled_pixels.toLocaleString()} | Classes ${result.metrics.annotated_classes}`}
                      description="Ground-truth label mask. These are the labelled pixels used for prototype construction and held-out evaluation."
                      src={result.artifacts.gt_segmentation}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                    <MarkerArtifactCard
                      title="Confidence"
                      description="Confidence is the winning blended similarity score. It combines global spectral-angle agreement and diagnostic absorption-feature agreement."
                      src={result.artifacts.confidence}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                    <MarkerArtifactCard
                      title="Fit"
                      description="Fit is the spectral-angle similarity of each pixel to its winning prototype. High values mean strong global spectral-shape agreement."
                      src={result.artifacts.fit}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                    <MarkerArtifactCard
                      title="Depth"
                      description="Depth measures how well the pixel reproduces the winning prototype's diagnostic absorption-feature depths."
                      src={result.artifacts.depth}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                    <MarkerArtifactCard
                      title="FD"
                      description="FD multiplies fit and depth, highlighting pixels that agree with the winning prototype both globally and in the strongest feature windows."
                      src={result.artifacts.fd}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                    <MarkerArtifactCard
                      title="Red-edge Shift"
                      description="Legacy-inspired vegetation red-edge shift display. Warm colors mean the red-edge moved to shorter wavelength relative to the green-grass reference frame."
                      src={result.artifacts.red_edge_shift}
                      selectedPoints={selectedPoints}
                      shape={result.shape}
                      sizeMode={panelSize}
                    />
                  </section>
                </>
              ) : (
                <section className="empty">
                  <h2>Ready for a scene</h2>
                  <p>Run Indian Pines, Pavia, or HyRank to populate the map, metric, artifact, and pixel-analysis panels.</p>
                </section>
              )}
            </section>

            <aside className="inspector-rail">
              <MetricsPanel result={result} />
              <LegacyBreakdownPanel selectedPixels={selectedPoints} />
              <PixelPanel pixel={pixel} selectedPixels={selectedPoints} onSpeak={speakInterpretation} />
            </aside>
          </div>
        </main>
      </div>
    </div>
  );
}

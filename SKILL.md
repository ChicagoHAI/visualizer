---
name: scientific-figures
description: Fixed style guidelines for creating publication-ready scientific data figures from structured data (starting with JSON) using Matplotlib or Seaborn, with large readable typography, Okabe-Ito colorblind-safe colors, full box frames, grayscale-safe encodings, embedded legends, and dual PDF/PNG export. Use for any data plot or results figure; not for architecture diagrams or AI-generated illustrations.
---

# Scientific Figures

Draw figures from real data using **Matplotlib or Seaborn**, reading structured input data (starting with JSON) so every figure is reproducible, auditable, and easy to regenerate.

The **style rules in this document are fixed** regardless of whether you write custom Matplotlib/Seaborn code or use the optional example renderer in [`scripts/plot_figure.py`](scripts/plot_figure.py). When using Seaborn, configure Matplotlib `rcParams` (or `sns.set_theme(..., rc=...)`) so the final output matches every style rule below — do not let Seaborn defaults override the palette, font sizes, or full 4-sided box frame.

## Core Principles

1. **Plot real data only.** Inspect the input data, units, sample sizes, and uncertainty bounds before plotting. Never invent points, smooth away real variation without stating it, or trace a screenshot as data. If required data are missing, ask before generating a figure.
2. **Keep data and code reproducible.** Always separate the input data (JSON) from the plotting code so anyone can re-render or adjust styling without re-running experiments.
3. **Export both PDF and PNG.** Save every figure as both a **vector PDF** (`.pdf`, with TrueType font embedding: `pdf.fonttype = 42`, `ps.fonttype = 42`) and a **high-resolution PNG** (`.png`, at least `300 dpi`) using tight margins (`bbox_inches="tight"`, `pad_inches=0.08`).
4. **No titles by default.** In most cases (papers, reports, READMEs), omit in-figure titles because the surrounding caption explains the figure. Only add a title when explicitly requested (e.g., a standalone slide); when added, keep it concise and factual — **never use AI-style subtitles**, hype phrases, multi-line kicker decks, or takeaway taglines inside the plot.

## Typography and Sizing

Use a clean **sans-serif** font stack (`Helvetica Neue`, `Helvetica`, `Arial`, `DejaVu Sans`) so figures render consistently across macOS, Linux, and Windows.

Keep fonts large enough to stay legible when scaled down to a single-column paper figure or slide:

| Element | Recommended Size (at ~6.8 × 4.8 in) | Rule |
| --- | --- | --- |
| Axis labels (`xlabel`, `ylabel`) | **17 pt** (16–18 pt) | Always readable, include units explicitly, never clipped |
| Tick labels | **15 pt** (14–15 pt) | Avoid overlapping or rotated clutter |
| Legend text | **15 pt** (14–16 pt) | Visible and similar in size to axis labels |
| In-plot annotations (if needed) | **14 pt** | Use sparingly; never below 13 pt |
| Optional title (only if requested) | **18 pt** | Plain, factual, single line; no subtitle |

Prefer enlarging the figure or reducing visual clutter over shrinking text. Avoid going below **13 pt** at final output size.

## Color System

Use the **Okabe-Ito** high-contrast, colorblind-safe palette by default on a clean white background with dark neutral text (`#111111`) and axes (`#222222`):

| Order | Name | Hex | Role |
| --- | --- | --- | --- |
| 1 | Deep Blue | `#0072B2` | Primary / proposed method |
| 2 | Vermilion | `#D55E00` | Main baseline / comparison |
| 3 | Bluish Green | `#009E73` | Secondary comparison |
| 4 | Reddish Purple | `#CC79A7` | Additional series |
| 5 | Amber / Orange | `#E69F00` | Additional series |
| 6 | Sky Blue | `#56B4E9` | Additional series |
| 7 | Neutral Dark | `#4D4D4D` | Reference / auxiliary line |

- Keep method-to-color assignments consistent across related figures.
- Never rely on color alone: pair colors with line styles, markers, or bar hatches so figures remain readable in grayscale and for color-vision deficiency.
- For confidence intervals or uncertainty bands, use a translucent fill (`alpha ≈ 0.20–0.24`) of the **same color** as its mean/center line, with zero edge stroke on the band.

## Frame, Axes, and Grid

- **Full 4-sided box frame:** Keep all four spines (`top`, `right`, `bottom`, `left`) visible with a crisp stroke (`linewidth = 1.2`, color `#222222`).
- **Subtle gridlines:** Place light dashed gridlines (`linestyle="--"`, `linewidth=0.7`, `alpha=0.35`, color `#999999`) behind the data (`ax.set_axisbelow(True)`). Use horizontal gridlines (`y`) for bar plots and both axes (`both`) for line, log-log, and confidence-interval plots.
- **Readable axes:** Always provide clear `x_label` and `y_label` with units (e.g., `Compute Budget (FLOPs × 10¹⁸)`, `Accuracy (%)`, `Training Steps (thousands)`). For log axes, preserve clean powers-of-10 or explicit tick labels rather than cramped decimal strings.

## Plot-Type Conventions

### Line Plots
- Use thick strokes (`linewidth = 2.6`) and distinct line styles (`-`, `--`, `-.`, `:`).
- **Markers:** When a series has sparse or moderate data points (default `<= 15` points), pair line styles with **large, clearly visible markers** (`markersize = 9.5`, distinct shapes `o`, `s`, `^`, `D`, `v`, white edge `markeredgecolor="white"`, `markeredgewidth=1.0`).
- **Dense curves:** When a series has many data points (`> 15`), automatically omit markers (`marker=None`) so curves stay clean and uncluttered.

### Bar Plots
- Encode series with both color and **hatches** (`///`, `...`, `xxx`, `\\\\`, `+++`, solid) plus dark bar outlines (`edgecolor="#222222"`, `linewidth=1.1`) for grayscale and print legibility.
- Show uncertainty with capped error bars (`capsize=4`, `elinewidth=1.3`, `ecolor="#222222"`).
- Start linear value bars at zero unless a truncated axis is explicitly justified and clearly marked.

### Log-Log Plots
- Set both axes to logarithmic scale (`x_scale="log"`, `y_scale="log"`), show subtle gridlines on both axes, and verify tick labels do not collide.
- Apply the same sparse-vs-dense marker rule and distinct line styles so scaling trends stay easy to compare.

### Confidence Interval Plots
- Plot the central estimate (mean or median) as a clear line (`linewidth = 2.6`) with distinct line styles (and markers when sparse).
- Plot the confidence interval or spread using `fill_between(x, y_low, y_high)` (or `y ± y_err`) in the same series color with `alpha = 0.22` and no outline.
- State what the shaded band represents (e.g., 95% CI, ±1 SD, ±1 SE) in the legend or accompanying figure caption.

## Legends

- **Always visible and readable:** Use a legend font size close to the axis labels (`15 pt` when axis labels are `17 pt`).
- **Placement:** Embed the legend **inside an open corner** of the plot (`loc="best"` or an explicit open corner) with a clean white semi-opaque frame (`facecolor="white"`, `edgecolor="#CCCCCC"`, `framealpha=0.92`).
- **Zero overlap:** Check the rendered image to confirm the legend does not cover any line, marker, bar, error bar, or confidence band. If every interior corner is crowded, add a bit of axis headroom (`y_lim`) or place the legend cleanly above the plot (`loc="lower center"`, `bbox_to_anchor=(0.5, 1.02)`).

## JSON Input Format and Example Implementation

Keep figure data separated from plotting code, starting with structured JSON (see [`schema/figure.schema.json`](schema/figure.schema.json) for a reference schema):

```json
{
  "plot_type": "line",
  "x_label": "Rank (r)",
  "y_label": "Task Score (%)",
  "x_scale": "log2",
  "x_ticks": [1, 2, 4, 8, 16, 32],
  "y_lim": [62, 87],
  "markers": "auto",
  "legend": { "show": true, "loc": "lower right" },
  "series": [
    { "name": "Adapter", "x": [1, 2, 4, 8, 16, 32], "y": [72.1, 75.4, 78.9, 81.2, 83.0, 83.6] }
  ]
}
```

Key fields in the reference schema:
- `plot_type`: `"line"`, `"bar"`, `"loglog"`, or `"confidence_interval"`.
- `x_label`, `y_label`: Required human-readable axis labels with units.
- `title`: Optional (default `null` — omit unless explicitly requested).
- `series`: Array of series objects (`name`, `x`, `y`, plus optional `y_err`, `y_low`, `y_high`, `color`, `linestyle`, `marker`, `hatch`).
- `categories`: Category labels along the x-axis for `bar` plots.
- `markers`: `"auto"` (default: large markers if `len(x) <= marker_threshold`, else none), `true`, or `false`.
- `bar_hatches`: `true` by default for bar plots.
- `legend`: `{ "show": true, "loc": "best", "ncol": 1 }`.

**Reference plotting script (optional, not required):** [`scripts/plot_figure.py`](scripts/plot_figure.py) is an example Matplotlib implementation that renders conforming JSON files to both `.pdf` and `.png`:

```bash
python3 scripts/plot_figure.py path/to/data.json --out path/to/output_stem
```

You are free to write custom **Matplotlib or Seaborn** plotting scripts instead of calling `scripts/plot_figure.py` (especially for custom layouts, multi-panel figures, or statistical plots), provided that your code reads data from structured files (JSON by default) and strictly adheres to all fixed style guidelines in this skill.

## Final Visual Check

Before delivering any figure, open and inspect the rendered PNG at its intended viewing size:
1. All values, error bars, and intervals match the JSON input.
2. Axis labels, tick labels, and legend entries are large, sharp, and unclipped.
3. No title appears unless requested — and if present, there is no AI-style subtitle.
4. The legend does not obscure data points, curves, bars, or CI bands.
5. Series remain distinguishable in grayscale (via line styles, markers, or hatches).
6. Both `.pdf` and `.png` outputs exist and regenerate cleanly from the JSON input.

# Scientific Figures Skill

A general, agent-agnostic skill ([`SKILL.md`](SKILL.md)) with fixed style guidelines and an optional example implementation for generating clean, publication-ready scientific figures from structured JSON data using **Matplotlib or Seaborn**.

> **Note:** The style rules in [`SKILL.md`](SKILL.md) are fixed. The plotting script in [`scripts/plot_figure.py`](scripts/plot_figure.py) is provided as a working **example implementation** (and test harness), not a mandatory wrapper — agents and contributors may write custom Matplotlib or Seaborn code as long as it reads structured data and follows every style rule in `SKILL.md`.

## Design Highlights

- **Readable typography:** Sans-serif font stack (`Helvetica Neue` / `Helvetica` / `Arial` / `DejaVu Sans`), large axis labels (`17 pt`), tick labels (`15 pt`), and legends (`15 pt`).
- **Colorblind- & grayscale-safe:** Okabe-Ito palette paired with distinct line styles, large markers on sparse data (automatically omitted on dense curves), and hatched bars with dark edges.
- **Clean presentation:** Full 4-sided box frame, subtle dashed gridlines behind data, embedded legends in open corners, and **no in-figure titles by default** (never AI-style subtitles).
- **Reproducible outputs:** Reads structured JSON conforming to [`schema/figure.schema.json`](schema/figure.schema.json) and always exports both **vector PDF** (`.pdf`) and **300 DPI PNG** (`.png`).

## Repository Structure

```text
.
├── SKILL.md                          # Guidelines for any coding agent
├── README.md                         # Overview, rendered examples, and PR review workflow
├── schema/
│   └── figure.schema.json            # JSON Schema for figure input data
├── scripts/
│   ├── plot_figure.py                # Example CLI plotter (optional reference: JSON -> PDF + PNG)
│   ├── render_all.py                 # Re-renders all example JSON test cases
│   └── compare_figures.py            # Generates Before/After PR comparison images & Markdown
└── examples/
    ├── data/                         # Example JSON test cases
    └── figures/                      # Rendered PDF + PNG outputs
```

## Example Figures (Test Cases)

Every figure below is generated directly from its JSON file in [`examples/data/`](examples/data/) using [`scripts/plot_figure.py`](scripts/plot_figure.py).

### 1. Line Plot (Sparse — Large Markers + Line Styles)

- Data: [`examples/data/line_plot.json`](examples/data/line_plot.json) | Outputs: [PNG](examples/figures/line_plot.png) · [PDF](examples/figures/line_plot.pdf)

<img src="examples/figures/line_plot.png" alt="Line plot with large markers" width="560" />

### 2. Line Plot (Dense — Auto No Markers)

When a series exceeds `marker_threshold` (default `15` points), `markers: "auto"` omits point markers so curves stay uncluttered.

- Data: [`examples/data/line_plot_dense.json`](examples/data/line_plot_dense.json) | Outputs: [PNG](examples/figures/line_plot_dense.png) · [PDF](examples/figures/line_plot_dense.pdf)

<img src="examples/figures/line_plot_dense.png" alt="Dense line plot without markers" width="560" />

### 3. Bar Plot (Hatched + Error Bars)

- Data: [`examples/data/bar_plot.json`](examples/data/bar_plot.json) | Outputs: [PNG](examples/figures/bar_plot.png) · [PDF](examples/figures/bar_plot.pdf)

<img src="examples/figures/bar_plot.png" alt="Grouped hatched bar plot with error bars" width="560" />

### 4. Log-Log Plot

- Data: [`examples/data/loglog_plot.json`](examples/data/loglog_plot.json) | Outputs: [PNG](examples/figures/loglog_plot.png) · [PDF](examples/figures/loglog_plot.pdf)

<img src="examples/figures/loglog_plot.png" alt="Log-log scaling plot" width="560" />

### 5. Confidence Interval Plot

- Data: [`examples/data/confidence_interval_plot.json`](examples/data/confidence_interval_plot.json) | Outputs: [PNG](examples/figures/confidence_interval_plot.png) · [PDF](examples/figures/confidence_interval_plot.pdf)

<img src="examples/figures/confidence_interval_plot.png" alt="Confidence interval plot with shaded 95% CI bands" width="560" />

## Usage

Render a single JSON file to both `.pdf` and `.png`:

```bash
python3 scripts/plot_figure.py examples/data/line_plot.json --out examples/figures/line_plot
```

Or with [`uv`](https://docs.astral.sh/uv/) (no manual virtualenv setup required):

```bash
uv run --with matplotlib --with numpy python3 scripts/plot_figure.py examples/data/line_plot.json --out examples/figures/line_plot
```

Render all example test cases at once:

```bash
python3 scripts/render_all.py
```

## Contributing & PR Visual Comparisons (for Humans and Coding Agents)

Contributions are welcome — whether improving style rules in [`SKILL.md`](SKILL.md), extending [`schema/figure.schema.json`](schema/figure.schema.json) or [`scripts/plot_figure.py`](scripts/plot_figure.py), or adding new plot-type test cases in [`examples/data/`](examples/data/).

### Rules for Every PR

1. **Keep data, code, and rendered examples in sync.**
   - Add or update JSON test cases in `examples/data/`.
   - Re-render all example figures (`python3 scripts/render_all.py`) and commit both `.png` and `.pdf` outputs in `examples/figures/`.
   - If you add a new plot type or test case, embed its rendered PNG in this `README.md`.
2. **Generate Before/After visual comparisons and post them as a PR comment.**
   - Coding agents opening or updating a PR **must** generate Before/After comparisons for every changed or added figure and post them as a comment on the PR so reviewers can inspect visual diffs directly in GitHub without checking out the branch.

### How to Generate and Post a PR Comparison Comment

1. After committing your updated figures on your PR branch (and pushing to your fork/branch), run:

```bash
python3 scripts/compare_figures.py \
  --base-ref main \
  --after-dir examples/figures \
  --out /tmp/pr_comparisons
```

This creates:
- Side-by-side PNGs (`compare_<figure>.png`) in `/tmp/pr_comparisons/` for local inspection.
- `/tmp/pr_comparisons/pr_comment.md` containing a GitHub-ready side-by-side Markdown table using raw commit URLs (`Before` from `main` vs. `After` from your PR `HEAD`).

2. Post the comparison table as a comment on the PR:

```bash
gh pr comment <PR_NUMBER> --body-file /tmp/pr_comparisons/pr_comment.md
```

*(If running outside GitHub or comparing two local folders, pass `--before-dir` and `--after-dir` to `scripts/compare_figures.py` and attach the generated `compare_*.png` files directly to the PR comment.)*

3. Do **not** commit `/tmp/pr_comparisons/` into the repository.

### Example PR Comment Format

```markdown
## Visual Comparison (Before vs. After)

| Figure | Status | Before (`a1b2c3d`) | After (`e4f5g6h`) |
| --- | --- | --- | --- |
| `line_plot.png` | Changed | ![before](https://raw.githubusercontent.com/OWNER/REPO/BASE_SHA/examples/figures/line_plot.png) | ![after](https://raw.githubusercontent.com/OWNER/REPO/HEAD_SHA/examples/figures/line_plot.png) |
```

#!/usr/bin/env python3
"""Generate side-by-side Before/After PNG comparisons and a PR comment summary.

Supports comparing either:
  1. Two local directories (`--before-dir` and `--after-dir`), or
  2. A git base ref (`--base-ref main`) against the working tree (`--after-dir`).

Outputs:
  - Side-by-side PNG files (`compare_<name>.png`) for local/offline inspection
  - `pr_comment.md` containing a GitHub-ready side-by-side Markdown table
    (using raw.githubusercontent.com URLs when `--repo`, `--base-sha`, and
    `--head-sha` are provided or auto-detected from git)

Example:
  python3 scripts/compare_figures.py --base-ref main --after-dir examples/figures --out pr_comparisons
"""

from __future__ import annotations

import argparse
import io
import re
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np


def _git_output(args: list[str]) -> str | None:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _detect_github_repo() -> str | None:
    url = _git_output(["remote", "get-url", "origin"])
    if not url:
        return None
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    return m.group(1) if m else None


def _load_git_png(base_ref: str, rel_path: str) -> np.ndarray | None:
    result = subprocess.run(
        ["git", "show", f"{base_ref}:{rel_path}"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout:
        return None
    return mpimg.imread(io.BytesIO(result.stdout), format="png")


def _load_local_png(path: Path) -> np.ndarray | None:
    if not path.exists():
        return None
    return mpimg.imread(path)


def _list_git_pngs(base_ref: str, rel_dir: str) -> set[str]:
    out = _git_output(["ls-tree", "--name-only", base_ref, f"{rel_dir}/"])
    if not out:
        return set()
    names = set()
    for line in out.splitlines():
        p = Path(line.strip())
        if p.suffix.lower() == ".png":
            names.add(p.name)
    return names


def _images_identical(img_a: np.ndarray | None, img_b: np.ndarray | None) -> bool:
    if img_a is None or img_b is None:
        return False
    return img_a.shape == img_b.shape and np.array_equal(img_a, img_b)


def _make_side_by_side(
    before_img: np.ndarray | None,
    after_img: np.ndarray | None,
    before_label: str,
    after_label: str,
    out_path: Path,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=180, facecolor="white")
    panels = [
        (axes[0], before_img, before_label, "(No previous figure)"),
        (axes[1], after_img, after_label, "(Removed figure)"),
    ]

    for ax, img, label, empty_text in panels:
        ax.set_facecolor("#F8F9FA" if img is None else "white")
        if img is not None:
            ax.imshow(img)
        else:
            ax.text(
                0.5, 0.5, empty_text,
                ha="center", va="center", fontsize=14, color="#666666",
                transform=ax.transAxes,
            )
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ("top", "right", "bottom", "left"):
            ax.spines[side].set_color("#D0D4DC")
            ax.spines[side].set_linewidth(1.0)
        ax.set_title(label, fontsize=14, fontweight="bold", pad=10, color="#222222")

    fig.tight_layout(w_pad=2.0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Generate Before/After figure comparisons for PR review.")
    parser.add_argument("--before-dir", type=Path, default=None, help="Directory with baseline PNG figures.")
    parser.add_argument("--base-ref", type=str, default=None, help="Git ref (e.g. main) to read baseline PNGs from.")
    parser.add_argument(
        "--after-dir",
        type=Path,
        default=repo_root / "examples" / "figures",
        help="Directory with updated PNG figures.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "pr_comparisons",
        help="Output directory for side-by-side comparison PNGs and pr_comment.md.",
    )
    parser.add_argument("--repo", type=str, default=None, help="GitHub owner/repo (auto-detected if omitted).")
    parser.add_argument("--base-sha", type=str, default=None, help="Base commit SHA for GitHub raw image links.")
    parser.add_argument("--head-sha", type=str, default=None, help="Head commit SHA for GitHub raw image links.")
    parser.add_argument("--include-unchanged", action="store_true", help="Include pixel-identical figures.")
    args = parser.parse_args()

    if args.before_dir is None and args.base_ref is None:
        raise SystemExit("Provide either --before-dir or --base-ref (e.g. --base-ref main).")

    after_pngs = {p.name for p in args.after_dir.glob("*.png")}
    try:
        rel_dir = str(args.after_dir.resolve().relative_to(repo_root))
    except ValueError:
        rel_dir = "examples/figures"

    if args.before_dir is not None:
        before_pngs = {p.name for p in args.before_dir.glob("*.png")}
        before_label = f"Before ({args.before_dir.name})"
    else:
        before_pngs = _list_git_pngs(args.base_ref, rel_dir)
        before_label = f"Before ({args.base_ref})"

    gh_repo = args.repo or _detect_github_repo()
    base_sha = args.base_sha or (_git_output(["rev-parse", args.base_ref]) if args.base_ref else None)
    head_sha = args.head_sha or _git_output(["rev-parse", "HEAD"])
    use_gh_urls = bool(gh_repo and base_sha and head_sha)

    all_names = sorted(before_pngs | after_pngs)
    args.out.mkdir(parents=True, exist_ok=True)

    md_lines = ["## Visual Comparison (Before vs. After)", ""]
    if use_gh_urls:
        md_lines.extend([
            f"| Figure | Status | Before (`{base_sha[:7]}`) | After (`{head_sha[:7]}`) |",
            "| --- | --- | --- | --- |",
        ])
    else:
        md_lines.extend([
            "| Figure | Status | Side-by-Side Comparison |",
            "| --- | --- | --- |",
        ])

    generated = 0
    for name in all_names:
        if args.before_dir is not None:
            before_img = _load_local_png(args.before_dir / name)
        else:
            before_img = _load_git_png(args.base_ref, f"{rel_dir}/{name}")

        after_img = _load_local_png(args.after_dir / name)

        if before_img is None:
            status = "Added"
        elif after_img is None:
            status = "Removed"
        elif _images_identical(before_img, after_img):
            status = "Unchanged"
            if not args.include_unchanged:
                continue
        else:
            status = "Changed"

        comp_name = f"compare_{Path(name).stem}.png"
        comp_path = args.out / comp_name
        _make_side_by_side(before_img, after_img, before_label, "After (PR)", comp_path)

        if use_gh_urls:
            before_cell = (
                f"![before](https://raw.githubusercontent.com/{gh_repo}/{base_sha}/{rel_dir}/{name})"
                if before_img is not None
                else "_(none)_"
            )
            after_cell = (
                f"![after](https://raw.githubusercontent.com/{gh_repo}/{head_sha}/{rel_dir}/{name})"
                if after_img is not None
                else "_(removed)_"
            )
            md_lines.append(f"| `{name}` | {status} | {before_cell} | {after_cell} |")
        else:
            md_lines.append(f"| `{name}` | {status} | `![{name}]({comp_path.name})` |")
        generated += 1

    if generated == 0:
        if use_gh_urls:
            md_lines.append("| *(none)* | Unchanged | All rendered figures match baseline. | — |")
        else:
            md_lines.append("| *(none)* | Unchanged | All rendered figures match baseline. |")

    comment_path = args.out / "pr_comment.md"
    comment_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Generated {generated} comparison image(s) in {args.out}")
    print(f"PR comment template written to {comment_path}")


if __name__ == "__main__":
    main()

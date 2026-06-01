#!/usr/bin/env python3
"""
relion_tracker.py

Examples:
  relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses
  relion_tracker.py Class2D/jobXXX --iters 1 25 --var _rlnChangesOptimalClasses
  relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses _rlnChangesOptimalOffsets
  relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses _rlnChangesOptimalOffsets --overlay

By default, all matching run_itXXX_optimiser.star files are scanned.
"""

from __future__ import annotations

__version__ = "0.1.0"

import argparse
import math
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


SPARKS = "▁▂▃▄▅▆▇█"
MARKERS = ["*", "+", "x", "o", "s", "d", "^", "v", "#", "%", "@", "~"]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="relion_tracker",
        description="Track one or more variables across RELION optimiser STAR files and plot them in the terminal.",
    )
    p.add_argument(
    "--version",
    action="version",
    version=f"%(prog)s {__version__}",
    )
    p.add_argument("jobdir", type=Path, help="Directory containing run_itXXX_optimiser.star files")
    p.add_argument(
        "--iters",
        nargs=2,
        type=int,
        metavar=("START", "END"),
        help="Optional iteration range. If omitted, all iterations are scanned automatically.",
    )
    p.add_argument(
        "--var",
        nargs="+",
        required=True,
        help="One or more STAR variable names, e.g. _rlnChangesOptimalClasses _rlnAveragePmax",
    )
    p.add_argument(
        "--template",
        default="run_it{it:03d}_optimiser.star",
        help="Filename template relative to jobdir (default: run_it{it:03d}_optimiser.star)",
    )
    p.add_argument(
        "--width",
        type=int,
        default=80,
        help="Plot width in characters (default: 80)",
    )
    p.add_argument(
        "--height",
        type=int,
        default=12,
        help="Plot height in characters (default: 12)",
    )
    p.add_argument(
        "--overlay",
        action="store_true",
        help="Overlay all variables on one normalized terminal plot.",
    )
    return p.parse_args()


def read_text(path: Path) -> str:
    return path.read_text(errors="replace")


def extract_numeric(token: str) -> Optional[float]:
    try:
        return float(token)
    except ValueError:
        return None


def parse_star_value(text: str, var: str) -> Optional[float]:
    """
    Try two common STAR patterns:
      1) loop_ table with a header column named var
      2) single line key-value assignment, e.g. '_rlnFoo 1.23'
    Returns the first numeric value found for that variable.
    """
    lines = text.splitlines()

    # Pattern 1: loop_ table
    i = 0
    while i < len(lines):
        if lines[i].strip() != "loop_":
            i += 1
            continue

        i += 1
        headers: List[str] = []
        while i < len(lines):
            s = lines[i].strip()
            if s.startswith("_"):
                headers.append(s.split()[0])
                i += 1
            else:
                break

        if var in headers:
            col = headers.index(var)
            while i < len(lines):
                s = lines[i].strip()
                if not s or s.startswith(("data_", "loop_", "#")):
                    break
                parts = s.split()
                if col < len(parts):
                    val = extract_numeric(parts[col])
                    if val is not None:
                        return val
                i += 1
        else:
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("data_", "loop_")):
                i += 1

    # Pattern 2: direct assignment line
    key_re = re.compile(rf"^\s*{re.escape(var)}\s+([^\s#]+)")
    for line in lines:
        m = key_re.match(line)
        if m:
            return extract_numeric(m.group(1))

    # Fallback: variable and numeric value on same line
    loose_re = re.compile(rf"{re.escape(var)}\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)")
    for line in lines:
        m = loose_re.search(line)
        if m:
            return extract_numeric(m.group(1))

    return None


def sparkline(values: List[float]) -> str:
    if not values:
        return ""

    vmin = min(values)
    vmax = max(values)
    if math.isclose(vmin, vmax):
        return SPARKS[0] * len(values)

    out = []
    for v in values:
        t = (v - vmin) / (vmax - vmin)
        idx = int(round(t * (len(SPARKS) - 1)))
        idx = max(0, min(len(SPARKS) - 1, idx))
        out.append(SPARKS[idx])
    return "".join(out)


def simple_line_plot(xs: List[int], ys: List[float], width: int = 80, height: int = 12) -> str:
    if not xs or not ys or len(xs) != len(ys):
        return "(no data)"

    # Resample to fit width if needed
    if len(xs) > width:
        idxs = [round(i * (len(xs) - 1) / (width - 1)) for i in range(width)]
        xs = [xs[i] for i in idxs]
        ys = [ys[i] for i in idxs]

    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)

    if math.isclose(ymin, ymax):
        return f"{ymin:.6g} " + ("─" * max(1, len(xs)))

    grid = [[" " for _ in range(len(xs))] for _ in range(height)]

    def y_to_row(v: float) -> int:
        t = (v - ymin) / (ymax - ymin)
        row = height - 1 - int(round(t * (height - 1)))
        return max(0, min(height - 1, row))

    pts = [(i, y_to_row(v)) for i, v in enumerate(ys)]

    # Connect points
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        for s in range(steps + 1):
            x = x0 + round(dx * s / steps)
            y = y0 + round(dy * s / steps)
            if 0 <= x < len(xs) and 0 <= y < height:
                grid[y][x] = "•"

    # Mark actual points
    for x, y in pts:
        grid[y][x] = "●"

    lines = []
    for r, row in enumerate(grid):
        if r == 0:
            label = f"{ymax:.4g} ┤"
        elif r == height - 1:
            label = f"{ymin:.4g} ┤"
        else:
            label = "      ┤"
        lines.append(label + "".join(row))

    axis = "      └" + "─" * len(xs)
    lines.append(axis)

    left = f"{xmin}"
    right = f"{xmax}"
    pad = max(0, len(xs) - len(left) - len(right))
    lines.append("       " + left + " " * pad + right)

    return "\n".join(lines)


def overlay_plot(
    series_map: Dict[str, List[Tuple[int, float]]],
    width: int = 80,
    height: int = 12,
) -> str:
    nonempty = {k: v for k, v in series_map.items() if v}
    if not nonempty:
        return "(no data)"

    all_x = sorted({x for pts in nonempty.values() for x, _ in pts})
    xmin, xmax = min(all_x), max(all_x)

    grid = [[" " for _ in range(width)] for _ in range(height)]

    def x_to_col(x: int) -> int:
        if xmax == xmin:
            return 0
        return int(round((x - xmin) / (xmax - xmin) * (width - 1)))

    def normalize_y(v: float, vmin: float, vmax: float) -> float:
        if math.isclose(vmin, vmax):
            return 0.5
        return (v - vmin) / (vmax - vmin)

    for idx, (_, pts) in enumerate(nonempty.items()):
        marker = MARKERS[idx % len(MARKERS)]
        ys = [y for _, y in pts]
        vmin, vmax = min(ys), max(ys)

        scaled = []
        for x, y in pts:
            col = x_to_col(x)
            y01 = normalize_y(y, vmin, vmax)
            row = height - 1 - int(round(y01 * (height - 1)))
            row = max(0, min(height - 1, row))
            scaled.append((col, row))

        if len(scaled) == 1:
            x, y = scaled[0]
            grid[y][x] = marker
            continue

        for (x0, y0), (x1, y1) in zip(scaled[:-1], scaled[1:]):
            dx = x1 - x0
            dy = y1 - y0
            steps = max(abs(dx), abs(dy))
            for s in range(steps + 1):
                x = x0 + round(dx * s / steps)
                y = y0 + round(dy * s / steps)
                if 0 <= x < width and 0 <= y < height:
                    if grid[y][x] == " ":
                        grid[y][x] = marker
                    elif grid[y][x] != marker:
                        grid[y][x] = "+"

        for x, y in scaled:
            if grid[y][x] == " ":
                grid[y][x] = marker
            elif grid[y][x] != marker:
                grid[y][x] = "+"

    lines = []
    lines.append("normalized overlay (each series scaled to 0..1)")
    for r, row in enumerate(grid):
        if r == 0:
            label = "1.0 ┤"
        elif r == height - 1:
            label = "0.0 ┤"
        else:
            label = "    ┤"
        lines.append(label + "".join(row))

    lines.append("    └" + "─" * width)
    lines.append(f"    {xmin}" + " " * max(0, width - len(str(xmin)) - len(str(xmax))) + f"{xmax}")

    lines.append("")
    lines.append("legend:")
    for idx, (var, pts) in enumerate(nonempty.items()):
        marker = MARKERS[idx % len(MARKERS)]
        ys = [y for _, y in pts]
        lines.append(
            f"  {marker} {var}  "
            f"min={min(ys):.6g}  max={max(ys):.6g}  last={pts[-1][1]:.6g}"
        )

    return "\n".join(lines)


def find_iterations(jobdir: Path, template: str) -> List[int]:
    glob_pattern = template.replace("{it:03d}", "*").replace("{it}", "*")
    files = sorted(jobdir.glob(glob_pattern))

    iterations: List[int] = []
    for f in files:
        m = re.search(r"run_it(\d+)_optimiser\.star$", f.name)
        if m:
            iterations.append(int(m.group(1)))

    return sorted(set(iterations))


def collect_series(
    jobdir: Path,
    template: str,
    iterations: List[int],
    vars_: List[str],
) -> Tuple[Dict[str, List[Tuple[int, float]]], Dict[str, List[int]]]:
    series: Dict[str, List[Tuple[int, float]]] = {var: [] for var in vars_}
    missing: Dict[str, List[int]] = {var: [] for var in vars_}

    for it in iterations:
        path = jobdir / template.format(it=it)
        if not path.exists():
            for var in vars_:
                missing[var].append(it)
            continue

        text = read_text(path)
        for var in vars_:
            val = parse_star_value(text, var)
            if val is None:
                missing[var].append(it)
            else:
                series[var].append((it, val))

    return series, missing


def main() -> int:
    args = parse_args()

    if args.iters:
        start, end = args.iters
        if end < start:
            raise SystemExit("--iters END must be >= START")
        iterations = list(range(start, end + 1))
    else:
        iterations = find_iterations(args.jobdir, args.template)
        if not iterations:
            raise SystemExit("No optimiser.star files found.")

    series, missing = collect_series(args.jobdir, args.template, iterations, args.var)

    print(f"jobdir: {args.jobdir}")
    print(f"iterations: {iterations[0]}..{iterations[-1]}  ({len(iterations)} total)")
    print()

    if args.overlay:
        print(overlay_plot(series, width=args.width, height=args.height))
        return 0

    for var in args.var:
        pts = series.get(var, [])
        print(var)
        print(f"files found: {len(pts)} / {len(iterations)}")
        if missing.get(var):
            print(f"missing: {missing[var]}")
        if not pts:
            print("No values found.")
            print()
            continue

        xs = [x for x, _ in pts]
        ys = [y for _, y in pts]

        print(simple_line_plot(xs, ys, width=args.width, height=args.height))
        print()
        print("spark:", sparkline(ys))
        print("last :", f"it {xs[-1]}  {ys[-1]:.6g}")
        print("min  :", f"{min(ys):.6g}")
        print("max  :", f"{max(ys):.6g}")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

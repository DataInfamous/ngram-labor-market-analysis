"""Reproducibly extract Figure 4.5 annual US job posting series from the OECD (2022) PDF.

Source:
    OECD (2022), Skills for the Digital Transition: Assessing Recent Trends Using Big Data,
    OECD Publishing, Paris, https://doi.org/10.1787/38c36777-en
    Figure 4.5 (report p. 49 / PDF p. 51); validation against Annex Table 4.A.4 (report p. 54 / PDF p. 56).

Requirements:
    - poppler-utils (`pdftocairo`)
    - Python 3 + pandas

Usage:
    python3 extract_oecd_fig45_vectors.py /path/to/38c36777-en.pdf output.csv
"""

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import pandas as pd

YEARS = list(range(2012, 2022))

# Exact Annex Table 4.A.4 counts (report p. 54 / PDF p. 56) for validation
EXACT_ANNEX_4A4 = {
    "Data scientist": [1260, 3649, 6644, 14272, 15749, 19936, 30696, 42340, 35123, 50175],
    "Data engineer": [1524, 2137, 3204, 7766, 8019, 10983, 21973, 36888, 37729, 47434],
}

# Figure 4.5 legend order matching the 8 ten-point SVG polylines on PDF page 51
SERIES_NAMES = [
    "Technology consultants",
    "Search engine optimisation specialists",
    "Business intelligence architect / developer",
    "Mobile applications developers",
    "Database architect",
    "Data warehousing specialist",
    "Data scientist",
    "Data engineer",
]


def parse_matrix(path_tag: str) -> list[float]:
    m = re.search(r'transform="matrix\(([^)]+)\)"', path_tag)
    if not m:
        raise ValueError("Missing SVG transform matrix on expected path")
    return [float(v) for v in m.group(1).split(",")]


def extract_figure_4_5(pdf_path: Path) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmpdir:
        svg_path = Path(tmpdir) / "page51.svg"
        subprocess.run(
            ["pdftocairo", "-svg", "-f", "51", "-l", "51", str(pdf_path), str(svg_path)],
            check=True,
        )
        svg = svg_path.read_text(encoding="utf-8")

    paths = re.findall(r"<path[^>]+>", svg)

    # Locate the y-axis tick path (9 horizontal tick segments spanning 0 to 80,000 in steps of 10,000)
    tick_svg_y = None
    for p in paths:
        d_m = re.search(r'd="([^"]+)"', p)
        if not d_m or 'transform="matrix(' not in p:
            continue
        d = d_m.group(1)
        segs = re.findall(
            r"M\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+L\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)",
            d,
        )
        if len(segs) == 9 and all(abs(float(y1) - float(y2)) < 1e-4 and abs(float(x2) - float(x1)) < 5.0 for x1, y1, x2, y2 in segs):
            tr = parse_matrix(p)
            tick_svg_y = [tr[3] * float(y1) + tr[5] for _, y1, _, _ in segs]
            break

    if tick_svg_y is None:
        raise RuntimeError("Could not locate Figure 4.5 y-axis tick marks in SVG")

    y0, y80k = tick_svg_y[0], tick_svg_y[-1]

    # Locate the 8 ten-point polylines with uniform annual x-spacing (~42.84 pt)
    series_paths = []
    for p in paths:
        d_m = re.search(r'd="([^"]+)"', p)
        if not d_m or 'transform="matrix(' not in p:
            continue
        pts = re.findall(r"[ML]\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)", d_m.group(1))
        if len(pts) == 10:
            xs = [float(x) for x, _ in pts]
            diffs = [xs[i + 1] - xs[i] for i in range(9)]
            if all(42.0 < dx < 44.0 for dx in diffs):
                series_paths.append((p, pts))

    if len(series_paths) != len(SERIES_NAMES):
        raise RuntimeError(f"Expected {len(SERIES_NAMES)} series polylines, found {len(series_paths)}")

    out = {"Year": YEARS}
    for name, (p, pts) in zip(SERIES_NAMES, series_paths):
        tr = parse_matrix(p)
        vals = []
        for _, y in pts:
            sy = tr[3] * float(y) + tr[5]
            vals.append(round((y0 - sy) / (y0 - y80k) * 80000.0))
        out[f"{name} (Fig 4.5 Vector)"] = vals
        if name in EXACT_ANNEX_4A4:
            out[f"{name} (Exact 4.A.4 Validation)"] = EXACT_ANNEX_4A4[name]

    return pd.DataFrame(out)


def validate(df: pd.DataFrame) -> None:
    abs_errs, rel_all, rel_13_21 = [], [], []
    for name, exact in EXACT_ANNEX_4A4.items():
        vec = df[f"{name} (Fig 4.5 Vector)"].tolist()
        for yr, v, ex in zip(YEARS, vec, exact):
            diff = v - ex
            pct = abs(diff) / ex * 100.0
            abs_errs.append(diff)
            rel_all.append((pct, name, yr, diff))
            if yr >= 2013:
                rel_13_21.append((pct, name, yr, diff))

    max_all = max(rel_all, key=lambda t: t[0])
    min_all = min(rel_all, key=lambda t: t[0])
    max_13 = max(rel_13_21, key=lambda t: t[0])
    print(f"Absolute error range across 20 validation points: {min(abs_errs):+d} to {max(abs_errs):+d} postings")
    print(f"Relative error (2013-2021): {min_all[0]:.2f}% to {max_13[0]:.2f}% (max: {max_13[1]} {max_13[2]}, {max_13[3]:+d})")
    print(f"Relative error (2012-2021): {min_all[0]:.2f}% to {max_all[0]:.2f}% (max: {max_all[1]} {max_all[2]}, {max_all[3]:+d})")

    bi = df["Business intelligence architect / developer (Fig 4.5 Vector)"].tolist()
    print(f"BI check: 2012={bi[0]:,}, 2019={bi[7]:,} (Table 4.1: 67,000), "
          f"2012-2019 growth={(bi[7]/bi[0]-1)*100:.2f}% (Table 4.1: 178%), "
          f"2021/2012={bi[9]/bi[0]:.3f}x (Footnote 12: 2.6x)")
    if max(abs(e) for e in abs_errs) > 40:
        raise ValueError("Vector values differ from Annex 4.A.4 by more than 40")
    if abs(bi[7] - 67000) > 500 or abs(bi[7] / bi[0] - 2.78) > 0.01:
        raise ValueError("BI series does not match Table 4.1")
    if abs(bi[9] / bi[0] - 2.6) > 0.05:
        raise ValueError("BI series does not match footnote 12")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 extract_oecd_fig45_vectors.py <38c36777-en.pdf> [output.csv]")
    pdf_file = Path(sys.argv[1])
    out_csv = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("oecd_fig45_vector_series.csv")
    df_res = extract_figure_4_5(pdf_file)
    validate(df_res)
    df_res.to_csv(out_csv, index=False)
    print(f"Saved {out_csv}")

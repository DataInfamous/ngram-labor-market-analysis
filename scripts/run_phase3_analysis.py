"""Reproduce Phase 3 aligned dataset, 60 correlation/sensitivity tests, and two sensitivity tables.

Inputs (expected in the same directory or passed via --data-dir):
    - ngram_expanded_clean.csv   (from repo data/ngram_expanded_clean.csv)
    - oecd_us_annex_4a4_exact.csv
    - oecd_fig45_vector_series.csv

Outputs (written to --out-dir):
    - aligned_ngram_oecd_2012_2021.csv
    - comparative_statistical_results.csv
    - baseline_year_sensitivity_2012_2015.csv
    - early_year_exclusion_sensitivity.csv

Usage:
    python3 scripts/run_phase3_analysis.py --ngram-csv data/ngram_expanded_clean.csv \
        --data-dir data --out-dir data
"""

import argparse
import math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

YEARS = list(range(2012, 2022))


def t_cdf_two_tailed(t_val: float, df: int) -> float:
    """Two-tailed Student's t p-value (scipy survival function)."""
    if not np.isfinite(t_val):
        return 0.0
    return float(2 * stats.t.sf(abs(t_val), df))


def corr_with_df(x, y, df_override: int | None = None) -> tuple[float, float, int]:
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    df = (len(x_arr) - 2) if df_override is None else df_override
    r = float(np.corrcoef(x_arr, y_arr)[0, 1])
    if abs(r) >= 1.0 - 1e-15:
        return r, 0.0, df
    t_stat = r * math.sqrt(df / (1.0 - r * r))
    return r, t_cdf_two_tailed(t_stat, df), df


def spearman_with_df(x, y, df_override: int | None = None) -> tuple[float, float, int]:
    return corr_with_df(pd.Series(x).rank(), pd.Series(y).rank(), df_override=df_override)


def load_oecd_series(data_dir: Path) -> tuple[pd.Series, dict[str, pd.Series]]:
    annex = pd.read_csv(data_dir / "oecd_us_annex_4a4_exact.csv").set_index("Occupation")
    fig45 = pd.read_csv(data_dir / "oecd_fig45_vector_series.csv").set_index("Year")

    year_cols = [str(y) for y in YEARS]
    # Verify Annex Table 4.A.4 checksum (20 occupations + Rest of occupations == TOTAL)
    for yc in year_cols:
        col_sum = int(annex.drop(index="TOTAL")[yc].sum())
        total = int(annex.loc["TOTAL", yc])
        if col_sum != total:
            raise ValueError(f"Annex 4.A.4 checksum mismatch in {yc}: {col_sum} != {total}")

    tot_ojp = pd.Series([int(annex.loc["TOTAL", yc]) for yc in year_cols], index=YEARS)
    oecd_series = {
        "bi_architect_dev_fig45_vector": fig45.loc[YEARS, "Business intelligence architect / developer (Fig 4.5 Vector)"].astype(int),
        "data_mining_analyst_exact": pd.Series([int(annex.loc["Data / Data Mining Analyst", yc]) for yc in year_cols], index=YEARS),
        "data_scientist_exact": pd.Series([int(annex.loc["Data Scientist", yc]) for yc in year_cols], index=YEARS),
        "data_engineer_exact": pd.Series([int(annex.loc["Data Engineer", yc]) for yc in year_cols], index=YEARS),
        "computer_scientist_exact": pd.Series([int(annex.loc["Computer Scientist", yc]) for yc in year_cols], index=YEARS),
    }
    return tot_ojp, oecd_series


def build_aligned_dataset(ng: pd.DataFrame, tot_ojp: pd.Series, oecd_series: dict[str, pd.Series]) -> pd.DataFrame:
    aligned = pd.DataFrame(index=YEARS)
    aligned.index.name = "Year"

    for col in ["Business Intelligence", "Data Analytics", "Data Science", "Data Analysis", "Computer Science", "Machine Learning"]:
        slug = col.lower().replace(" ", "_")
        aligned[f"ngram_{slug}_freq"] = ng[col]
        aligned[f"ngram_{slug}_idx2012"] = (ng[col] / ng.loc[2012, col]) * 100.0
        aligned[f"ngram_{slug}_yoy_pct"] = ng[col].pct_change() * 100.0

    aligned["oecd_total_us_ojps_exact"] = tot_ojp

    for slug, s in oecd_series.items():
        shr = (s / tot_ojp) * 100.0
        aligned[f"oecd_{slug}_count"] = s
        aligned[f"oecd_{slug}_idx2012"] = (s / s.loc[2012]) * 100.0
        aligned[f"oecd_{slug}_yoy_pct"] = s.pct_change() * 100.0
        aligned[f"oecd_{slug}_share_pct"] = shr
        aligned[f"oecd_{slug}_share_idx2012"] = (shr / shr.loc[2012]) * 100.0
        aligned[f"oecd_{slug}_share_yoy_pct"] = shr.pct_change() * 100.0

    return aligned


def compute_comparative_stats(ng: pd.DataFrame, tot_ojp: pd.Series, oecd_series: dict[str, pd.Series]) -> pd.DataFrame:
    pairs = [
        ("Business Intelligence", "BI Architect / Developer (Fig 4.5 Vector)", "bi_architect_dev_fig45_vector"),
        ("Data Analytics", "Data / Data Mining Analyst (Exact 4.A.4)", "data_mining_analyst_exact"),
        ("Data Science", "Data Scientist (Exact 4.A.4)", "data_scientist_exact"),
        ("Data Analysis", "Data / Data Mining Analyst (Exact 4.A.4)", "data_mining_analyst_exact"),
        ("Computer Science", "Computer Scientist (Exact 4.A.4)", "computer_scientist_exact"),
    ]

    rows = []

    def add_stat(ng_label, oc_label, test_name, period, n, x, y, df_override=None):
        r, pr, df = corr_with_df(x, y, df_override=df_override)
        rho, prho, _ = spearman_with_df(x, y, df_override=df_override)
        rows.append({
            "Ngram_Term": ng_label,
            "OECD_Occupation": oc_label,
            "Test": test_name,
            "Period": period,
            "n": n,
            "df": df,
            "Pearson_r": round(r, 6),
            "Pearson_p": round(pr, 6),
            "Spearman_rho": round(rho, 6),
            "Spearman_p": round(prho, 6),
        })

    for ng_label, oc_label, slug in pairs:
        x = ng[ng_label]
        y = oecd_series[slug]
        ys = (y / tot_ojp) * 100.0

        add_stat(ng_label, oc_label, "Levels (raw counts)", "2012-2021", 10, x, y)
        add_stat(ng_label, oc_label, "Levels (share of total US OJPs)", "2012-2021", 10, x, ys)
        add_stat(ng_label, oc_label, "YoY % change (raw counts)", "2013-2021", 9, x.pct_change().dropna(), y.pct_change().dropna())
        add_stat(ng_label, oc_label, "YoY % change (share of total US OJPs)", "2013-2021", 9, x.pct_change().dropna(), ys.pct_change().dropna())
        add_stat(ng_label, oc_label, "Delta log (raw counts)", "2013-2021", 9, np.log(x).diff().dropna(), np.log(y).diff().dropna())
        add_stat(ng_label, oc_label, "Delta log (share of total US OJPs)", "2013-2021", 9, np.log(x).diff().dropna(), np.log(ys).diff().dropna())
        add_stat(ng_label, oc_label, "First differences (raw counts)", "2013-2021", 9, x.diff().dropna(), y.diff().dropna())

        t = np.arange(len(x))
        x_det = x.values - np.polyval(np.polyfit(t, x.values, 1), t)
        y_det = y.values - np.polyval(np.polyfit(t, y.values, 1), t)
        # Removing a linear time trend from both series uses 1 extra df (df = n - 3 = 7)
        add_stat(ng_label, oc_label, "Linearly detrended residuals (raw)", "2012-2021", 10, x_det, y_det, df_override=len(x) - 3)

        add_stat(ng_label, oc_label, "Pre-COVID levels (raw counts)", "2012-2019", 8, x.loc[2012:2019], y.loc[2012:2019])
        add_stat(ng_label, oc_label, "Pre-COVID YoY % change (raw counts)", "2013-2019", 7, x.loc[2012:2019].pct_change().dropna(), y.loc[2012:2019].pct_change().dropna())

        xp, yp = x.pct_change().dropna(), y.pct_change().dropna()
        add_stat(ng_label, oc_label, "Lag -1 YoY % (OECD leads Ngram by 1 yr)", "2013-2021", 8, xp.iloc[1:], yp.iloc[:-1])
        add_stat(ng_label, oc_label, "Lag +1 YoY % (Ngram leads OECD by 1 yr)", "2013-2021", 8, xp.iloc[:-1], yp.iloc[1:])

    return pd.DataFrame(rows)


PRIMARY_PAIRS = [
    ("Business Intelligence", "BI Architect / Developer (Fig 4.5 Vector)", "bi_architect_dev_fig45_vector"),
    ("Data Analytics", "Data / Data Mining Analyst (Exact 4.A.4)", "data_mining_analyst_exact"),
    ("Data Science", "Data Scientist (Exact 4.A.4)", "data_scientist_exact"),
]


def compute_baseline_sensitivity(ng, tot_ojp, oecd_series) -> pd.DataFrame:
    """2021 index value using each base year from 2012 to 2015 (base year = 100)."""
    rows = []
    for base in [2012, 2013, 2014, 2015]:
        for ng_label, oc_label, slug in PRIMARY_PAIRS:
            y = oecd_series[slug]
            ys = (y / tot_ojp) * 100.0
            rows.append({
                "Baseline_Year": base,
                "Ngram_Term": ng_label,
                "OECD_Occupation": oc_label,
                "Ngram_2021_Idx": round(float(ng.loc[2021, ng_label] / ng.loc[base, ng_label] * 100.0), 2),
                "OECD_Raw_2021_Idx": round(float(y.loc[2021] / y.loc[base] * 100.0), 2),
                "OECD_Share_2021_Idx": round(float(ys.loc[2021] / ys.loc[base] * 100.0), 2),
            })
    return pd.DataFrame(rows)


def compute_early_year_exclusion(ng, tot_ojp, oecd_series) -> pd.DataFrame:
    """YoY % correlations after dropping the earliest (low-base) annual changes."""
    rows = []
    for ng_label, oc_label, slug in PRIMARY_PAIRS:
        xp = ng[ng_label].pct_change()
        y = oecd_series[slug]
        for measure, series in [("raw counts", y), ("share of total US OJPs", y / tot_ojp)]:
            yp = series.pct_change()
            for first in [2013, 2014, 2015]:
                r, p, df = corr_with_df(xp.loc[first:2021], yp.loc[first:2021])
                rows.append({
                    "Ngram_Term": ng_label,
                    "OECD_Occupation": oc_label,
                    "Measure": f"YoY % change ({measure})",
                    "Period": f"{first}-2021",
                    "n": df + 2,
                    "df": df,
                    "Pearson_r": round(r, 6),
                    "Pearson_p": round(p, 6),
                })
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Phase 3 Ngram vs OECD comparative analysis.")
    parser.add_argument("--ngram-csv", type=Path, required=True, help="Path to data/ngram_expanded_clean.csv")
    parser.add_argument("--data-dir", type=Path, required=True, help="Directory with OECD CSVs")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    ng = pd.read_csv(args.ngram_csv)
    ng = ng[ng["Year"].between(2012, 2021)].set_index("Year")

    tot_ojp, oecd_series = load_oecd_series(args.data_dir)
    aligned = build_aligned_dataset(ng, tot_ojp, oecd_series)
    stats_df = compute_comparative_stats(ng, tot_ojp, oecd_series)

    aligned_path = args.out_dir / "aligned_ngram_oecd_2012_2021.csv"
    stats_path = args.out_dir / "comparative_statistical_results.csv"
    aligned.to_csv(aligned_path)
    stats_df.to_csv(stats_path, index=False)
    compute_baseline_sensitivity(ng, tot_ojp, oecd_series).to_csv(args.out_dir / "baseline_year_sensitivity_2012_2015.csv", index=False)
    compute_early_year_exclusion(ng, tot_ojp, oecd_series).to_csv(args.out_dir / "early_year_exclusion_sensitivity.csv", index=False)

    print(f"Wrote {aligned_path} ({aligned.shape[0]} rows x {aligned.shape[1]} cols)")
    print(f"Wrote {stats_path} ({stats_df.shape[0]} rows x {stats_df.shape[1]} cols)")
    print(f"Wrote baseline and early-year sensitivity tables to {args.out_dir}")


if __name__ == "__main__":
    main()

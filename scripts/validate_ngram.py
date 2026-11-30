"""Rerun Phase 2 from Google Books Ngram and validate published summary."""
from pathlib import Path
import sys
import pandas as pd
import requests

TERMS = [
    "business intelligence", "business analytics", "data analysis",
    "data analytics", "computer science", "data science",
    "statistical analysis", "machine learning"
]
START, END, BASE = 1900, 2022, 2012
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "validation-output"
OUT.mkdir(exist_ok=True)

response = requests.get(
    "https://books.google.com/ngrams/json",
    params={
        "content": ",".join(TERMS),
        "year_start": START,
        "year_end": END,
        "corpus": "en",
        "smoothing": 0,
        "case_insensitive": "true",
    },
    timeout=90,
    headers={"User-Agent": "Mozilla/5.0 (compatible; reproducibility-check/1.0)"},
)
response.raise_for_status()
items = response.json()
series = {item["ngram"]: item["timeseries"] for item in items}
expected_keys = [term + " (All)" for term in TERMS]
missing = [x for x in expected_keys if x not in series]
if missing:
    raise ValueError(f"Missing case-insensitive series: {missing}")
df = pd.DataFrame({"Year": range(START, END + 1)})
for term in TERMS:
    values = series[term + " (All)"]
    if len(values) != len(df):
        raise ValueError(f"Unexpected series length for {term}: {len(values)}")
    df[term.title()] = values
if df.isna().any().any():
    raise ValueError("Live data includes missing values")
df.to_csv(OUT / "ngram_expanded_clean_live.csv", index=False)

values = df.set_index("Year")
baseline = values.loc[BASE]
final = values.loc[END]
if (baseline <= 0).any():
    raise ValueError("Nonpositive baseline prevents growth comparison")
summary = pd.DataFrame({
    "Baseline Frequency": baseline,
    "Final Frequency": final,
    "Growth Multiple": final / baseline,
    "Percentage Change": ((final / baseline) - 1) * 100
})
summary.index.name = "Terminology"
summary = summary.sort_values("Percentage Change", ascending=False)
summary.to_csv(OUT / "ngram_expanded_summary_live.csv")

published = pd.read_csv(ROOT / "data" / "ngram_expanded_summary.csv", index_col="Terminology")
metrics = ["Baseline Frequency", "Final Frequency", "Growth Multiple", "Percentage Change"]
diff = summary[metrics].sort_index() - published[metrics].sort_index()
diff.to_csv(OUT / "differences_live_minus_published.csv")
print("Live Ngram rows:", len(df), "terms:", len(TERMS))
print("Current baseline and 2022 results:")
print(summary.round(6).to_string())
max_absolute = diff.abs().max()
print("Max absolute differences:", max_absolute.to_dict())
# Google may revise its corpus. Report differences; do not silently change published data.
tolerance = 1e-4
scale = published[metrics].sort_index().abs().clip(lower=1e-12)
relative = (diff / scale).abs()
if (relative > tolerance).any().any():
    print("WARNING: Live Google data differ from the committed snapshot. Inspect artifact before updating.", file=sys.stderr)
    sys.exit(2)
print("PASS: Live Google Ngram agrees with published summary within relative tolerance", tolerance)

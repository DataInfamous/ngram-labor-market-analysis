# Data provenance

Google Books Ngram data are retrieved by the notebook; the query parameters and retrieval time are saved alongside the generated CSV. The Phase 2 snapshots are committed here as `ngram_expanded_*.csv`.

### OECD (2022) US Online Job Postings

- Source: OECD (2022), *Skills for the Digital Transition: Assessing Recent Trends Using Big Data*, OECD Publishing, Paris, https://doi.org/10.1787/38c36777-en (underlying vendor: Lightcast).
- PDF extraction date: 2026-12-27 (from `38c36777-en.pdf`).
- Units: Annual count of United States online job postings (2012–2021).
- `oecd_us_annex_4a4_exact.csv`: Verbatim transcription of Annex Table 4.A.4 (report p. 54 / PDF p. 56; all 20 occupations + `Rest of occupations` + `TOTAL`, verified by exact column-sum checksums across all 10 years).
- `oecd_job_postings_published_tables.csv`: Repo-schema extract (`Year,business intelligence,data analytics,data science`) using published tabular values only. Note that `business intelligence` contains a single rounded figure (`67000` for 2019 from Table 4.1, report p. 47) with other years left blank; `data analytics` maps to `Data / Data Mining Analyst` and `data science` maps to `Data Scientist` (both unrounded from Annex Table 4.A.4).
- `oecd_fig45_vector_series.csv`: Annual 2012–2021 series recovered from Figure 4.5's embedded PDF vector geometry (report p. 49 / PDF p. 51) via `scripts/extract_oecd_fig45_vectors.py`. Validated across 20 points (`Data Scientist` and `Data Engineer`) within −9 to +38 postings (0.01%–1.22% for 2013–2021; 0.01%–2.14% including 2012), and checked against Table 4.1 (67,000; +178%) and Chapter 4 Footnote 12 (anchored on report p. 48 / PDF p. 50 to *business intelligence architects / developers*; 2.6× on report p. 60 / PDF p. 62). The other five occupations in Figure 4.5 (`Technology consultants`, `Search engine optimisation specialists`, `Mobile applications developers`, `Database architect`, `Data warehousing specialist`) are not used in Phase 3; their labels rely on Figure 4.5 legend order and Table 4.1 rounded anchors.
- Licensing: OECD (2022) is governed by https://www.oecd.org/termsandconditions (published pre-July 2024). Because underlying figures are OECD calculations based on proprietary Lightcast data, third-party data extracts are not covered by this repository's MIT license.

### Phase 3 outputs

Created by `scripts/run_phase3_analysis.py` and `notebooks/phase3_ngram_vs_oecd_analysis.ipynb`.

- `aligned_ngram_oecd_2012_2021.csv`: Ngram and OECD series side by side, with 2012 indices, yearly changes, and shares of total postings.
- `comparative_statistical_results.csv`: all 60 correlation tests.
- `baseline_year_sensitivity_2012_2015.csv`: 2021 index values using each base year from 2012 to 2015.
- `early_year_exclusion_sensitivity.csv`: yearly-change correlations after dropping the earliest annual changes.

The MIT license covers original project code, not third-party data.

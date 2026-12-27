# Phase 3: Literary Terminology vs. US Occupational Demand (2012–2021)

## 1. Data Provenance and Verification

- Literary corpus: Google Books Ngram Viewer (English corpus, case-insensitive, smoothing = 0), committed in `data/ngram_expanded_clean.csv`. The 2012 and 2022 values were verified against live Google Books Ngram output on 30 November 2026 (`scripts/validate_ngram.py`).
- Labor market data: OECD (2022), Skills for the Digital Transition: Assessing Recent Trends Using Big Data, OECD Publishing, Paris, https://doi.org/10.1787/38c36777-en (published 19 October 2022; underlying vendor: Lightcast proprietary 8-digit occupational taxonomy mapped to US SOC-15; units: annual US online job postings, 2012–2021).
- No companion StatLink / Excel file is published by OECD for 38c36777-en. All figures come directly from the published PDF (38c36777-en.pdf).

### Occupation Mapping and Data Precision

1. Data Science ↔ Data Scientist (`oecd_us_annex_4a4_exact.csv`): Unrounded annual US counts for 2012–2021 from Annex Table 4.A.4 (report p. 54 / PDF p. 56).
2. Data Analytics (and Data Analysis) ↔ Data / Data Mining Analyst (`oecd_us_annex_4a4_exact.csv`): Unrounded annual US counts for 2012–2021 from Annex Table 4.A.4. OECD does not publish an occupation titled "Data Analytics" or "Data Analyst"; Data / Data Mining Analyst is the closest Lightcast occupation in the annex table (and Table 5.4, report p. 70, lists Data Visualization, Data Warehousing, and Business Intelligence Software among its top skills).
3. Business Intelligence ↔ Business intelligence architect / developer (`oecd_job_postings_published_tables.csv` and `oecd_fig45_vector_series.csv`): Not included in Annex Table 4.A.4. Published numbers appear only in Table 4.1 (report p. 47 / PDF p. 49: 2019 = 67,000 rounded, 2012–2019 growth = 178%), Chapter 4 Footnote 12 (report p. 60 / PDF p. 62: 2.6 times relative to 2012 by 2021), and Figure 4.5 (report p. 49 / PDF p. 51).
   - `oecd_job_postings_published_tables.csv` retains only published tabular values (including the rounded 67000 for BI in 2019, with non-2019 BI years left blank).
   - `oecd_fig45_vector_series.csv` recovers the annual 2012–2021 series from Figure 4.5's embedded PDF vector geometry using `extract_oecd_fig45_vectors.py`. Across all 20 validation points (Data Scientist and Data Engineer, 2012–2021), vector-extracted counts match Annex Table 4.A.4 within −9 to +38 postings (±38 postings on an 80,000-unit axis), corresponding to a relative error of 0.01% to 1.22% for 2013–2021 (top end: Data Engineer, 2013: +26 on 2,137) and 0.01% to 2.14% including 2012 (top end: Data Scientist, 2012: +27 on 1,260). The recovered BI series (~24,082 in 2012; ~66,949 in 2019; ~63,547 in 2021) reproduces Table 4.1 (67,000 and +178.00%) and Footnote 12 (2.64×), and `validate()` raises a ValueError if any check fails.
   - The other five occupations plotted in Figure 4.5 (Technology consultants, Search engine optimisation specialists, Mobile applications developers, Database architect, and Data warehousing specialist) are not used in the Phase 3 analysis; their series labels rely on Figure 4.5 legend order.

### Licensing and Redistribution

OECD (2022) was published before 1 July 2024 (© OECD 2022) under https://www.oecd.org/termsandconditions. OECD-owned text and data may be extracted, adapted, and distributed with attribution, but Section 3 of OECD's Terms and Conditions states that users must verify third-party rights before redistributing third-party data. Because every table cites OECD calculations based on Lightcast data, third-party data extracts remain outside this repository's MIT license.

## 2. Denominator Control: Total US Online Job Postings

Total US online job postings in Annex Table 4.A.4 expanded 3.17× (+216.9%) from 14,260,844 (2012) to 45,190,126 (2021). Consequently, evaluating raw posting counts alone conflates occupational demand growth with broader online job-portal adoption. Expressing each occupation as a share of total US online job postings yields a sharper comparison:

| Occupation | 2012 Count | 2021 Count | Raw Growth (2012–2021) | 2012 Share | 2021 Share | Share Change (2012–2021) |
|---|---|---|---|---|---|---|
| Data Scientist (Exact 4.A.4) | 1,260 | 50,175 | +3,882.1% (39.82×) | 0.0088% | 0.1110% | +1,156.7% (12.57×) |
| Data / Data Mining Analyst (Exact 4.A.4) | 33,587 | 93,714 | +179.0% (2.79×) | 0.2355% | 0.2074% | −11.9% (0.88×) |
| BI Architect / Developer (Fig. 4.5 Vector) | ~24,082 | ~63,547 | +163.9% (2.64×) | 0.1689% | 0.1406% | −16.7% (0.83×) |
| Data Engineer (Exact 4.A.4) | 1,524 | 47,434 | +3,012.5% (31.12×) | 0.0107% | 0.1050% | +882.2% (9.82×) |
| Computer Scientist (Exact 4.A.4) | 4,519 | 9,844 | +117.8% (2.18×) | 0.0317% | 0.0218% | −31.3% (0.69×) |
| TOTAL US OJPs (Exact 4.A.4) | 14,260,844 | 45,190,126 | +216.9% (3.17×) | n/a | n/a | n/a |

## 3. Comparative Statistical Results (2012–2021)

All 60 tests in `comparative_statistical_results.csv`, the aligned dataset in `aligned_ngram_oecd_2012_2021.csv` (matching within floating-point precision across software versions), the baseline-year sensitivity table in `baseline_year_sensitivity_2012_2015.csv`, and the early-year exclusion check in `early_year_exclusion_sensitivity.csv` are reproduced by `run_phase3_analysis.py` and phase3_ngram_vs_oecd_analysis.ipynb (two-tailed Student-t p-values via scipy.stats.t.sf; linearly detrended residuals use df = n − 3 = 7 to account for linear time-trend removal).

### Primary Pairs

| Pair | Levels Raw (df = 8) | Levels Share (df = 8) | YoY % Raw (df = 7) | YoY % Share (df = 7) | Delta Log Share (df = 7) | Detrended Raw (df = 7) |
|---|---|---|---|---|---|---|
| Business Intelligence ↔ BI Architect / Developer | r = −0.7915 (p = 0.0064) | r = −0.2324 (p = 0.5181) | r = +0.1225 (p = 0.7536) | r = +0.0432 (p = 0.9121) | r = +0.0219 (p = 0.9554) | r = −0.0051 (p = 0.9897) |
| Data Analytics ↔ Data / Data Mining Analyst | r = +0.9583 (p < 0.0001) | r = +0.0807 (p = 0.8246) | r = +0.1412 (p = 0.7172) | r = +0.2827 (p = 0.4611) | r = +0.2706 (p = 0.4814) | r = +0.6034 (p = 0.0853) |
| Data Science ↔ Data Scientist | r = +0.9705 (p < 0.0001) | r = +0.8583 (p = 0.0015) | r = +0.8686 (p = 0.0024) | r = +0.7946 (p = 0.0105) | r = +0.7971 (p = 0.0101) | r = +0.4918 (p = 0.1788) |

### Secondary Pairs (Phase 2 Terms) and Multiple-Testing Note

- Data Analysis ↔ Data / Data Mining Analyst: Raw levels correlate strongly (r = +0.9502, p < 0.0001), whereas OJP-share levels (r = +0.1032, p = 0.7766) and share YoY % (r = +0.1636, p = 0.6741) do not. However, first differences on raw counts reach r = +0.7158 (p = 0.0301, df = 7) and linearly detrended residuals reach r = +0.6669 (p = 0.0498, df = 7; Spearman ρ = +0.7091, p = 0.0324).
- Computer Science ↔ Computer Scientist: Raw levels (r = +0.4187, p = 0.2285), OJP-share levels (r = +0.4169, p = 0.2306), YoY % changes (r = +0.4296, p = 0.2485), log-returns, and first differences are non-significant. However, linearly detrended residuals reach r = +0.6755 (p = 0.0458, df = 7; Spearman ρ = +0.5636, p = 0.1140).
- Across 60 statistical tests, several borderline p < 0.05 outcomes are expected by chance alone. These secondary results are reported for completeness and transparency rather than treated as headline evidence.

## 4. Key Analytical Conclusions and Sensitivity Checks

1. Declining literary frequency did not indicate declining occupational volume for Business Intelligence. Ngram frequency fell 26.18% (2012–2021) while US BI architect/developer postings rose 2.64× (+178% pre-COVID), yielding a negative raw-level correlation (r = −0.79). Adjusted for total US OJP expansion, BI's posting share dipped 16.7% measured from 2012, and annual changes were unrelated to literary fluctuations (r = +0.04).
2. The strong raw correlation for Data Analytics (r = +0.96) mostly reflects shared growth. It nearly disappears as a share of postings (r = +0.08) and is weak in yearly percentage changes (r = +0.14). The evidence is mixed, though: detrended results still show a relationship by Spearman (ρ = +0.76, p = 0.018), but not by Pearson (r = +0.60, p = 0.085).
3. Data Science has the strongest link of the three, but it is partly driven by fast early growth. Even after normalizing by total US OJPs (r = +0.8583) and converting to YoY % or log-returns (r = +0.79 to +0.87), Data Science tracks Data Scientist postings. Excluding the 2012→2013 low-base jump (2014–2021, n = 8) lowers raw YoY % to r = +0.7082 (p = 0.0493) while OJP-share YoY % remains r = +0.8026 (p = 0.0165); excluding 2012–2014 (2015–2021, n = 7) yields r = +0.6617 (p = 0.1054) raw and r = +0.7445 (p = 0.0549) share. Neither linear first differences (r = +0.2999, p = 0.4329) nor linearly detrended residuals (r = +0.4918, p = 0.1788) reach significance.
4. No pair shows a statistically significant one-year lead or lag. For Data Science, the same-year relationship is the strongest of the three timings.
5. High sensitivity to baseline-year selection (`baseline_year_sensitivity_2012_2015.csv`): Shifting the baseline from 2012 to 2013 cuts the 2021 Data Science Ngram index by 77% (9,960.78 → 2,256.53) and the OECD raw index by 65% (3,982.14 → 1,375.03). It also reverses the sign of the 2021 OJP-share change for both Business Intelligence (83.27 vs. 101.53) and Data Analytics (88.05 vs. 106.62), demonstrating that modest OJP-share gains or declines over this window depend heavily on the starting year:

| Baseline Year | Term | Ngram 2021 Index | OECD Raw 2021 Index | OECD Share 2021 Index |
|---|---|---|---|---|
| 2012 | Business Intelligence | 73.82 | 263.88 | 83.27 |
| 2012 | Data Analytics | 3,962.98 | 279.02 | 88.05 |
| 2012 | Data Science | 9,960.78 | 3,982.14 | 1,256.66 |
| 2013 | Business Intelligence | 76.82 | 250.72 | 101.53 |
| 2013 | Data Analytics | 1,968.17 | 263.28 | 106.62 |
| 2013 | Data Science | 2,256.53 | 1,375.03 | 556.84 |
| 2014 | Business Intelligence | 96.21 | 229.19 | 97.58 |
| 2014 | Data Analytics | 739.50 | 219.71 | 93.54 |
| 2014 | Data Science | 1,169.49 | 755.19 | 321.54 |
| 2015 | Business Intelligence | 81.89 | 175.86 | 81.85 |
| 2015 | Data Analytics | 449.73 | 195.34 | 90.92 |
| 2015 | Data Science | 666.12 | 351.56 | 163.62 |

## 5. Limitations

These results rest on 10 yearly observations per series. Both series trend over time, which can make p-values look stronger than they are. The BI job series was traced from a chart, the job titles are not exact matches for the book terms, and the book data covers all English-language publishing while the postings are US only. Correlation here does not show that one caused the other.

# From Business Intelligence to Data Science

### An Exploratory Analysis of Literary Terminology and Labor Market Demand

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-purple)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DataInfamous/ngram-labor-market-analysis/blob/main/notebooks/ngram_vs_labor_market_analysis.ipynb)

## Project Overview

This project investigates the historical evolution of three prominent terms within the data industry:

- Business Intelligence
- Data Analytics
- Data Science

Using Google Books Ngram data, this exploratory analysis examines changes in terminology frequency between 1950 and 2022. Phase 3 compares those trends with US online job postings from 2012 to 2021.

The broader objective is to determine whether changes in published terminology correspond with changes in labor market demand or primarily reflect shifts in professional naming conventions, technological capabilities, and industry terminology.

## Research Questions

1. How has the prevalence of data-related terminology changed over time?
2. Does declining literary frequency indicate declining occupational relevance?
3. Are emerging terms replacing existing disciplines or representing new capabilities?
4. How closely do literary trends correspond with changes in employer demand?
5. Do correlations remain strong when examining annual changes rather than absolute levels?

## Data Sources

### Google Books Ngram Viewer

- Source: https://books.google.com/ngrams/
- Corpus: English
- Date range: 1950–2022
- Case-insensitive: Enabled
- Smoothing: 0
- Annual observations: 73
- Cleaned dataset dimensions: 73 rows × 4 columns

### OECD Labor Market Data (Phase 3)

- Source: OECD (2022), *Skills for the Digital Transition: Assessing Recent Trends Using Big Data*, https://doi.org/10.1787/38c36777-en
- Units: annual count of US online job postings, 2012–2021
- Underlying vendor: Lightcast

| Book term | Closest OECD occupation | Source in the report |
|---|---|---|
| Data Science | Data Scientist | Annex Table 4.A.4 |
| Data Analytics | Data / Data Mining Analyst | Annex Table 4.A.4 |
| Business Intelligence | Business intelligence architect / developer | Traced from Figure 4.5, checked against Table 4.1 |

The job titles are not exact matches for the book terms. See [data/README.md](data/README.md) for file descriptions, extraction accuracy, and licensing.

## Methodology

### 1. Data Acquisition

Python's `requests` library retrieves historical terminology frequencies from the Google Books Ngram JSON endpoint.

### 2. Data Cleaning

The original response contains multiple capitalization variants. The analysis retains the case-insensitive aggregate series for each term and standardizes column names using Pandas.

### 3. Exploratory Data Analysis

Historical frequencies are visualized using Matplotlib to identify long-term trends, changes in terminology prevalence, and emerging patterns.

### 4. Normalization

To compare relative growth across terms with different starting frequencies, the analysis establishes 2012 as the baseline year.

**Growth Index = (Current Frequency / 2012 Frequency) × 100**

### 5. Comparative Statistical Analysis

Phase 3 aligns Ngram frequencies with job posting data for 2012–2021 and evaluates:

- Pearson and Spearman correlations on raw counts and on each occupation's share of all US online job postings
- Annual percentage changes, log changes, and first differences
- Linearly detrended series, to test for spurious correlations caused by shared trends
- One-year leads and lags
- Sensitivity to the baseline year, the pre-COVID period, and the earliest years

## Preliminary Findings

The completed Ngram analysis produced the following indexed results:

| Terminology | 2012 Index | 2019 Index | 2021 Index | Change 2012–2021 |
|---|---:|---:|---:|---:|
| Business Intelligence | 100 | 62.20 | 73.82 | −26.18% |
| Data Analytics | 100 | 2,670.16 | 3,962.98 | +3,862.98% |
| Data Science | 100 | 6,279.68 | 9,960.78 | +9,860.78% |

The results indicate substantial growth in the relative literary frequency of data analytics and data science, while business intelligence declined relative to its 2012 baseline.

Data science experienced the greatest proportional growth, although its relatively low starting frequency contributes to the magnitude of this increase.

These findings describe changes in published terminology and do not independently establish changes in employment demand.

### Historical Terminology Frequency (1950–2022)

![Historical Frequency of Data Terminology](figures/Historical%20Frequency%20Of%20Data%20Terminology.png)

*Figure 1. Relative frequency of the three terms in the English-language Google Books corpus, without smoothing.*

Business intelligence gained prominence during the 1990s and peaked around 2012. Data analytics and data science subsequently surpassed it during the mid-to-late 2010s. Data analytics has the highest absolute frequency at the end of the observed period.

### Normalized Growth Index (2012–2021)

![Ngram Growth Index](figures/Ngram%20Growth%20Index%20%282012%20%3D100%29.png)

*Figure 2. Each series is normalized to its own 2012 frequency (2012 = 100). The dashed line marks the baseline.*

Data science shows the largest proportional increase despite having a lower absolute frequency than data analytics at the end of the period. The indexed values are relative growth measures, not counts of books or jobs.

## Phase 2 — Expanded terminology analysis (1900–2022)

The expanded analysis compares eight terms across 123 annual observations, with no missing values in the supplied cleaned dataset. It examines overlapping statistical, computing, and business terminology rather than assuming mutually exclusive disciplines.

| Term | 2012–2022 growth multiple |
|---|---:|
| Data Science | 118.05× |
| Data Analytics | 42.33× |
| Machine Learning | 10.59× |
| Business Analytics | 3.01× |
| Data Analysis | 1.65× |
| Statistical Analysis | 1.18× |
| Computer Science | 1.00× |
| Business Intelligence | 0.65× |

Data analysis and statistical analysis grew alongside newer terminology. Computer science remained approximately stable, while business intelligence declined. These patterns are consistent with coexistence and possible disciplinary convergence, but cannot establish occupational substitution or causation. Early occurrences may reflect different meanings or corpus metadata errors; low baselines amplify growth ratios.

[Phase 2 notebook](notebooks/ngram_terminology_evolution_analysis.ipynb) · [Open in Colab](https://colab.research.google.com/github/DataInfamous/ngram-labor-market-analysis/blob/main/notebooks/ngram_terminology_evolution_analysis.ipynb)

### Findings by conceptual group

- **Data terminology:** Data analysis increased 65.4%, alongside data analytics and data science. In 2022, data analysis remained more frequent (6.889 occurrences per million n-grams) than data analytics (2.668) or data science (2.284).
- **Computing:** Computer science changed by −0.3%, while machine learning grew 10.59-fold and reached 18.279 occurrences per million n-grams in 2022.
- **Business:** Business intelligence declined 34.9%, while business analytics grew 3.01-fold. This is compatible with changing terminology but does not demonstrate replacement.
- **Statistical foundations:** Statistical analysis grew 17.7%, indicating continued use alongside newer labels.

These are stratified comparisons of overlapping terms, not a mathematical disaggregation into mutually exclusive categories. The growth ratios were recalculated from the supplied 123-row CSV; no missing values were found.

The expanded notebook generates nine charts and four CSVs in its working directory, and optionally downloads a ZIP in Colab. The committed notebook is a source-only version with saved outputs removed and a portable archive step. The [statistical summary CSV](data/ngram_expanded_summary.csv) is available, including baseline and final frequencies, growth multiples, and percentage changes. All **nine expanded PNGs are committed** in [figures/](figures/). The [full cleaned time series](data/ngram_expanded_clean.csv) is also committed.

### Expanded visualizations

![Terminology comparison](figures/terminology_evolution.png)

*Absolute relative frequency of data analysis, data analytics, and data science, 1900–2022.*

![Terminology growth indexed to 2012](figures/terminology_evolution_indexed_2012.png)

*Proportional growth in the three terminology series, each normalized to its 2012 baseline. Large percentage increases partly reflect very small starting frequencies.*

![Computing terminology](figures/computing_evolution.png)

*Computer science, machine learning, and data science in the same corpus. Term frequencies cannot be interpreted directly as workforce counts.*

### Independent verification

The [validation script](scripts/validate_ngram.py) retrieves the live Google Books Ngram data using the Phase 2 notebook's exact settings and compares its 2012 and 2022 results with the [committed summary](data/ngram_expanded_summary.csv). [GitHub Actions](../../actions/workflows/ngram-validation.yml) executes this test and uploads comparison artifacts; any material mismatch requires inspection rather than an automatic overwrite of published data.

**Live rerun verified (November 30, 2026):** [GitHub Actions validation run #46476507321](../../actions/runs/46476507321) completed successfully. Google returned 123 annual rows for all eight series (1900–2022), and comparison against the published 2012 and 2022 summary showed **zero differences** in baseline frequency, final frequency, growth multiple, and percentage change. The workflow also archived the live cleaned data and a difference report.

The originally uploaded 123-row cleaned dataset was separately recalculated and agrees with the published summary within floating-point precision. The automated check currently compares the published summary's endpoints, not every historical point against a committed time-series snapshot.

## Phase 3: Book terms vs. US job postings (2012–2021)

![Business Intelligence book mentions fell 26% while US job postings rose 164% from 2012 to 2021](figures/phase3_bi_mentions_vs_postings.png)

*Business Intelligence book mentions and US job postings, each indexed to 2012. Postings are raw counts traced from a published chart; as a share of all US online postings, BI was roughly flat.*

| Term | Book frequency | Job postings | Share of all postings | Raw correlation |
|---|---:|---:|---:|---:|
| Business Intelligence | −26.2% | +163.9% | −16.7% | r = −0.79 |
| Data Analytics | +3,863.0% | +179.0% | −11.9% | r = +0.96 |
| Data Science | +9,860.8% | +3,882.1% | +1,156.7% | r = +0.97 |

*All changes are measured from 2012 to 2021. Low 2012 starting values inflate the largest percentages.*

- **Business Intelligence:** Fewer book mentions did not mean fewer jobs. Mentions fell about 26% while job postings grew about 2.6 times.
- **Data Analytics:** The strong raw correlation mostly reflects shared growth. It nearly disappears as a share of all postings (r = +0.08), and the detrended results are mixed.
- **Data Science:** This is the strongest link of the three. It holds up in raw counts, share of postings, and yearly percentage changes, but it is partly driven by fast early growth and is not significant in first differences or detrended results.
- **Timing:** No pair shows a statistically significant one-year lead or lag.
- **Baseline year:** The share changes for Business Intelligence and Data Analytics are small and turn slightly positive when measured from 2013, so neither shows a clear direction.

[Full write-up](docs/phase3_writeup.md) · [Phase 3 notebook](notebooks/phase3_ngram_vs_oecd_analysis.ipynb) · [Open in Colab](https://colab.research.google.com/github/DataInfamous/ngram-labor-market-analysis/blob/main/notebooks/phase3_ngram_vs_oecd_analysis.ipynb) · [All 60 test results](data/comparative_statistical_results.csv)

## Limitations

- Google Books represents published literature rather than the labor market.
- Changes in corpus composition may influence observed terminology frequencies.
- Low baseline frequencies can exaggerate proportional growth.
- Professional terminology and occupational classifications are not necessarily equivalent.
- Shared temporal trends can produce misleading correlations.
- Correlation does not establish causation.
- The English-language literary corpus and U.S. employment data represent different populations.
- The Phase 3 comparison rests on only 10 yearly observations per series, and trending data can make p-values look stronger than they are.
- The Business Intelligence job series was traced from a published chart, so its yearly values are approximate.
- OECD cautions that early job posting counts may understate demand because online job portals were still relatively new.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Programming and analysis |
| Pandas | Data cleaning and transformation |
| Requests | Data acquisition |
| SciPy | Statistical testing |
| Matplotlib | Data visualization |
| Jupyter Notebook | Reproducible analysis |
| Google Colab | Interactive execution |
| GitHub | Version control and documentation |

## Repository Structure

- `notebooks/` — Jupyter analysis notebooks
- `data/` — Datasets, results, and provenance
- `scripts/` — Validation, extraction, and Phase 3 analysis scripts
- `docs/` — Phase 3 write-up
- `figures/` — Visualization directory
- `requirements.txt` — Python dependencies
- `README.md` — Project documentation
- `LICENSE` — MIT license

## Reproducibility

Clone the repository:

`git clone https://github.com/DataInfamous/ngram-labor-market-analysis.git`

Navigate to the project directory:

`cd ngram-labor-market-analysis`

Install dependencies:

`pip install -r requirements.txt`

Launch Jupyter:

`jupyter notebook`

Alternatively, open the notebook using the Google Colab link at the top of this page.

Running the current notebook retrieves the Ngram data and generates the following files in the notebook's working directory:

- `ngram_data.csv`
- `ngram_clean.csv`
- `ngram_indexed.csv`

To reproduce the Phase 3 results from the repository root:

`python3 scripts/run_phase3_analysis.py --ngram-csv data/ngram_expanded_clean.csv --data-dir data --out-dir data`

Because the source corpus may be updated, future retrievals may produce slightly different results.

## Future Development

- [x] Retrieve Google Books Ngram data
- [x] Clean and standardize terminology
- [x] Generate historical frequency visualizations
- [x] Normalize terminology growth
- [x] Acquire and validate OECD job posting data
- [x] Align literary and occupational datasets
- [x] Perform comparative statistical analysis
- [x] Evaluate temporal correlation and sensitivity
- [x] Publish final findings and visualizations

## References

Google. (n.d.). *Google Books Ngram Viewer*. https://books.google.com/ngrams/

OECD. (2022). *Skills for the digital transition: Assessing recent trends using big data*. OECD Publishing. https://doi.org/10.1787/38c36777-en

Pechenick, E. A., Danforth, C. M., & Dodds, P. S. (2015). Characterizing the Google Books corpus: Strong limits to inferences of socio-cultural and linguistic evolution. *PLOS ONE, 10*(10), e0137041. https://doi.org/10.1371/journal.pone.0137041

## AI Transparency

Generative AI was used as a learning and development aid for research scaffolding, methodological discussion, and documentation assistance. The project emphasizes reproducibility, transparent methodology, and independent verification of analytical findings.

## Author

**Benjamyn Wilson**

Bachelor of Science in Data Science — In Progress  
University of Maryland Global Campus

GitHub: [DataInfamous](https://github.com/DataInfamous)

## License

Original project code is released under the MIT License. Third-party datasets remain subject to their respective licensing and usage conditions.

## Contributions

Feedback, methodological critiques, and reproducibility checks are welcome. Interested researchers, students, and data professionals are encouraged to explore the notebook and submit suggestions through GitHub Issues.

# Movie Ratings and Box-Office Analysis

**Live Project Website:** *(Pending GitHub Pages deployment — see Deployment Status below)*

> **Project Number:** 22 | **Domain:** Sports and Entertainment | **Academic Level:** 2nd Year B.Tech (Data Analytics)

An end-to-end, industry-standard Data Analytics project analyzing **`4,803` films (`1916–2017`)** and **`100,836` user ratings** using **Python (Pandas, NumPy, SciPy, Matplotlib, Seaborn)**, **Oracle SQL (3NF Schema, Window Functions, Views)**, **Microsoft Power BI (Semantic Model, DAX, Dark Cinematic Theme)**, **IEEE 830 SRS**, a **18-slide PPTX/PDF presentation**, and a responsive **GitHub Pages** project portal.

---

## Key Verified Results (Reconciled Across Python, Oracle SQL & Power BI)

| Metric | Verified Value | Rule / Denominator |
| :--- | ---: | :--- |
| **Total Movies Analyzed** | `4,803` | Unique TMDB `movie_id`s (`3,535` matched to MovieLens) |
| **Average TMDB Rating** | `6.1718 / 10` | `4,741` films with `tmdb_vote_count > 0` |
| **Average MovieLens Rating** | `3.1791 / 5.0` | `3,535` matched films (`100,823` linked user ratings) |
| **Total Box-Office Revenue** | `$395,097,847,444` | Sum across all `4,803` unique films (`3,376` reported > `$0`) |
| **Average Valid Budget** | `$37,042,837.63` | `3,766` films with `budget_usd > 0` |
| **Total Net Profit** | `$260,220,306,821` | `3,229` films with complete financials (`budget > 0 & revenue > 0`) |
| **Average Net Profit** | `$80,588,512.49` | `3,229` complete-financial films (`Median Profit: $26.17M`) |
| **Profitability Hit Rate** | `75.50%` | `2,438` profitable vs. `791` unprofitable films |

---

## Project Objectives

1. Identify highest-rated (`vote_count >= 500`), highest-grossing, and Top 10 profit-making movies.
2. Evaluate genre-wise popularity, average ratings, revenue attribution, and profitability without double-counting multi-genre films.
3. Analyze longitudinal box-office trends across release years (`1916–2017`) and decades.
4. Measure Pearson & Spearman correlations between ratings, vote counts, budgets, runtime, and revenue.
5. Discover strategic outliers: **Hidden Gems** (Rating `>= 7.5`, Revenue `< $15M`) and **Low-Rated Blockbusters** (Revenue `>= $300M`, Rating `<= 6.2`).

---

## Technologies Used

- **Python 3.12+:** `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `python-pptx`, `jupyterlab`, `nbformat`
- **Oracle SQL:** 3NF Schema (`MOVIES`, `GENRES`, `MOVIE_GENRES`, `RATINGS`), Constraints, Indexes, 16 Analytical Queries (CTEs, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, `SUM() OVER`), 4 Power BI Views, 7 Audit Queries
- **Microsoft Power BI:** 4-page dashboard blueprint, Star/Bridge model, `CROSSFILTER` DAX measures, Dark Cinematic Theme (`cinematic_theme.json`)
- **Documentation & Web:** IEEE 830 SRS (`docs/SRS.md`), 12 technical docs (`docs/`), responsive HTML5/CSS3/Chart.js site (`index.html`), GitHub Actions (`deploy.yml`)

---

## Dataset Sources & Licensing

- **TMDB 5000 Movie Dataset** (`data/raw/movies_raw.csv`): `4,803` rows × `20` columns — sourced from Kaggle/TMDB public educational mirror (`CC0` / TMDB attribution).
- **MovieLens `ml-latest-small`** (`data/raw/ratings_raw.csv`, `data/raw/links_raw.csv`): `100,836` user ratings across `9,742` linked titles — GroupLens Research, University of Minnesota (Non-Commercial Research & Education License).
- **Cleaned Outputs** (`data/processed/`): [`movies_cleaned.csv`](data/processed/movies_cleaned.csv), [`genres.csv`](data/processed/genres.csv), [`movie_genres.csv`](data/processed/movie_genres.csv), [`ratings_summary.csv`](data/processed/ratings_summary.csv).

---

## Repository Structure

```text
movie-ratings-box-office-analysis/
├── index.html                          # Responsive GitHub Pages web portal
├── README.md                           # Main entry point
├── requirements.txt                    # Python dependencies
├── data/
│   ├── raw/                            # Immutable raw CSVs (movies_raw, ratings_raw, links_raw)
│   └── processed/                      # Cleaned & normalized CSVs (movies_cleaned, genres, movie_genres, ratings_summary)
├── src/                                # Modular Python ETL, EDA, analysis & visualization scripts
├── notebooks/movie_analysis.ipynb      # Executed Jupyter notebook with charts & outputs
├── sql/                                # Oracle SQL DDL, constraints, load guide, 16 queries, 4 views, 7 audits
├── powerbi/                            # Power BI data model, 16 DAX measures, 4-page blueprint & theme JSON
├── presentation/                       # 18-slide PPTX & exported PDF deck
├── reports/                            # Data Quality Report, 12 Insights Summary & analysis_results.json
├── docs/                               # IEEE 830 SRS (SRS.md) + 12 technical documentation files
├── assets/                             # CSS, JS, and 10 high-DPI Matplotlib/Seaborn PNG charts
└── .github/workflows/deploy.yml        # Automated GitHub Pages deployment workflow
```

---

## How to Run

### 1. Python Pipeline & Jupyter Notebook
```bash
pip install -r requirements.txt
python src/main.py
jupyter lab notebooks/movie_analysis.ipynb
```

### 2. Oracle SQL Scripts
Connect via Oracle SQLcl or SQL Developer (see [`sql/03_load_data.sql`](sql/03_load_data.sql) for CSV loading steps):
```sql
@sql/01_create_tables.sql
@sql/02_create_constraints.sql
-- Load data/processed/*.csv into GENRES, MOVIES, MOVIE_GENRES, RATINGS
@sql/04_analysis_queries.sql
@sql/05_create_views.sql
@sql/06_validation_queries.sql
```

### 3. Power BI Dashboard
Power BI Desktop was not pre-installed on the development workstation, so no synthetic `.pbix` binary was created. Open Power BI Desktop on Windows, import `data/processed/*.csv` (or Oracle `vw_powerbi_*` views), load [`powerbi/cinematic_theme.json`](powerbi/cinematic_theme.json), and paste the measures from [`powerbi/dax_measures.md`](powerbi/dax_measures.md) following [`powerbi/dashboard_documentation.md`](powerbi/dashboard_documentation.md).

---

## Key Deliverables & Downloads

- **IEEE SRS Document:** [`docs/SRS.md`](docs/SRS.md)
- **Presentation (18 Slides):** [`Movie_Ratings_Box_Office_Analysis.pdf`](presentation/Movie_Ratings_Box_Office_Analysis.pdf) | [`Movie_Ratings_Box_Office_Analysis.pptx`](presentation/Movie_Ratings_Box_Office_Analysis.pptx)
- **Audit & Insights:** [`reports/data_quality_report.md`](reports/data_quality_report.md) | [`reports/insights_summary.md`](reports/insights_summary.md)
- **Documentation Hub:** [`docs/index.md`](docs/index.md) | [`docs/installation_guide.md`](docs/installation_guide.md)

---

## Key Findings Preview

1. **Budget & Engagement Outweigh Rating Score:** Budget (`r = 0.7054`) and vote volume (`r = 0.7583`) strongly correlate with revenue, whereas TMDB rating vs. revenue is weak (`r = 0.1806`).
2. **Genre Economics:** Adventure (`$164.84B`) and Action (`$162.96B`) dominate cumulative gross; **Animation** leads per-film average profit (`$198.09M`); **Horror** leads profitability hit rate (`81.93%`).
3. **Cross-Platform Consensus:** TMDB and MovieLens ratings correlate strongly (`r = 0.6684`, `n = 3,535`).
4. **Strategic Outliers:** *Whiplash* (`8.3` rating, `$13.09M` rev) exemplifies Hidden Gems, while *Transformers: Dark of the Moon* (`6.1` rating, `$1.12B` rev) demonstrates franchise IP insulation.

---

## Credits & References

See [`docs/references.md`](docs/references.md) for full dataset attributions and academic citations.

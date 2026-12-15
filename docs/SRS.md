# Software Requirements Specification (SRS)
**IEEE Std 830-1998 Compliant**  
**Project Title:** Movie Ratings and Box-Office Analysis (Project 22)  
**Domain:** Sports and Entertainment Analytics  
**Academic Level:** 2nd Year B.Tech (Data Analytics)  
**Version:** 1.0  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, database, Business Intelligence, and web deployment requirements for **Project 22: Movie Ratings and Box-Office Analysis**. It serves as the authoritative engineering blueprint for developers, database administrators, data analysts, and academic evaluators.

### 1.2 Scope
The system ingests real-world theatrical metadata (`tmdb_5000_movies.csv`) and independent audience user ratings (`MovieLens ml-latest-small`), executes a modular Python ETL & EDA pipeline, loads normalized relational tables into Oracle Database, exposes analytical views for Microsoft Power BI dashboards, generates executive reports and presentations, and publishes an interactive GitHub Pages project portal.

### 1.3 Definitions, Acronyms, and Abbreviations
- **TMDB:** The Movie Database (source of `4,803` film records, financials, and ratings on a `0–10` scale).
- **MovieLens:** GroupLens Research user rating dataset (`100,836` ratings on a `0.5–5.0` scale).
- **ETL:** Extract, Transform, Load.
- **EDA:** Exploratory Data Analysis.
- **3NF:** Third Normal Form relational database design.
- **DAX:** Data Analysis Expressions (Power BI formula language).
- **ROI:** Return on Investment = `((Revenue - Budget) / Budget) * 100`.

### 1.4 Target Audience & User Classes
1. **Studio / Business Analysts:** Explore profitability, budget-to-revenue scaling, genre performance, and release-year trends via Power BI and the web portal.
2. **Data Engineers / SQL Developers:** Maintain the Python pipeline and Oracle 3NF schema (`MOVIES`, `GENRES`, `MOVIE_GENRES`, `RATINGS`).
3. **Academic Evaluators / Faculty:** Review SRS, methodology, data quality reconciliation, Jupyter notebook, PPTX/PDF deck, and live GitHub Pages deployment.

---

## 2. Overall Description

### 2.1 System Architecture
The platform follows a 5-layer analytical architecture:
1. **Raw Ingestion Layer (`data/raw/`):** Immutable CSV snapshots (`movies_raw.csv`, `ratings_raw.csv`, `links_raw.csv`).
2. **Python Processing & Analytics Layer (`src/`, `notebooks/`):** Modular ETL, cleaning, merge validation, SciPy correlation testing, and Matplotlib/Seaborn visualization generation (`data/processed/`, `assets/charts/`, `reports/`).
3. **Relational Warehouse Layer (`sql/`):** Oracle SQL DDL/DML scripts (`MOVIES`, `GENRES`, `MOVIE_GENRES`, `RATINGS`) and Power BI views (`vw_powerbi_*`).
4. **Business Intelligence Layer (`powerbi/`):** 4-page Power BI semantic model, DAX measures, and Dark Cinematic theme.
5. **Presentation & Web Publishing Layer (`index.html`, `presentation/`, `docs/`):** Responsive GitHub Pages website, IEEE SRS, technical documentation, and 18-slide PPTX/PDF presentation.

### 2.2 Operating Environment & Hardware Constraints
- **Target Workstation:** Windows 11 (64-bit), 16 GB RAM, multi-core x64 CPU (e.g., 18 logical processors), SSD storage (`>= 15 GB` free recommended for full Oracle XE/Free + Power BI stack; `>= 2 GB` for Python + Web + SQLcl).
- **Software Stack:**
  - Python `3.12+` (`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`, `python-pptx`, `jupyter`, `nbformat`)
  - Oracle Database `23ai Free` or `21c XE` (or Oracle Live SQL) + Oracle SQL Developer / SQLcl
  - Microsoft Power BI Desktop (64-bit)
  - Git `2.40+` & GitHub CLI (`gh`) / GitHub Pages

---

## 3. Specific Requirements

### 3.1 Functional Requirements

| Req ID | Module | Requirement Description | Verification Criteria |
| :--- | :--- | :--- | :--- |
| **FR-01** | Data Ingestion | Load `movies_raw.csv`, `ratings_raw.csv`, and `links_raw.csv` read-only without mutating raw files. | Checksums/row counts of `data/raw/` remain untouched (`4,803`, `100,836`, `9,742`). |
| **FR-02** | Data Cleaning | Deduplicate `movie_id`, parse ISO dates, extract `release_year`/`decade`, validate `runtime > 0`, and flag zero/missing `budget` and `revenue`. | `movies_cleaned.csv` contains `4,803` unique rows; `profit_usd` is `NULL` whenever `budget=0` or `revenue=0`. |
| **FR-03** | Genre Normalization | Parse nested JSON genres into a normalized `GENRES` table and `MOVIE_GENRES` bridge table to prevent financial double-counting. | `genres.csv` (`20` rows) and `movie_genres.csv` (`12,160` rows) link 1:N without inflating `SUM(revenue_usd)`. |
| **FR-04** | Dataset Merging | Aggregate MovieLens ratings per `tmdbId`, `LEFT JOIN` onto `movies_cleaned`, validate 1:1 cardinality, and log unmatched records. | `3,535` matched (`73.60%`), `1,268` TMDB-only, `6,180` MovieLens-only logged in `analysis_results.json`. |
| **FR-05** | Statistical EDA & KPIs | Compute descriptive stats, Pearson/Spearman correlations, Top 10 profit/revenue/rated cohorts, and Hidden Gems vs. Low-Rated Blockbusters. | Reproducible output in `reports/analysis_results.json` and executed `movie_analysis.ipynb`. |
| **FR-06** | Visualizations | Generate at least 8 dark-themed Matplotlib/Seaborn charts (`assets/charts/*.png`). | `10` high-DPI PNG charts verified visually and embedded in docs, slides, and web portal. |
| **FR-07** | Oracle SQL Warehouse | Create 3NF schema with PK/FK/Check constraints, load data, execute `>= 15` analytical queries (CTEs, joins, window functions), and create Power BI views. | `sql/01`–`06` scripts cover `16` analytical queries, `4` views, and `7` reconciliation audits. |
| **FR-08** | Power BI & Web Delivery | Provide 4-page Power BI specs/DAX measures, 18-slide PPTX/PDF deck, and responsive GitHub Pages site with verified downloads. | All KPIs reconcile across Python, SQL, Power BI DAX, PPTX, and `index.html`. |

### 3.2 Non-Functional Requirements
- **NFR-01 Accuracy & Consistency:** Global metrics (`4,803` movies, `6.1718` avg rating, `$395.10B` revenue, `$260.22B` profit) must reconcile across Python, Oracle SQL, Power BI, Presentation, and Website with zero fabricated figures.
- **NFR-02 Performance:** Python end-to-end pipeline completes in `< 15 seconds` on standard 16 GB RAM workstations; Oracle queries leverage indexes on `release_year`, `genre_id`, and financial flags.
- **NFR-03 Security:** Zero API keys, database passwords, or tokens committed to Git.
- **NFR-04 Portability & Usability:** Responsive web layout across mobile (`375px`), tablet (`768px`), and desktop (`1440px`); relative asset paths compatible with GitHub Pages project URLs.

---

## 4. Requirements Traceability Matrix

| Requirement | Python Artifact | SQL Artifact | BI / Docs / Web Artifact |
| :--- | :--- | :--- | :--- |
| **FR-01, FR-02** | `src/data_loading.py`, `src/data_cleaning.py` | `sql/01_create_tables.sql`, `sql/03_load_data.sql` | `reports/data_quality_report.md` |
| **FR-03, FR-04** | `src/data_cleaning.py`, `src/data_merging.py` | `sql/02_create_constraints.sql`, `sql/06_validation_queries.sql` | `docs/database_schema.md`, `powerbi/data_model.md` |
| **FR-05, FR-06** | `src/eda.py`, `src/analysis.py`, `src/visualizations.py` | `sql/04_analysis_queries.sql` | `assets/charts/*.png`, `reports/insights_summary.md` |
| **FR-07, FR-08** | `src/main.py`, `notebooks/movie_analysis.ipynb` | `sql/05_create_views.sql` | `powerbi/*.md`, `presentation/*`, `index.html` |

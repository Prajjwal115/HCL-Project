# Data Quality & Validation Report

**Project:** Movie Ratings and Box-Office Analysis (Project 22)  
**Datasets Audited:**
- `data/raw/movies_raw.csv` — TMDB 5000 Movie Dataset (`4,803` rows × `20` columns)
- `data/raw/ratings_raw.csv` — MovieLens `ml-latest-small` User Ratings (`100,836` rows × `4` columns)
- `data/raw/links_raw.csv` — MovieLens-to-TMDB/IMDb Crosswalk (`9,742` rows × `3` columns)

---

## 1. Executive Audit Summary

| Quality Dimension | Raw Status | Cleaned / Resolved Status |
| :--- | :--- | :--- |
| **Movie Catalog Rows** | `4,803` rows (`movies_raw.csv`) | `4,803` unique movies (`movies_cleaned.csv`) |
| **Duplicate `movie_id`s** | `0` in `movies_raw.csv`; `2` duplicate `tmdbId` rows in `links_raw.csv` | `0` duplicate `movie_id`s post-aggregation |
| **Duplicate `(title, year)`** | `0` exact `(title, release_year)` collisions | Verified `0` flagged collisions |
| **Missing `release_date`** | `1` row (`America Is Still the Place`) | Flagged as `NaT` / `NULL` `release_year`; retained for non-temporal metrics |
| **Missing / Zero `runtime`** | `2` nulls + `35` zero-minute rows (`37` total) | Set `runtime_min = NULL`, `has_valid_runtime = False` (`4,766` valid) |
| **Zero-Vote TMDB Movies** | `62` movies with `vote_count = 0` (`vote_average = 0.0`) | Excluded from `tmdb_rating_clean` (`4,741` valid rated movies) |
| **Zero / Missing Budget** | `1,037` movies (`21.59%`) with `budget = 0` | Flagged (`has_valid_budget = False`); excluded from `avg_budget_valid_usd` & `profit_usd` |
| **Zero / Missing Revenue** | `1,427` movies (`29.71%`) with `revenue = 0` | Flagged (`has_valid_revenue = False`); never treated as profitable (`profit_usd = NULL`) |
| **Complete Financials** | `3,229` movies (`67.23%`) with both `budget > 0` and `revenue > 0` | Strict denominator for `total_profit_usd`, `avg_profit_usd`, and `roi_pct` |
| **Multi-Genre Normalization** | Nested JSON arrays; `3,875` multi-genre movies; `28` empty `[]` | Normalized into `genres.csv` (`20`) & `movie_genres.csv` (`12,160` rows) |

---

## 2. Missing Value Breakdown (Raw Datasets)

### `movies_raw.csv` (4,803 rows)
- `homepage`: `3,091` missing (`64.36%`) — optional promotional metadata; coerced to empty string.
- `tagline`: `844` missing (`17.57%`) — optional marketing text; coerced to empty string.
- `overview`: `3` missing (`0.06%`).
- `runtime`: `2` missing (`0.04%`) + `35` zero-runtime entries = `37` invalid runtimes (`0.77%`).
- `release_date`: `1` missing (`0.02%`).
- Structural zero placeholders: `1,037` zero-budget records and `1,427` zero-revenue records.

### `ratings_raw.csv` (100,836 rows) & `links_raw.csv` (9,742 rows)
- `ratings_raw.csv`: `0` nulls, `0` exact duplicate rows (`9,724` distinct rated MovieLens `movieId`s).
- `links_raw.csv`: `8` null `tmdbId` values (`0.08%`) dropped prior to join; `2` duplicate `tmdbId` link rows resolved cleanly by aggregating at user-rating level per `tmdbId`.

---

## 3. Merge & Unmatched Records Report (`TMDB` ↔ `MovieLens`)

Joining `movies_cleaned` (`4,803` unique `movie_id`s) with MovieLens aggregated ratings (`9,715` unique `tmdbId`s with user ratings):

| Join Outcome | Movie Count | Share of TMDB Catalog | Treatment |
| :--- | ---: | ---: | :--- |
| **Matched (`both`)** | `3,535` | `73.60%` | Enriched with `ml_avg_rating`, `ml_rating_count`, `ml_rating_std` |
| **TMDB Only (`left_only`)** | `1,268` | `26.40%` | Retained via `LEFT JOIN`; `has_movielens_match = False`, `ml_rating_count = 0` |
| **MovieLens Only (`right_only`)** | `6,180` | N/A | Excluded from box-office fact table (no TMDB 5000 metadata/financials) |
| **Post-Merge Cardinality** | `4,803` | `100.00%` | Verified 1:1 grain preserved (`4,803` unique `movie_id`s) |

---

## 4. Financial Treatment & Edge-Case Audit

1. **Zero-Revenue Treatment:** Zero revenue (`1,427` movies) denotes unreported or non-theatrical releases, not "$0 earned against cost." Setting `profit_usd = NULL` whenever `revenue = 0` or `budget = 0` prevents `537` budget-only records (`Missing Revenue Only`) from creating artificial `-$budget` losses and prevents `147` revenue-only records (`Missing Budget Only`) from inflating profit to 100% of revenue.
2. **Micro-Budget & Historical Currency Outliers:**
   - A small number of entries in TMDB 5000 have placeholder tiny budgets (e.g., *Modern Times* (1936) lists `budget = $1` vs `revenue = $8.5M`, producing `roi_pct = 849,999,900%`), which skews **mean ROI** (`295,382.24%`). Therefore, **median ROI (`130.04%`)** is reported as the primary central tendency metric.
   - *Metropolis* (1927) lists `budget = $92,620,000` in the raw TMDB export (an upstream historical currency artifact), creating an apparent `-$91.97M` loss; preserved faithfully without altering raw values and documented as a dataset limitation.

---

## 5. Multi-Genre Anti-Double-Counting Verification

- `3,875` of `4,803` movies (`80.68%`) belong to 2 or more genres (`12,160` total rows in `movie_genres.csv`, average `2.53` genres per film).
- **Overall KPIs** (`$395,097,847,444` total revenue; `$260,220,306,821` total profit) are calculated strictly on `movies_cleaned.csv` (`4,803` rows).
- **Naive Bridge Sum Check:** Summing `revenue_usd` directly across `movie_genres` without deduplication inflates revenue by roughly `2.9x`. Our SQL queries (`04_analysis_queries.sql`), Power BI DAX (`CROSSFILTER` over `movies_cleaned`), and Python (`analysis.py`) isolate genre attribution from global totals.

---

## 6. Manual Verification: 3 Sample Genres (Average Rating)

Formula: `Average Rating = SUM(tmdb_rating_clean) / COUNT(movies with tmdb_vote_count > 0)`

| Genre | Total Movies | Rated Movies (`votes > 0`) | Sum of Ratings | Computed Average (`Sum / n`) | Pipeline / SQL Output | Match |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| **Action** | `1,154` | `1,149` | `6,911.90` | `6911.9 / 1149 = 6.0156` | `6.0156` | PASS |
| **Drama** | `2,297` | `2,275` | `14,674.60` | `14674.6 / 2275 = 6.4504` | `6.4504` | PASS |
| **Animation** | `234` | `234` | `1,483.90` | `1483.9 / 234 = 6.3415` | `6.3415` | PASS |

---

## 7. Cross-Check: Top 10 Profit-Making Movies vs. Raw Source Data

Verified `Profit = Revenue - Budget` directly against `data/raw/movies_raw.csv`:

| Rank | Movie Title | Year | Raw Budget ($) | Raw Revenue ($) | Verified Profit ($) | Match |
| :---: | :--- | :---: | ---: | ---: | ---: | :---: |
| 1 | *Avatar* | 2009 | `237,000,000` | `2,787,965,087` | `2,550,965,087` | PASS |
| 2 | *Titanic* | 1997 | `200,000,000` | `1,845,034,188` | `1,645,034,188` | PASS |
| 3 | *Jurassic World* | 2015 | `150,000,000` | `1,513,528,810` | `1,363,528,810` | PASS |
| 4 | *Furious 7* | 2015 | `190,000,000` | `1,506,249,360` | `1,316,249,360` | PASS |
| 5 | *The Avengers* | 2012 | `220,000,000` | `1,519,557,910` | `1,299,557,910` | PASS |
| 6 | *Avengers: Age of Ultron* | 2015 | `280,000,000` | `1,405,403,694` | `1,125,403,694` | PASS |
| 7 | *Frozen* | 2013 | `150,000,000` | `1,274,219,009` | `1,124,219,009` | PASS |
| 8 | *Minions* | 2015 | `74,000,000` | `1,156,730,962` | `1,082,730,962` | PASS |
| 9 | *The Lord of the Rings: The Return of the King* | 2003 | `94,000,000` | `1,118,888,979` | `1,024,888,979` | PASS |
| 10 | *Iron Man 3* | 2013 | `200,000,000` | `1,215,439,994` | `1,015,439,994` | PASS |

---

## 8. Cross-Platform Reconciliation (Python = Oracle SQL = Power BI)

| Metric | Python (`src/analysis.py`) | Oracle SQL (`sql/06_validation_queries.sql`) | Power BI DAX (`powerbi/dax_measures.md`) | Status |
| :--- | ---: | ---: | ---: | :---: |
| Total Movies Analyzed | `4,803` | `4,803` | `4,803` | RECONCILED |
| Average TMDB Rating (`votes > 0`) | `6.1718` | `6.1718` | `6.17` (`6.1718`) | RECONCILED |
| Total Box-Office Revenue | `$395,097,847,444` | `$395,097,847,444` | `$395.10B` | RECONCILED |
| Average Valid Budget (`budget > 0`) | `$37,042,837.63` | `$37,042,837.63` | `$37.04M` | RECONCILED |
| Total Net Profit (`complete financials`) | `$260,220,306,821` | `$260,220,306,821` | `$260.22B` | RECONCILED |
| Average Net Profit (`complete financials`) | `$80,588,512.49` | `$80,588,512.49` | `$80.59M` | RECONCILED |

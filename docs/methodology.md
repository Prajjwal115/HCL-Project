# Analytical Methodology

## 1. Cleaning & Standardization Rules (`src/data_cleaning.py`)
- **Primary Key Uniqueness:** `id` is standardized as `movie_id` (`int64`). Exact duplicate `movie_id` records are checked and dropped (`0` found in `movies_raw.csv`).
- **Temporal Parsing:** `release_date` is parsed to ISO `YYYY-MM-DD`; `release_year`, `release_month`, and `release_decade` are extracted (`1` null release date preserved cleanly).
- **Runtime Validation:** `runtime <= 0` or `NULL` (`37` records) is flagged via `has_valid_runtime = False` and set to `NaN` in `runtime_min`.
- **Rating Validity:** `62` TMDB entries with `vote_count = 0` (`vote_average = 0.0`) are excluded from `tmdb_rating_clean` (`n = 4,741` valid rated films). Rankings of top-rated films apply a minimum threshold of `tmdb_vote_count >= 500`.

## 2. Transparent Financial Formulas
In TMDB 5000, `0` in `budget` (`1,037` rows) or `revenue` (`1,427` rows) represents **unreported/missing** figures rather than `$0` cost or `$0` gross.

| Metric | Formula | Valid Sample (`n`) | Rationale |
| :--- | :--- | :---: | :--- |
| **Total Revenue** | `SUM(revenue_usd)` | `4,803` (`3,376 > 0`) | Missing revenue is `0`, so total sum equals sum of reported grosses |
| **Average Valid Budget** | `AVG(budget_usd)` where `budget_usd > 0` | `3,766` | Prevents `1,037` zero placeholders from diluting mean cost |
| **Average Valid Revenue** | `AVG(revenue_usd)` where `revenue_usd > 0` | `3,376` | Reflects mean gross among films with reported box-office data |
| **Net Profit** | `revenue_usd - budget_usd` where `budget > 0 AND revenue > 0` | `3,229` | Prevents missing budgets (`147`) from inflating profit and zero revenues (`537`) from creating fake losses |
| **ROI (%)** | `((revenue_usd - budget_usd) / budget_usd) * 100` | `3,229` | Median (`130.04%`) preferred over mean due to micro-budget outliers |

## 3. Multi-Genre Normalization & Anti-Double-Counting
- `3,875` movies belong to 2 or more genres (`12,160` pairs across `20` genres).
- **Overall Totals:** Computed strictly on the 1-row-per-movie table (`movies_cleaned.csv` / Oracle `MOVIES`) — **each film counted once**.
- **Genre Breakdowns:** Computed via `MOVIE_GENRES` bridge table using **full-membership attribution** (a film tagged *Action|Adventure* contributes its metrics to both Action and Adventure genre buckets, while global totals never sum across the bridge table).

## 4. Cross-Platform Merge (`src/data_merging.py`)
- MovieLens `ratings_raw.csv` (`100,836` user ratings) is joined with `links_raw.csv` (`movieId -> tmdbId`) and aggregated per `tmdbId` before a `LEFT JOIN` onto `movies_cleaned` (`3,535` matched, `1,268` TMDB-only, `6,180` MovieLens-only).

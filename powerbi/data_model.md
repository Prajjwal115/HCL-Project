# Power BI Data Model Specification

> **Blocker Note:** Microsoft Power BI Desktop is not pre-installed on this machine, so no binary `.pbix` file was fabricated. Instead, this specification—along with `dax_measures.md`, `dashboard_documentation.md`, and `cinematic_theme.json`—provides the complete, reproducible Power BI semantic model directly backed by `data/processed/*.csv` (or Oracle views `vw_powerbi_*`).

## 1. Source Tables & Import Order

Import the following 4 cleaned CSV files from `data/processed/` (or connect directly to the Oracle Database views in `sql/05_create_views.sql`):

| Table Name in Power BI | Source CSV / Oracle Object | Grain | Row Count |
| :--- | :--- | :--- | ---: |
| `movies_cleaned` | `data/processed/movies_cleaned.csv` (or `MOVIES`) | 1 row per unique movie | 4,803 |
| `ratings_summary` | `data/processed/ratings_summary.csv` (or `RATINGS`) | 1 row per unique movie | 4,803 |
| `genres` | `data/processed/genres.csv` (or `GENRES`) | 1 row per unique genre | 20 |
| `movie_genres` | `data/processed/movie_genres.csv` (or `MOVIE_GENRES`) | 1 row per (movie, genre) pair | 12,160 |

Additionally, create a lightweight calculated Date Dimension (`dim_date`) or Year hierarchy on `movies_cleaned[release_year]` and `movies_cleaned[release_decade]` for clean drill-down (`Decade -> Release Year -> Release Month -> Title`).

## 2. Entity-Relationship Model & Filter Direction

```text
+-------------------+       1 : 1       +--------------------+
|  movies_cleaned   | <===============> |  ratings_summary   |
|  PK: movie_id     |   (Single/Both)   |  PK/FK: movie_id   |
+-------------------+                   +--------------------+
          ^
          | 1
          |
          | * (Many)
+-------------------+       * : 1       +--------------------+
|   movie_genres    | <---------------- |       genres       |
|  FK: movie_id     |   Cross-filter:   |  PK: genre_id      |
|  FK: genre_id     |   Both on Bridge  |  genre_name        |
+-------------------+                   +--------------------+
```

### Critical Modeling Rule: Preventing Financial Double-Counting

1. **`genres[genre_id]` -> `movie_genres[genre_id]`**: `1 : Many`, Cross-filter direction = **Single**.
2. **`movies_cleaned[movie_id]` -> `movie_genres[movie_id]`**: `1 : Many`, Cross-filter direction = **Both** (or keep **Single** and use `CROSSFILTER` / `TREATAS` inside DAX measures—recommended below so totals never inflate!).
3. **Why this matters:**
   - When **no genre is filtered**, `SUM(movies_cleaned[revenue_usd])` evaluates purely over `movies_cleaned` (`4,803` rows), yielding the exact **$395,097,847,444** total—identical to Python and Oracle SQL.
   - When a **single genre** (e.g., `Action`) is selected in a slicer or axis, the bridge relationship filters `movies_cleaned` to the `1,154` distinct Action movies using `DISTINCTCOUNT(movies_cleaned[movie_id])` / `SUM`, avoiding row duplication.
   - Because multi-genre films belong to 2+ genres (3,875 of 4,803 films), the **Total row** of a Genre table visual naturally equals `$395.10B` (unique movies across all selected genres) while individual genre rows reflect full-membership attribution!

## 3. Power Query Preprocessing Checklist

When importing CSVs into Power BI (`Home -> Get Data -> Text/CSV`):
1. Confirm `First row as headers` is enabled on all 4 tables.
2. Verify data types:
   - `movie_id`, `genre_id`, `release_year`, `release_decade`, `tmdb_vote_count`, `ml_rating_count`: **Whole Number**
   - `budget_usd`, `revenue_usd`, `profit_usd`, `budget_clean_usd`, `revenue_clean_usd`: **Whole Number / Currency ($)**
   - `tmdb_rating`, `tmdb_rating_clean`, `ml_avg_rating`, `roi_pct`, `runtime_min`: **Decimal Number**
   - `has_valid_budget`, `has_valid_revenue`, `has_valid_financials`, `has_tmdb_votes`, `has_movielens_match`: **True/False**
   - `release_date`: **Date**
3. Load `cinematic_theme.json` via `View -> Themes -> Browse for themes`.

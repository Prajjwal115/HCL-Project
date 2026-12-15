# Data Dictionary & Dataset Provenance

## 1. Dataset Provenance & Licensing
| Dataset | File | Source & Attribution | Download Date | License |
| :--- | :--- | :--- | :---: | :--- |
| **TMDB 5000 Movie Dataset** | `data/raw/movies_raw.csv` | Kaggle / TMDB API Community Mirror (`rengalv/Movies-Data-Analysis-Grab-a-Popcorn`) | 2026-12-15 | CC0 / Public Educational Use (TMDB attribution) |
| **MovieLens `ml-latest-small`** | `data/raw/ratings_raw.csv`, `data/raw/links_raw.csv` | GroupLens Research, University of Minnesota (`movielens/ml-latest-small`) | 2026-12-15 | GroupLens Non-Commercial Research & Education License |

## 2. Processed Tables (`data/processed/`)

### A. `movies_cleaned.csv` (`4,803` rows × `45` columns)
| Column | Data Type | Description |
| :--- | :--- | :--- |
| `movie_id` | `int64` (PK) | Unique TMDB movie identifier |
| `title` / `original_title` | `string` | English release title and original-language title |
| `release_date` | `date` (`YYYY-MM-DD`) | Standardized theatrical release date |
| `release_year` / `release_decade` | `Int64` | Extracted year and decade (`1910–2010`) |
| `original_language` | `string` | ISO 639-1 original language code (e.g., `en`, `fr`, `hi`) |
| `runtime_min` | `float64` | Valid runtime in minutes (`NULL` if `<= 0`) |
| `genres_pipe` / `primary_genre` | `string` | Pipe-separated genre list / first listed genre |
| `genre_count` | `int64` | Count of assigned genres (`0–7`) |
| `primary_production_company` | `string` | Lead studio/production company |
| `budget_usd` / `revenue_usd` | `int64` | Nominal USD (`0` denotes unreported in raw TMDB) |
| `budget_clean_usd` / `revenue_clean_usd` | `float64` | Nominal USD when `> 0`, else `NULL` |
| `profit_usd` | `float64` | `revenue_usd - budget_usd` (strictly when both `> 0`) |
| `roi_pct` | `float64` | Return on Investment % (strictly when both `> 0`) |
| `has_valid_budget` / `has_valid_revenue` / `has_valid_financials` | `bool` | Analytical validity flags |
| `financial_status` | `string` | `Complete Financials`, `Missing Revenue Only`, `Missing Budget Only`, `Missing Both Financials` |
| `tmdb_rating` / `tmdb_rating_clean` | `float64` | TMDB score (`0–10`; clean excludes `vote_count = 0`) |
| `tmdb_vote_count` | `int64` | Number of TMDB user votes |
| `ml_avg_rating` / `ml_rating_10pt` | `float64` | Mean MovieLens user rating (`0.5–5.0` and `x2` 10-pt scale) |
| `ml_rating_count` | `int64` | Number of MovieLens user ratings (`0` if unmatched) |
| `has_movielens_match` | `bool` | `True` if matched in MovieLens (`3,535` movies) |

### B. `genres.csv` (`20` rows) & `movie_genres.csv` (`12,160` rows)
- `genres.csv`: `genre_id` (PK), `genre_name` (unique normalized genre name).
- `movie_genres.csv`: `movie_id` (FK), `genre_id` (FK), `genre_name`, `genre_order` (`1` = primary).

### C. `ratings_summary.csv` (`4,803` rows)
- Cross-platform rating snapshot per `movie_id` (`tmdb_rating`, `tmdb_vote_count`, `popularity`, `movielens_movie_id`, `imdb_id`, `ml_avg_rating`, `ml_rating_count`, `ml_rating_std`).

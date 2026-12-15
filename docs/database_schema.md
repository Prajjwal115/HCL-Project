# Oracle Database Schema (3NF Normalized Design)

## 1. Schema Overview
The Oracle analytical database implements Third Normal Form (3NF) with a dedicated associative bridge table (`MOVIE_GENRES`) to resolve the many-to-many relationship between `MOVIES` and `GENRES`.

```mermaid
erDiagram
    MOVIES ||--|| RATINGS : "has cross-platform scores"
    MOVIES ||--o{ MOVIE_GENRES : "tagged with"
    GENRES ||--o{ MOVIE_GENRES : "classifies"

    MOVIES {
        NUMBER movie_id PK
        VARCHAR2 title
        DATE release_date
        NUMBER release_year
        NUMBER release_decade
        VARCHAR2 primary_genre
        NUMBER budget_usd
        NUMBER revenue_usd
        NUMBER profit_usd
        NUMBER has_valid_financials
        VARCHAR2 financial_status
    }
    GENRES {
        NUMBER genre_id PK
        VARCHAR2 genre_name UK
    }
    MOVIE_GENRES {
        NUMBER movie_id PK,FK
        NUMBER genre_id PK,FK
        VARCHAR2 genre_name
        NUMBER genre_order
    }
    RATINGS {
        NUMBER movie_id PK,FK
        NUMBER tmdb_rating_clean
        NUMBER tmdb_vote_count
        NUMBER ml_avg_rating
        NUMBER ml_rating_count
        NUMBER has_movielens_match
    }
```

## 2. Constraints & Indexes (`sql/02_create_constraints.sql`)
- **Primary Keys:** `pk_movies (movie_id)`, `pk_genres (genre_id)`, `pk_movie_genres (movie_id, genre_id)`, `pk_ratings (movie_id)`.
- **Unique Keys:** `uq_genres_name (genre_name)`.
- **Foreign Keys:** `fk_mg_movie`, `fk_mg_genre`, `fk_ratings_movie` with `ON DELETE CASCADE`.
- **Check Constraints:** Non-negative budgets/revenues (`budget_usd >= 0`, `revenue_usd >= 0`), valid boolean domain (`0`/`1`), rating range checks (`0–10` TMDB, `0–5` MovieLens), and enumerated `financial_status`.
- **Indexes:** `idx_movies_release_year`, `idx_movies_primary_genre`, `idx_movies_fin_flags`, `idx_mg_genre_id`, `idx_mg_genre_name`, `idx_ratings_tmdb_score`.

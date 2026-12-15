-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 02_create_constraints.sql
-- Purpose   : Apply Primary Keys, Foreign Keys, Unique, Check Constraints & Indexes
-- ============================================================================

-- Primary Keys
ALTER TABLE movies
    ADD CONSTRAINT pk_movies PRIMARY KEY (movie_id);

ALTER TABLE genres
    ADD CONSTRAINT pk_genres PRIMARY KEY (genre_id);

ALTER TABLE movie_genres
    ADD CONSTRAINT pk_movie_genres PRIMARY KEY (movie_id, genre_id);

ALTER TABLE ratings
    ADD CONSTRAINT pk_ratings PRIMARY KEY (movie_id);

-- Unique Constraints
ALTER TABLE genres
    ADD CONSTRAINT uq_genres_name UNIQUE (genre_name);

-- Foreign Keys
ALTER TABLE movie_genres
    ADD CONSTRAINT fk_mg_movie FOREIGN KEY (movie_id)
        REFERENCES movies (movie_id) ON DELETE CASCADE;

ALTER TABLE movie_genres
    ADD CONSTRAINT fk_mg_genre FOREIGN KEY (genre_id)
        REFERENCES genres (genre_id) ON DELETE CASCADE;

ALTER TABLE ratings
    ADD CONSTRAINT fk_ratings_movie FOREIGN KEY (movie_id)
        REFERENCES movies (movie_id) ON DELETE CASCADE;

-- Domain & Integrity Check Constraints
ALTER TABLE movies
    ADD CONSTRAINT chk_movies_budget_nonneg CHECK (budget_usd >= 0);

ALTER TABLE movies
    ADD CONSTRAINT chk_movies_revenue_nonneg CHECK (revenue_usd >= 0);

ALTER TABLE movies
    ADD CONSTRAINT chk_movies_flags CHECK (
        has_valid_runtime IN (0, 1)
        AND has_valid_budget IN (0, 1)
        AND has_valid_revenue IN (0, 1)
        AND has_valid_financials IN (0, 1)
        AND (is_profitable IN (0, 1) OR is_profitable IS NULL)
    );

ALTER TABLE movies
    ADD CONSTRAINT chk_movies_fin_status CHECK (
        financial_status IN (
            'Complete Financials',
            'Missing Revenue Only',
            'Missing Budget Only',
            'Missing Both Financials'
        )
    );

ALTER TABLE movie_genres
    ADD CONSTRAINT chk_mg_order_pos CHECK (genre_order >= 1);

ALTER TABLE ratings
    ADD CONSTRAINT chk_ratings_tmdb_range CHECK (
        tmdb_rating IS NULL OR (tmdb_rating >= 0 AND tmdb_rating <= 10)
    );

ALTER TABLE ratings
    ADD CONSTRAINT chk_ratings_ml_range CHECK (
        ml_avg_rating IS NULL OR (ml_avg_rating >= 0 AND ml_avg_rating <= 5)
    );

-- Analytical Performance Indexes
CREATE INDEX idx_movies_release_year ON movies (release_year);
CREATE INDEX idx_movies_primary_genre ON movies (primary_genre);
CREATE INDEX idx_movies_fin_flags ON movies (has_valid_financials, has_valid_revenue, has_valid_budget);
CREATE INDEX idx_mg_genre_id ON movie_genres (genre_id);
CREATE INDEX idx_mg_genre_name ON movie_genres (genre_name);
CREATE INDEX idx_ratings_tmdb_score ON ratings (tmdb_rating_clean, tmdb_vote_count);

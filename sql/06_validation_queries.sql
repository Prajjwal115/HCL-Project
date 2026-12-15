-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 06_validation_queries.sql
-- Purpose   : Data Quality, Referential Integrity, Anti-Double-Counting &
--             Python-to-Oracle SQL Reconciliation Audit Queries
-- ============================================================================

-- V1. Row Count Reconciliation (Expected: MOVIES=4803, GENRES=20, MOVIE_GENRES=12160, RATINGS=4803)
SELECT 'MOVIES'       AS table_name, COUNT(*) AS row_count FROM movies
UNION ALL
SELECT 'GENRES'       AS table_name, COUNT(*) AS row_count FROM genres
UNION ALL
SELECT 'MOVIE_GENRES' AS table_name, COUNT(*) AS row_count FROM movie_genres
UNION ALL
SELECT 'RATINGS'      AS table_name, COUNT(*) AS row_count FROM ratings;

-- V2. Duplicate Primary Key Check (Expected: 0 rows returned)
SELECT movie_id, COUNT(*) AS dup_count
FROM movies
GROUP BY movie_id
HAVING COUNT(*) > 1;

-- V3. Orphan Foreign Key Check (Expected: 0 orphans)
SELECT COUNT(*) AS orphan_movie_genres_movies
FROM movie_genres mg
LEFT JOIN movies m ON mg.movie_id = m.movie_id
WHERE m.movie_id IS NULL;

SELECT COUNT(*) AS orphan_movie_genres_genres
FROM movie_genres mg
LEFT JOIN genres g ON mg.genre_id = g.genre_id
WHERE g.genre_id IS NULL;

SELECT COUNT(*) AS orphan_ratings_movies
FROM ratings r
LEFT JOIN movies m ON r.movie_id = m.movie_id
WHERE m.movie_id IS NULL;

-- V4. Anti-Double-Counting Proof:
-- Demonstrates why summing revenue across MOVIE_GENRES inflates totals vs MOVIES
SELECT
    (SELECT SUM(revenue_usd) FROM movies)                           AS true_total_revenue_usd,
    (SELECT SUM(m.revenue_usd)
     FROM movies m
     INNER JOIN movie_genres mg ON m.movie_id = mg.movie_id)        AS naive_bridge_sum_inflated_usd,
    (SELECT SUM(m.revenue_usd)
     FROM movies m
     INNER JOIN movie_genres mg ON m.movie_id = mg.movie_id)
      - (SELECT SUM(revenue_usd) FROM movies)                       AS inflation_difference_usd
FROM dual;

-- V5. Exact KPI Reconciliation Check vs Python Pipeline
-- Expected:
--   total_movies       = 4803
--   avg_tmdb_rating    = 6.1718
--   total_revenue_usd  = 395097847444
--   avg_valid_budget   = 37042837.63
--   total_profit_usd   = 260220306821
--   avg_profit_usd     = 80588512.49
SELECT
    COUNT(*)                                                        AS total_movies,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 4) AS avg_tmdb_rating,
    SUM(m.revenue_usd)                                              AS total_revenue_usd,
    ROUND(AVG(CASE WHEN m.has_valid_budget = 1 THEN m.budget_usd END), 2)    AS avg_valid_budget,
    SUM(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd ELSE 0 END)     AS total_profit_usd,
    ROUND(AVG(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd END), 2)  AS avg_profit_usd
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id;

-- V6. Manual Verification of 3 Sample Genres (Action, Drama, Animation)
-- Expected: Action=6.0156 (n=1149), Drama=6.4504 (n=2275), Animation=6.3415 (n=234)
SELECT
    g.genre_name,
    COUNT(*)                                                        AS total_movies,
    SUM(r.has_tmdb_votes)                                           AS rated_movies,
    SUM(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean ELSE 0 END) AS sum_ratings,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 4) AS avg_rating
FROM genres g
INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
INNER JOIN ratings r       ON mg.movie_id = r.movie_id
WHERE g.genre_name IN ('Action', 'Drama', 'Animation')
GROUP BY g.genre_name
ORDER BY g.genre_name;

-- V7. Verify Zero-Revenue & Missing-Budget Movies Never Have Non-Null Profit
SELECT COUNT(*) AS invalid_profit_rows
FROM movies
WHERE (has_valid_budget = 0 OR has_valid_revenue = 0)
  AND profit_usd IS NOT NULL;

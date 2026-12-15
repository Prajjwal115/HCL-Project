-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 05_create_views.sql
-- Purpose   : Reusable Oracle SQL Views optimized for Microsoft Power BI
-- ============================================================================

-- View 1: Denormalized 1-Row-Per-Movie Fact View for Power BI Overview, Box-Office & Ratings Pages
CREATE OR REPLACE VIEW vw_powerbi_movies AS
SELECT
    m.movie_id,
    m.title,
    m.release_date,
    m.release_year,
    m.release_decade,
    m.original_language,
    m.runtime_min,
    m.primary_genre,
    m.genres_pipe,
    m.genre_count,
    m.primary_production_company,
    m.primary_country,
    m.budget_usd,
    m.revenue_usd,
    CASE WHEN m.has_valid_budget = 1 THEN m.budget_usd END          AS budget_clean_usd,
    CASE WHEN m.has_valid_revenue = 1 THEN m.revenue_usd END        AS revenue_clean_usd,
    m.profit_usd,
    m.roi_pct,
    m.has_valid_budget,
    m.has_valid_revenue,
    m.has_valid_financials,
    m.is_profitable,
    m.financial_status,
    r.tmdb_rating,
    r.tmdb_rating_clean,
    r.tmdb_vote_count,
    r.has_tmdb_votes,
    r.popularity,
    r.ml_avg_rating,
    r.ml_rating_10pt,
    r.ml_rating_count,
    r.has_movielens_match
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id;

-- View 2: Genre Attribution Summary View for Power BI Genre Analysis Page
CREATE OR REPLACE VIEW vw_powerbi_genre_analysis AS
SELECT
    g.genre_id,
    g.genre_name,
    COUNT(DISTINCT m.movie_id)                                      AS movie_count,
    SUM(r.has_tmdb_votes)                                           AS rated_movies_count,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 4) AS avg_tmdb_rating,
    ROUND(AVG(r.ml_avg_rating), 4)                                  AS avg_movielens_rating,
    SUM(m.revenue_usd)                                              AS total_revenue_usd,
    ROUND(AVG(CASE WHEN m.has_valid_revenue = 1 THEN m.revenue_usd END), 2) AS avg_valid_revenue_usd,
    ROUND(AVG(CASE WHEN m.has_valid_budget = 1 THEN m.budget_usd END), 2)   AS avg_valid_budget_usd,
    SUM(m.has_valid_financials)                                     AS complete_financials_count,
    SUM(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd ELSE 0 END)  AS total_profit_usd,
    ROUND(AVG(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd END), 2) AS avg_profit_usd,
    ROUND(100 * AVG(CASE WHEN m.has_valid_financials = 1 THEN m.is_profitable END), 2) AS profitability_rate_pct
FROM genres g
INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
INNER JOIN movies m        ON mg.movie_id = m.movie_id
INNER JOIN ratings r       ON m.movie_id = r.movie_id
GROUP BY g.genre_id, g.genre_name;

-- View 3: Year-Wise Performance Trend View for Power BI Time-Series Visuals
CREATE OR REPLACE VIEW vw_powerbi_yearly_trends AS
SELECT
    m.release_year,
    m.release_decade,
    COUNT(*)                                                        AS movie_count,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 4) AS avg_tmdb_rating,
    SUM(m.revenue_usd)                                              AS total_revenue_usd,
    ROUND(AVG(CASE WHEN m.has_valid_revenue = 1 THEN m.revenue_usd END), 2) AS avg_valid_revenue_usd,
    SUM(m.budget_usd)                                               AS total_budget_usd,
    ROUND(AVG(CASE WHEN m.has_valid_budget = 1 THEN m.budget_usd END), 2)   AS avg_valid_budget_usd,
    SUM(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd ELSE 0 END)  AS total_profit_usd,
    ROUND(AVG(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd END), 2) AS avg_profit_usd
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.release_year IS NOT NULL
GROUP BY m.release_year, m.release_decade;

-- View 4: Top Performers & Strategic Outliers View
CREATE OR REPLACE VIEW vw_powerbi_top_cohorts AS
SELECT
    m.movie_id,
    m.title,
    m.release_year,
    m.primary_genre,
    m.budget_usd,
    m.revenue_usd,
    m.profit_usd,
    m.roi_pct,
    r.tmdb_rating_clean                                             AS tmdb_rating,
    r.tmdb_vote_count,
    r.ml_avg_rating,
    RANK() OVER (ORDER BY m.profit_usd DESC NULLS LAST)             AS profit_rank,
    RANK() OVER (ORDER BY m.revenue_usd DESC)                       AS revenue_rank,
    CASE
        WHEN m.has_valid_revenue = 1 AND r.tmdb_rating_clean >= 7.5
             AND r.tmdb_vote_count >= 250 AND m.revenue_usd < 15000000
            THEN 'Hidden Gem'
        WHEN m.revenue_usd >= 300000000 AND r.tmdb_rating_clean <= 6.2
             AND r.has_tmdb_votes = 1
            THEN 'Low-Rated Blockbuster'
        WHEN m.has_valid_financials = 1 AND m.profit_usd > 1000000000
            THEN 'Billion-Dollar Profit Club'
        ELSE 'Standard Release'
    END                                                             AS strategic_segment
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id;

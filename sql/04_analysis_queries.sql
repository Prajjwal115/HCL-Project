-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 04_analysis_queries.sql
-- Purpose   : 16 Production Oracle SQL Queries covering KPIs, Genres, Trends,
--             Profitability, Data Quality Audits, Window Functions & CTEs
-- IMPORTANT : Overall movie financials query MOVIES directly (1 row/movie).
--             Genre breakdowns join via MOVIE_GENRES bridge table using
--             full-membership attribution without inflating global totals.
-- ============================================================================

-- Q1. Total Movies Analyzed & Dataset Completeness Overview
SELECT
    COUNT(*)                                                        AS total_movies,
    SUM(CASE WHEN has_valid_revenue = 1 THEN 1 ELSE 0 END)          AS movies_with_revenue,
    SUM(CASE WHEN has_valid_budget = 1 THEN 1 ELSE 0 END)           AS movies_with_budget,
    SUM(CASE WHEN has_valid_financials = 1 THEN 1 ELSE 0 END)       AS movies_complete_financials,
    ROUND(100 * AVG(has_valid_financials), 2)                       AS pct_complete_financials
FROM movies;

-- Q2. Average Movie Ratings (TMDB Voted vs Raw & MovieLens Cross-Platform)
SELECT
    SUM(CASE WHEN has_tmdb_votes = 1 THEN 1 ELSE 0 END)             AS rated_movies_tmdb,
    ROUND(AVG(CASE WHEN has_tmdb_votes = 1 THEN tmdb_rating_clean END), 4) AS avg_tmdb_rating_clean,
    ROUND(AVG(tmdb_rating), 4)                                      AS avg_tmdb_rating_raw,
    SUM(CASE WHEN has_movielens_match = 1 THEN 1 ELSE 0 END)        AS matched_movielens_movies,
    ROUND(AVG(ml_avg_rating), 4)                                    AS avg_movielens_rating_5pt
FROM ratings;

-- Q3. Total Box-Office Revenue, Average Budget, Total Profit & Average Profit
SELECT
    SUM(revenue_usd)                                                AS total_box_office_revenue_usd,
    ROUND(AVG(CASE WHEN has_valid_revenue = 1 THEN revenue_usd END), 2) AS avg_valid_revenue_usd,
    ROUND(AVG(CASE WHEN has_valid_budget = 1 THEN budget_usd END), 2)   AS avg_valid_budget_usd,
    SUM(CASE WHEN has_valid_financials = 1 THEN profit_usd ELSE 0 END)  AS total_profit_usd,
    ROUND(AVG(CASE WHEN has_valid_financials = 1 THEN profit_usd END), 2) AS avg_profit_usd,
    ROUND(100 * AVG(CASE WHEN has_valid_financials = 1 THEN is_profitable END), 2) AS profitability_rate_pct
FROM movies;

-- Q4. Genre-Wise Movie Counts (Using Bridge Table & LEFT JOIN to include uncategorized)
SELECT
    NVL(g.genre_name, 'Uncategorized')                              AS genre_name,
    COUNT(DISTINCT m.movie_id)                                      AS movie_count,
    ROUND(100 * COUNT(DISTINCT m.movie_id) / (SELECT COUNT(*) FROM movies), 2) AS share_of_catalog_pct
FROM movies m
LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
LEFT JOIN genres g        ON mg.genre_id = g.genre_id
GROUP BY NVL(g.genre_name, 'Uncategorized')
ORDER BY movie_count DESC;

-- Q5. Genre-Wise Average Ratings (With Minimum 50 Rated Films Filter via HAVING)
SELECT
    g.genre_name,
    COUNT(CASE WHEN r.has_tmdb_votes = 1 THEN 1 END)                AS rated_movie_count,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 4) AS avg_tmdb_rating,
    ROUND(AVG(r.ml_avg_rating), 4)                                  AS avg_movielens_rating,
    DENSE_RANK() OVER (
        ORDER BY AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END) DESC
    )                                                               AS rating_rank
FROM genres g
INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
INNER JOIN ratings r       ON mg.movie_id = r.movie_id
GROUP BY g.genre_name
HAVING COUNT(CASE WHEN r.has_tmdb_votes = 1 THEN 1 END) >= 50
ORDER BY avg_tmdb_rating DESC;

-- Q6. Genre-Wise Revenue & Revenue Share (Full-Membership Attribution)
WITH genre_rev AS (
    SELECT
        g.genre_name,
        COUNT(DISTINCT m.movie_id)                                  AS total_movies,
        SUM(m.revenue_usd)                                          AS attributed_revenue_usd,
        ROUND(AVG(CASE WHEN m.has_valid_revenue = 1 THEN m.revenue_usd END), 2) AS avg_valid_revenue_usd
    FROM genres g
    INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
    INNER JOIN movies m        ON mg.movie_id = m.movie_id
    GROUP BY g.genre_name
)
SELECT
    genre_name,
    total_movies,
    attributed_revenue_usd,
    avg_valid_revenue_usd,
    RANK() OVER (ORDER BY attributed_revenue_usd DESC)              AS revenue_rank
FROM genre_rev
ORDER BY attributed_revenue_usd DESC;

-- Q7. Top 10 Movies by Net Profit (Using ROW_NUMBER & Subquery/CTE)
WITH ranked_profit AS (
    SELECT
        m.movie_id,
        m.title,
        m.release_year,
        m.primary_genre,
        m.budget_usd,
        m.revenue_usd,
        m.profit_usd,
        m.roi_pct,
        r.tmdb_rating,
        ROW_NUMBER() OVER (ORDER BY m.profit_usd DESC, m.revenue_usd DESC) AS profit_rn
    FROM movies m
    INNER JOIN ratings r ON m.movie_id = r.movie_id
    WHERE m.has_valid_financials = 1
)
SELECT *
FROM ranked_profit
WHERE profit_rn <= 10
ORDER BY profit_rn;

-- Q8. Top 10 Highest-Rated Movies (Minimum 500 TMDB Votes Threshold)
SELECT *
FROM (
    SELECT
        m.movie_id,
        m.title,
        m.release_year,
        m.primary_genre,
        r.tmdb_rating_clean                                         AS tmdb_rating,
        r.tmdb_vote_count,
        r.ml_avg_rating,
        m.revenue_usd,
        DENSE_RANK() OVER (ORDER BY r.tmdb_rating_clean DESC, r.tmdb_vote_count DESC) AS rating_rank
    FROM movies m
    INNER JOIN ratings r ON m.movie_id = r.movie_id
    WHERE r.tmdb_vote_count >= 500
)
WHERE rating_rank <= 10
ORDER BY rating_rank;

-- Q9. Year-Wise Box-Office Revenue & YoY Growth Using LAG() Window Function
WITH yearly_rev AS (
    SELECT
        release_year,
        COUNT(*)                                                    AS movies_released,
        SUM(revenue_usd)                                            AS total_revenue_usd,
        SUM(CASE WHEN has_valid_financials = 1 THEN profit_usd ELSE 0 END) AS total_profit_usd
    FROM movies
    WHERE release_year BETWEEN 1995 AND 2016
    GROUP BY release_year
)
SELECT
    release_year,
    movies_released,
    total_revenue_usd,
    total_profit_usd,
    LAG(total_revenue_usd) OVER (ORDER BY release_year)             AS prev_year_revenue_usd,
    ROUND(
        100 * (total_revenue_usd - LAG(total_revenue_usd) OVER (ORDER BY release_year))
        / NULLIF(LAG(total_revenue_usd) OVER (ORDER BY release_year), 0),
        2
    )                                                               AS yoy_revenue_growth_pct,
    SUM(total_revenue_usd) OVER (ORDER BY release_year)             AS cumulative_revenue_usd
FROM yearly_rev
ORDER BY release_year;

-- Q10. Year-Wise Movie Releases & Average Rating by Decade
SELECT
    release_decade,
    COUNT(m.movie_id)                                               AS movie_count,
    ROUND(AVG(CASE WHEN r.has_tmdb_votes = 1 THEN r.tmdb_rating_clean END), 3) AS avg_rating,
    SUM(m.revenue_usd)                                              AS decade_revenue_usd,
    ROUND(AVG(CASE WHEN m.has_valid_budget = 1 THEN m.budget_usd END), 0) AS avg_budget_usd
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE release_decade IS NOT NULL
GROUP BY release_decade
ORDER BY release_decade;

-- Q11. Budget Tier versus Revenue & Profitability Comparison (CASE Bucketing)
SELECT
    CASE
        WHEN budget_usd < 5000000    THEN '1. Micro (<$5M)'
        WHEN budget_usd < 25000000   THEN '2. Low ($5M-$25M)'
        WHEN budget_usd < 75000000   THEN '3. Mid ($25M-$75M)'
        WHEN budget_usd < 150000000  THEN '4. High ($75M-$150M)'
        ELSE                              '5. Tentpole ($150M+)'
    END                                                             AS budget_tier,
    COUNT(*)                                                        AS movie_count,
    ROUND(AVG(budget_usd), 0)                                       AS avg_budget_usd,
    ROUND(AVG(revenue_usd), 0)                                      AS avg_revenue_usd,
    ROUND(AVG(profit_usd), 0)                                       AS avg_profit_usd,
    ROUND(100 * AVG(is_profitable), 2)                              AS profitability_rate_pct
FROM movies
WHERE has_valid_financials = 1
GROUP BY
    CASE
        WHEN budget_usd < 5000000    THEN '1. Micro (<$5M)'
        WHEN budget_usd < 25000000   THEN '2. Low ($5M-$25M)'
        WHEN budget_usd < 75000000   THEN '3. Mid ($25M-$75M)'
        WHEN budget_usd < 150000000  THEN '4. High ($75M-$150M)'
        ELSE                              '5. Tentpole ($150M+)'
    END
ORDER BY budget_tier;

-- Q12. Most Profitable Genres (Total Profit, Average Profit, & Profitable Share)
SELECT
    g.genre_name,
    COUNT(CASE WHEN m.has_valid_financials = 1 THEN 1 END)          AS complete_fin_movies,
    SUM(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd ELSE 0 END) AS total_profit_usd,
    ROUND(AVG(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd END), 2) AS avg_profit_usd,
    ROUND(100 * AVG(CASE WHEN m.has_valid_financials = 1 THEN m.is_profitable END), 2) AS profitable_rate_pct,
    RANK() OVER (
        ORDER BY AVG(CASE WHEN m.has_valid_financials = 1 THEN m.profit_usd END) DESC NULLS LAST
    )                                                               AS avg_profit_rank
FROM genres g
INNER JOIN movie_genres mg ON g.genre_id = mg.genre_id
INNER JOIN movies m        ON mg.movie_id = m.movie_id
GROUP BY g.genre_name
HAVING COUNT(CASE WHEN m.has_valid_financials = 1 THEN 1 END) >= 20
ORDER BY avg_profit_usd DESC;

-- Q13. Audit: Movies with Missing/Zero Budget (Flagged, Never Treated as $0 Cost)
SELECT
    financial_status,
    COUNT(*)                                                        AS movie_count,
    SUM(revenue_usd)                                                AS reported_revenue_usd,
    ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM movies), 2)        AS pct_of_total
FROM movies
WHERE has_valid_budget = 0
GROUP BY financial_status
ORDER BY movie_count DESC;

-- Q14. Audit: Movies with Zero Revenue (Flagged, Never Treated as Profitable)
SELECT
    m.movie_id,
    m.title,
    m.release_year,
    m.primary_genre,
    m.budget_usd,
    m.revenue_usd,
    m.financial_status,
    r.tmdb_rating
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.has_valid_revenue = 0
ORDER BY m.budget_usd DESC
FETCH FIRST 20 ROWS ONLY;

-- Q15. Rating Tier versus Box-Office Revenue Comparison
SELECT
    CASE
        WHEN r.tmdb_rating_clean < 5.0 THEN '1. Below 5.0'
        WHEN r.tmdb_rating_clean < 6.0 THEN '2. 5.0 - 5.9'
        WHEN r.tmdb_rating_clean < 7.0 THEN '3. 6.0 - 6.9'
        WHEN r.tmdb_rating_clean < 8.0 THEN '4. 7.0 - 7.9'
        ELSE                                '5. 8.0+'
    END                                                             AS rating_tier,
    COUNT(*)                                                        AS movie_count,
    ROUND(AVG(m.revenue_usd), 0)                                    AS avg_valid_revenue_usd,
    ROUND(AVG(m.profit_usd), 0)                                     AS avg_profit_usd,
    ROUND(AVG(r.tmdb_vote_count), 0)                                AS avg_vote_count
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.has_valid_revenue = 1
  AND r.has_tmdb_votes = 1
GROUP BY
    CASE
        WHEN r.tmdb_rating_clean < 5.0 THEN '1. Below 5.0'
        WHEN r.tmdb_rating_clean < 6.0 THEN '2. 5.0 - 5.9'
        WHEN r.tmdb_rating_clean < 7.0 THEN '3. 6.0 - 6.9'
        WHEN r.tmdb_rating_clean < 8.0 THEN '4. 7.0 - 7.9'
        ELSE                                '5. 8.0+'
    END
ORDER BY rating_tier;

-- Q16. Strategic Outliers: Hidden Gems (High Rating, Low Revenue) & Low-Rated Blockbusters
SELECT
    'Hidden Gem (Rating>=7.5, Rev<$15M)'                            AS cohort,
    m.title,
    m.release_year,
    r.tmdb_rating_clean                                             AS tmdb_rating,
    r.tmdb_vote_count,
    m.revenue_usd,
    m.profit_usd
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.has_valid_revenue = 1
  AND r.tmdb_rating_clean >= 7.5
  AND r.tmdb_vote_count >= 250
  AND m.revenue_usd < 15000000
UNION ALL
SELECT
    'Low-Rated Blockbuster (Rev>=$300M, Rating<=6.2)'               AS cohort,
    m.title,
    m.release_year,
    r.tmdb_rating_clean                                             AS tmdb_rating,
    r.tmdb_vote_count,
    m.revenue_usd,
    m.profit_usd
FROM movies m
INNER JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.revenue_usd >= 300000000
  AND r.tmdb_rating_clean <= 6.2
  AND r.has_tmdb_votes = 1
ORDER BY cohort, revenue_usd DESC;

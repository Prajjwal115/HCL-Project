-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 03_load_data.sql
-- Purpose   : Load cleaned CSV datasets into Oracle tables (MOVIES, GENRES,
--             MOVIE_GENRES, RATINGS) via SQLcl, SQL Developer, or SQL*Loader
-- ============================================================================

/*
------------------------------------------------------------------------------
OPTION A (RECOMMENDED): ORACLE SQLcl "LOAD" COMMAND (Fastest & Easiest)
------------------------------------------------------------------------------
1. Open Oracle SQLcl and connect to your PDB (e.g., FREEPDB1 or XEPDB1):
   sql hr/your_password@localhost:1521/FREEPDB1

2. Run the DDL scripts first:
   @sql/01_create_tables.sql
   @sql/02_create_constraints.sql

3. Set date format for ISO-8601 CSV dates and load tables in FK order:
   ALTER SESSION SET NLS_DATE_FORMAT = 'YYYY-MM-DD';
   SET LOADFORMAT CSV

   -- Load GENRES (20 rows)
   LOAD genres data/processed/genres.csv

   -- Load MOVIES via staging table to map True/False booleans -> 1/0
   -- (See staging DML block below, or use SQL Developer Import Wizard)

------------------------------------------------------------------------------
OPTION B: ORACLE SQL DEVELOPER GUI IMPORT WIZARD (Zero CLI required)
------------------------------------------------------------------------------
1. Right-click Tables -> Import Data...
2. Load in strict parent-to-child order:
   Step 1: data/processed/genres.csv          -> GENRES
   Step 2: data/processed/movies_cleaned.csv  -> MOVIES_STG (or MOVIES with column mapping)
   Step 3: data/processed/movie_genres.csv    -> MOVIE_GENRES
   Step 4: data/processed/ratings_summary.csv -> RATINGS_STG (or RATINGS)
3. Set Date Format = YYYY-MM-DD during column definition.

------------------------------------------------------------------------------
OPTION C: SQL*LOADER (sqlldr) CONTROL FILE EXAMPLE FOR MOVIES
------------------------------------------------------------------------------
LOAD DATA
INFILE 'data/processed/movies_cleaned.csv'
BADFILE 'movies_load.bad'
DISCARDFILE 'movies_load.dsc'
INTO TABLE movies
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  movie_id, title, original_title,
  release_date DATE "YYYY-MM-DD" NULLIF release_date=BLANKS,
  release_year, release_month, release_decade,
  status, original_language, runtime_min,
  has_valid_runtime "CASE WHEN UPPER(:has_valid_runtime)='TRUE' THEN 1 ELSE 0 END",
  genres_pipe, primary_genre, genre_count,
  primary_production_company, production_company_count, primary_country,
  budget_usd, revenue_usd,
  budget_clean_usd FILLER, revenue_clean_usd FILLER,
  profit_usd, roi_pct,
  is_zero_budget FILLER, is_zero_revenue FILLER,
  has_valid_budget "CASE WHEN UPPER(:has_valid_budget)='TRUE' THEN 1 ELSE 0 END",
  has_valid_revenue "CASE WHEN UPPER(:has_valid_revenue)='TRUE' THEN 1 ELSE 0 END",
  has_valid_financials "CASE WHEN UPPER(:has_valid_financials)='TRUE' THEN 1 ELSE 0 END",
  is_profitable "CASE WHEN UPPER(:is_profitable)='TRUE' THEN 1 WHEN UPPER(:is_profitable)='FALSE' THEN 0 ELSE NULL END",
  financial_status,
  tmdb_rating FILLER, tmdb_rating_clean FILLER, tmdb_vote_count FILLER,
  has_tmdb_votes FILLER, popularity FILLER, is_duplicate_title_year FILLER,
  tagline FILLER, homepage FILLER
)
*/

-- ============================================================================
-- STAGING-TO-TARGET DML PATTERN (If loading raw CSVs into staging tables)
-- ============================================================================
-- Example: Normalize empty strings, verify referential integrity, and commit
-- after loading via SQL Developer / SQLcl.

-- Verify row counts immediately after import:
SELECT 'GENRES'       AS table_name, COUNT(*) AS row_count FROM genres
UNION ALL
SELECT 'MOVIES'       AS table_name, COUNT(*) AS row_count FROM movies
UNION ALL
SELECT 'MOVIE_GENRES' AS table_name, COUNT(*) AS row_count FROM movie_genres
UNION ALL
SELECT 'RATINGS'      AS table_name, COUNT(*) AS row_count FROM ratings;

-- Sample DML audit: Flag any movies loaded without genres (expected: 28)
SELECT COUNT(*) AS movies_without_genres
FROM movies m
LEFT JOIN movie_genres mg ON m.movie_id = mg.movie_id
WHERE mg.movie_id IS NULL;

COMMIT;

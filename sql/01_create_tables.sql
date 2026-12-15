-- ============================================================================
-- Project 22: Movie Ratings and Box-Office Analysis
-- Script    : 01_create_tables.sql
-- Purpose   : Create normalized Oracle Database schema (3NF + Bridge Table)
-- Dialect   : Oracle SQL (19c / 21c XE / 23ai Free)
-- ============================================================================

-- Optional cleanup for idempotent re-runs
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_powerbi_top_cohorts';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_powerbi_yearly_trends';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_powerbi_genre_analysis';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_powerbi_movies';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

BEGIN EXECUTE IMMEDIATE 'DROP TABLE movie_genres CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE ratings CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE genres CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE movies CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- 1. Core Entity: MOVIES (1 row per unique TMDB movie; prevents financial double-counting)
CREATE TABLE movies (
    movie_id                   NUMBER(10)      NOT NULL,
    title                      VARCHAR2(300)   NOT NULL,
    original_title             VARCHAR2(300),
    release_date               DATE,
    release_year               NUMBER(4),
    release_month              NUMBER(2),
    release_decade             NUMBER(4),
    status                     VARCHAR2(40)    DEFAULT 'Released' NOT NULL,
    original_language          VARCHAR2(16)    DEFAULT 'unknown' NOT NULL,
    runtime_min                NUMBER(6, 1),
    has_valid_runtime          NUMBER(1)       DEFAULT 0 NOT NULL,
    genres_pipe                VARCHAR2(300),
    primary_genre              VARCHAR2(60)    DEFAULT 'Unknown' NOT NULL,
    genre_count                NUMBER(3)       DEFAULT 0 NOT NULL,
    primary_production_company VARCHAR2(200)   DEFAULT 'Unknown',
    production_company_count   NUMBER(3)       DEFAULT 0,
    primary_country            VARCHAR2(20)    DEFAULT 'Unknown',
    budget_usd                 NUMBER(15, 0)   DEFAULT 0 NOT NULL,
    revenue_usd                NUMBER(15, 0)   DEFAULT 0 NOT NULL,
    profit_usd                 NUMBER(16, 0),
    roi_pct                    NUMBER(14, 2),
    has_valid_budget           NUMBER(1)       DEFAULT 0 NOT NULL,
    has_valid_revenue          NUMBER(1)       DEFAULT 0 NOT NULL,
    has_valid_financials       NUMBER(1)       DEFAULT 0 NOT NULL,
    is_profitable              NUMBER(1),
    financial_status           VARCHAR2(40)    NOT NULL,
    created_at                 TIMESTAMP       DEFAULT SYSTIMESTAMP NOT NULL
);

-- 2. Dimension Table: GENRES
CREATE TABLE genres (
    genre_id                   NUMBER(10)      NOT NULL,
    genre_name                 VARCHAR2(60)    NOT NULL
);

-- 3. Bridge Table: MOVIE_GENRES (Resolves Many-to-Many Movie <-> Genre relationship)
CREATE TABLE movie_genres (
    movie_id                   NUMBER(10)      NOT NULL,
    genre_id                   NUMBER(10)      NOT NULL,
    genre_name                 VARCHAR2(60)    NOT NULL,
    genre_order                NUMBER(2)       NOT NULL
);

-- 4. Ratings Table: RATINGS (Cross-platform TMDB + MovieLens audience scores)
CREATE TABLE ratings (
    movie_id                   NUMBER(10)      NOT NULL,
    tmdb_rating                NUMBER(4, 2),
    tmdb_rating_clean          NUMBER(4, 2),
    tmdb_vote_count            NUMBER(10)      DEFAULT 0 NOT NULL,
    has_tmdb_votes             NUMBER(1)       DEFAULT 0 NOT NULL,
    popularity                 NUMBER(12, 6),
    movielens_movie_id         NUMBER(10),
    imdb_id                    VARCHAR2(20),
    ml_avg_rating              NUMBER(6, 4),
    ml_rating_10pt             NUMBER(6, 3),
    ml_rating_count            NUMBER(10)      DEFAULT 0 NOT NULL,
    ml_rating_std              NUMBER(6, 4),
    has_movielens_match        NUMBER(1)       DEFAULT 0 NOT NULL
);

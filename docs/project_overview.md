# Project Overview

## 1. Problem Statement
Film studios, distributors, and streaming platforms commit tens to hundreds of millions of dollars per feature release, yet box-office outcomes and critical/audience reception frequently diverge. Without unified data cleaning—particularly separating true zero/missing budgets and revenues from commercial losses and normalizing multi-genre assignments—analysts risk miscalculating profitability, double-counting revenue across genres, and misallocating capital.

## 2. Project Objectives
1. Build a reproducible Python ETL and EDA pipeline over real public movie datasets (`TMDB 5000` + `MovieLens ml-latest-small`).
2. Identify the highest-rated, highest-grossing, and most profitable movies using transparent financial rules.
3. Evaluate genre-wise popularity, average audience ratings, revenue, and profitability without double-counting multi-genre films.
4. Analyze longitudinal box-office trends by release year and decade.
5. Quantify statistical relationships between audience ratings, vote counts, production budgets, runtime, and revenue.
6. Surface strategic outlier cohorts: **Hidden Gems** (high ratings, modest revenue) and **Low-Rated Blockbusters** (high revenue, weak ratings).
7. Deliver a normalized Oracle SQL analytical warehouse, Power BI semantic model & DAX specification, IEEE SRS, academic presentation (PPTX/PDF), and live GitHub Pages site.

## 3. Core Research Questions
1. Do higher audience ratings reliably translate into higher box-office revenue?
2. How strongly does production budget predict gross revenue vs. audience appreciation?
3. Which genres generate the highest total revenue vs. highest average profit per film?
4. How have release volumes, budgets, revenues, and ratings evolved from 1980 to 2016?
5. Which films outperform or underperform relative to their audience score?

## 4. Project Scope
- **Catalog Size:** `4,803` films (`1916–2017`) enriched with `100,836` MovieLens user ratings (`3,535` matched films).
- **In Scope:** Data cleaning, multi-genre bridge normalization, financial completeness flagging, descriptive/correlational EDA, Oracle SQL DDL/DML/Views, Power BI DAX/layout blueprint, PPTX/PDF deck, and GitHub Pages deployment.
- **Out of Scope:** Inflation adjustment, proprietary P&A (marketing) spend, and streaming/home-video revenue (unavailable in public TMDB/MovieLens exports).

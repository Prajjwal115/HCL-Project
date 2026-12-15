# Power BI DAX Measures Specification

Create a dedicated Measure Table (`_Measures`) in Power BI Desktop (`Home -> Enter Data -> _Measures`) and place every measure below inside it. All formulas reconcile **100%** with Python (`src/analysis.py`) and Oracle SQL (`sql/04_analysis_queries.sql`).

## Core Executive Measures

```dax
Total Movies =
DISTINCTCOUNT(movies_cleaned[movie_id])
```

```dax
Average Rating =
CALCULATE(
    AVERAGE(movies_cleaned[tmdb_rating_clean]),
    movies_cleaned[has_tmdb_votes] = TRUE()
)
```

```dax
Average MovieLens Rating =
CALCULATE(
    AVERAGE(movies_cleaned[ml_avg_rating]),
    movies_cleaned[has_movielens_match] = TRUE()
)
```

```dax
Total Revenue =
SUM(movies_cleaned[revenue_usd])
```

```dax
Average Valid Revenue =
CALCULATE(
    AVERAGE(movies_cleaned[revenue_clean_usd]),
    movies_cleaned[has_valid_revenue] = TRUE()
)
```

```dax
Total Budget =
SUM(movies_cleaned[budget_usd])
```

```dax
Average Valid Budget =
CALCULATE(
    AVERAGE(movies_cleaned[budget_clean_usd]),
    movies_cleaned[has_valid_budget] = TRUE()
)
```

```dax
Total Profit =
CALCULATE(
    SUM(movies_cleaned[profit_usd]),
    movies_cleaned[has_valid_financials] = TRUE()
)
```

```dax
Average Profit =
CALCULATE(
    AVERAGE(movies_cleaned[profit_usd]),
    movies_cleaned[has_valid_financials] = TRUE()
)
```

```dax
Profitability Rate % =
VAR CompleteCount =
    CALCULATE(
        DISTINCTCOUNT(movies_cleaned[movie_id]),
        movies_cleaned[has_valid_financials] = TRUE()
    )
VAR ProfitableCount =
    CALCULATE(
        DISTINCTCOUNT(movies_cleaned[movie_id]),
        movies_cleaned[has_valid_financials] = TRUE(),
        movies_cleaned[profit_usd] > 0
    )
RETURN
DIVIDE(ProfitableCount, CompleteCount, 0)
```

## Genre & Time-Intelligence Measures (Bridge-Safe)

> Note: If `movies_cleaned <-> movie_genres` uses **Single** cross-filtering (`movies_cleaned` -> `movie_genres`), wrap genre measures in `CROSSFILTER` so genre axis/slicers filter `movies_cleaned` cleanly without double-counting totals.

```dax
Genre-wise Revenue =
CALCULATE(
    [Total Revenue],
    CROSSFILTER(movie_genres[movie_id], movies_cleaned[movie_id], BOTH)
)
```

```dax
Genre-wise Average Rating =
CALCULATE(
    [Average Rating],
    CROSSFILTER(movie_genres[movie_id], movies_cleaned[movie_id], BOTH)
)
```

```dax
Genre-wise Movie Count =
CALCULATE(
    DISTINCTCOUNT(movie_genres[movie_id]),
    CROSSFILTER(movie_genres[movie_id], movies_cleaned[movie_id], BOTH)
)
```

```dax
Genre-wise Average Profit =
CALCULATE(
    [Average Profit],
    CROSSFILTER(movie_genres[movie_id], movies_cleaned[movie_id], BOTH)
)
```

```dax
Year-wise Revenue =
CALCULATE(
    [Total Revenue],
    NOT(ISBLANK(movies_cleaned[release_year]))
)
```

```dax
YoY Revenue Growth % =
VAR CurrentYearRev = [Year-wise Revenue]
VAR PrevYearRev =
    CALCULATE(
        [Year-wise Revenue],
        FILTER(
            ALL(movies_cleaned[release_year]),
            movies_cleaned[release_year] = MAX(movies_cleaned[release_year]) - 1
        )
    )
RETURN
DIVIDE(CurrentYearRev - PrevYearRev, PrevYearRev)
```

## Expected Baseline Reconciliation Values (Unfiltered)

| DAX Measure | Expected Value |
| :--- | :--- |
| `[Total Movies]` | `4,803` |
| `[Average Rating]` | `6.17` (`6.1718`) |
| `[Total Revenue]` | `$395,097,847,444` (`$395.10B`) |
| `[Average Valid Budget]` | `$37,042,838` (`$37.04M`) |
| `[Total Profit]` | `$260,220,306,821` (`$260.22B`) |
| `[Average Profit]` | `$80,588,512` (`$80.59M`) |
| `[Profitability Rate %]` | `75.50%` (`2,438 / 3,229`) |

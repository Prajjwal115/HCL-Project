# Oracle SQL Documentation (`sql/`)

## 1. Script Execution Order

| Order | Script | Purpose |
| :---: | :--- | :--- |
| 1 | `sql/01_create_tables.sql` | Idempotently drops and creates `MOVIES`, `GENRES`, `MOVIE_GENRES`, `RATINGS`. |
| 2 | `sql/02_create_constraints.sql` | Adds PKs, FKs, Unique keys, Check constraints, and 6 B-tree indexes. |
| 3 | `sql/03_load_data.sql` | Documents SQLcl `LOAD`, SQL Developer Import Wizard, and SQL*Loader `.ctl` templates + post-load checks. |
| 4 | `sql/04_analysis_queries.sql` | 16 production analytical queries (`GROUP BY`, `HAVING`, `INNER/LEFT JOIN`, `CASE`, CTEs, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, `SUM() OVER`). |
| 5 | `sql/05_create_views.sql` | Creates 4 reusable Power BI views (`vw_powerbi_movies`, `vw_powerbi_genre_analysis`, `vw_powerbi_yearly_trends`, `vw_powerbi_top_cohorts`). |
| 6 | `sql/06_validation_queries.sql` | 7 reconciliation & integrity audits proving zero orphan FKs, zero double-counting, and Python parity. |

## 2. Running in Oracle SQLcl / SQL*Plus
```sql
-- Connect to your pluggable database (e.g., FREEPDB1 or XEPDB1)
sql hr/password@localhost:1521/FREEPDB1

@sql/01_create_tables.sql
@sql/02_create_constraints.sql
-- Import CSVs following instructions in sql/03_load_data.sql
@sql/04_analysis_queries.sql
@sql/05_create_views.sql
@sql/06_validation_queries.sql
```

## 3. Key SQL Design Highlights
- **Zero Financial Double-Counting (Q3, V4):** Overall revenue (`$395,097,847,444`) and profit (`$260,220,306,821`) always aggregate `MOVIES` directly; `V4` explicitly demonstrates how naive joins with `MOVIE_GENRES` inflate sums by ~2.9x.
- **Window Functions (Q7–Q9):** Uses `LAG()` for YoY revenue growth, running `SUM() OVER` for cumulative box office, and `ROW_NUMBER()` / `DENSE_RANK()` for tie-safe Top 10 rankings.

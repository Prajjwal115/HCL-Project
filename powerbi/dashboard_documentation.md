# Power BI Dashboard Blueprint & Build Specification

**Theme:** Dark Cinematic (`powerbi/cinematic_theme.json`) — Obsidian `#0B0F19` canvas, Deep Navy `#131B2E` visual cards, Gold `#E5B842` primary KPIs, Cyan `#38BDF8` secondary metrics, Emerald `#10B981` profit indicators, Crimson `#F43F5E` loss alerts.

---

## Global Header & Persistent Slicers (Synced Across All 4 Pages)

Place a sleek top filter bar (`height: 80px`) on all 4 pages using `View -> Sync slicers`:
1. **Year Slicer:** `movies_cleaned[release_year]` (Between / Range slider, e.g., `1916–2017`).
2. **Genre Slicer:** `genres[genre_name]` (Dropdown with Search enabled; multi-select).
3. **Rating Slicer:** `movies_cleaned[tmdb_rating_clean]` (Numeric Range slider `0.0–10.0`).
4. **Movie Title Search:** `movies_cleaned[title]` (Dropdown with Search enabled or Text Filter visual).
5. **Financial Status Filter (Optional Page Filter):** `movies_cleaned[financial_status]` so users can isolate `Complete Financials` (`3,229` movies) during financial drill-downs.

---

## Page 1: MOVIE INDUSTRY OVERVIEW

- **Top KPI Card Row (5 Cards):**
  1. `Total Movies` (`4,803`)
  2. `Average Rating` (`6.17`)
  3. `Total Revenue` (`$395.10B`)
  4. `Average Valid Budget` (`$37.04M`)
  5. `Total Profit` (`$260.22B`)
- **Visual 1 (Left, 65% width): Year-Wise Revenue & Release Volume**
  - Visual Type: *Line and clustered column chart*
  - X-Axis: Drill-down hierarchy `release_decade` -> `release_year` -> `release_month`
  - Column Y-Axis: `[Total Movies]`
  - Line Y-Axis: `[Year-wise Revenue]`
- **Visual 2 (Right, 35% width): Genre Distribution**
  - Visual Type: *Clustered bar chart*
  - Y-Axis: `genres[genre_name]`
  - X-Axis: `[Genre-wise Movie Count]`
  - Tooltip: `[Genre-wise Average Rating]`, `[Genre-wise Revenue]`
- **Visual 3 (Bottom): Financial Data Completeness Breakdown**
  - Visual Type: *100% Stacked bar or Donut chart*
  - Legend: `movies_cleaned[financial_status]` (`Complete Financials`: 3,229; `Missing Both`: 890; `Missing Revenue Only`: 537; `Missing Budget Only`: 147).

---

## Page 2: GENRE ANALYSIS

- **Visual 1 (Top Left): Genre-Wise Average Rating**
  - Visual Type: *Clustered bar chart* (sorted descending by `[Genre-wise Average Rating]`, History `6.72`, War `6.71`, Documentary `6.66`, Drama `6.45`).
- **Visual 2 (Top Right): Genre-Wise Box-Office Revenue**
  - Visual Type: *Clustered bar chart* (Y: `genres[genre_name]`, X: `[Genre-wise Revenue]`, Adventure `$164.84B`, Action `$162.96B`, Comedy `$122.76B`).
- **Visual 3 (Bottom Left): Movie Count by Genre**
  - Visual Type: *Treemap* (`genres[genre_name]`, Values: `[Genre-wise Movie Count]`).
- **Visual 4 (Bottom Right): Genre Comparison Matrix (Volume vs. Rating vs. Avg Profit)**
  - Visual Type: *Scatter chart*
  - Details: `genres[genre_name]`
  - X-Axis: `[Genre-wise Average Rating]`
  - Y-Axis: `[Genre-wise Average Profit]`
  - Size: `[Genre-wise Movie Count]`

---

## Page 3: BOX-OFFICE PERFORMANCE

- **Visual 1 (Top Left): Top 10 Movies by Net Profit**
  - Visual Type: *Clustered bar chart* (Y: `movies_cleaned[title]`, X: `[Total Profit]`, Visual-level filter: Top N = 10 by `[Total Profit]`).
- **Visual 2 (Top Right): Budget vs. Revenue Comparison**
  - Visual Type: *Scatter chart*
  - Details: `movies_cleaned[title]`
  - X-Axis: `movies_cleaned[budget_clean_usd]`
  - Y-Axis: `movies_cleaned[revenue_clean_usd]`
  - Legend: `movies_cleaned[is_profitable]` (`True` = Emerald, `False` = Crimson)
  - Filter: `has_valid_financials = TRUE()`
  - Analytics Pane: Add Constant/Ratio diagonal reference line where applicable.
- **Visual 3 (Bottom Left): Top 10 Highest-Grossing Movies**
  - Visual Type: *Table / Bar Chart* (`title`, `release_year`, `primary_genre`, `revenue_usd`, `budget_usd`, `profit_usd`).
- **Visual 4 (Bottom Right): Profitability Rate & ROI by Budget Tier**
  - Visual Type: *Clustered column chart* using calculated column `Budget Tier` (`Micro <$5M` to `Tentpole $150M+`) vs `[Profitability Rate %]` and `[Average Profit]`.

---

## Page 4: RATINGS ANALYSIS

- **Visual 1 (Top Left): TMDB Rating Distribution**
  - Visual Type: *Clustered column chart* using binned `tmdb_rating_clean` (`0.5` bin width) vs `[Total Movies]`.
- **Visual 2 (Top Right): Top-Rated Movies (Minimum 500 Votes)**
  - Visual Type: *Table visual* filtered to `tmdb_vote_count >= 500`, sorted by `tmdb_rating_clean DESC` (`The Shawshank Redemption 8.5`, `The Godfather 8.4`, `Fight Club 8.3`, etc.).
- **Visual 3 (Bottom Left): Rating vs. Revenue Quadrant**
  - Visual Type: *Scatter chart* (X: `tmdb_rating_clean`, Y: `revenue_clean_usd`, Size: `tmdb_vote_count`, Details: `title`, Tooltips: `ml_avg_rating`, `profit_usd`) with constant reference lines at `X = 7.5` and `Y = $300M`.
- **Visual 4 (Bottom Right): Ratings by Genre & Decade**
  - Visual Type: *Matrix / Heatmap* (Rows: `genres[genre_name]`, Columns: `movies_cleaned[release_decade]`, Values: `[Genre-wise Average Rating]`, conditional background color scale).

---

## Step-by-Step Build Instructions in Power BI Desktop

1. Open **Power BI Desktop** (64-bit) -> `Get Data -> Text/CSV` -> import `movies_cleaned.csv`, `genres.csv`, `movie_genres.csv`, and `ratings_summary.csv`.
2. In **Model View**, confirm the `1:Many` relationships specified in `powerbi/data_model.md`.
3. Go to **View -> Themes -> Browse for themes** and select `powerbi/cinematic_theme.json`.
4. Create the `_Measures` table and paste all DAX measures from `powerbi/dax_measures.md`.
5. Build Pages 1–4 following the visual specifications above and verify the Overview KPI cards match: `4,803` movies | `6.17` avg rating | `$395.10B` revenue | `$37.04M` avg valid budget | `$260.22B` profit.
6. Save as `powerbi/Movie_Ratings_Box_Office_Dashboard.pbix`.

# Visualizations Guide (`assets/charts/`)

All 10 charts are generated programmatically by `src/visualizations.py` at `220 DPI` in a cohesive Dark Cinematic theme (`#0B0F19` canvas, `#E5B842` gold, `#38BDF8` cyan, `#10B981` emerald, `#F43F5E` crimson):

1. **[01_rating_distribution.png](../assets/charts/01_rating_distribution.png)** — Histogram + KDE of `4,741` rated TMDB films (`Mean = 6.17`, `Median = 6.20`).
2. **[02_revenue_budget_distribution.png](../assets/charts/02_revenue_budget_distribution.png)** — Log10 distributions of valid box-office revenue (`n = 3,376`) and valid production budgets (`n = 3,766`).
3. **[03_genre_movie_count_and_rating.png](../assets/charts/03_genre_movie_count_and_rating.png)** — Top 15 genres by catalog volume (Drama `2,297`, Comedy `1,722`, Thriller `1,274`) paired with average rating lollipop dots (History `6.72`, Drama `6.45`, Horror `5.69`).
4. **[04_genre_revenue_and_profit.png](../assets/charts/04_genre_revenue_and_profit.png)** — Top 12 genres by attributed revenue (Adventure `$164.8B`, Action `$163.0B`) vs. average net profit per complete-financial film (Animation `$198.1M`, Adventure `$170.7M`).
5. **[05_yearly_box_office_trends.png](../assets/charts/05_yearly_box_office_trends.png)** — Dual-axis longitudinal view (1980–2016) of total revenue (peaking at `$24.14B` in 2012) and annual release volume (peaking at `247` in 2009).
6. **[06_budget_vs_revenue_scatter.png](../assets/charts/06_budget_vs_revenue_scatter.png)** — Complete-financial scatter (`n = 3,229`) with break-even diagonal (`Revenue = Budget`), emerald profitable vs. crimson loss points, and *Avatar* / *Titanic* / *The Avengers* / *Jurassic World* callouts.
7. **[07_rating_vs_revenue_quadrants.png](../assets/charts/07_rating_vs_revenue_quadrants.png)** — Rating vs. Revenue scatter colored by `log(vote_count + 1)`, highlighting `$300M+` blockbusters and `7.5+` critical favorites.
8. **[08_top10_profit_movies.png](../assets/charts/08_top10_profit_movies.png)** — Top 10 net profit leaders from *Avatar* (`$2.55B`) to *Iron Man 3* (`$1.02B`) annotated with TMDB ratings.
9. **[09_runtime_vs_rating_and_era.png](../assets/charts/09_runtime_vs_rating_and_era.png)** — Runtime vs. rating regression (`r = 0.3616`) alongside decade-wise average valid revenue growth (`1950s–2010s`).
10. **[10_correlation_heatmap.png](../assets/charts/10_correlation_heatmap.png)** — 8×8 correlation matrix linking TMDB Rating, TMDB Votes, MovieLens Rating, Budget, Revenue, Profit, Runtime, and Popularity.

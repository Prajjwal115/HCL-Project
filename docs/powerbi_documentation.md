# Power BI Documentation

Full Power BI semantic model, DAX measure library, theme JSON, and 4-page layout blueprints are stored in `powerbi/`:

- [powerbi/data_model.md](../powerbi/data_model.md) — Star/bridge relationships (`movies_cleaned`, `ratings_summary`, `genres`, `movie_genres`) and anti-double-counting filter rules.
- [powerbi/dax_measures.md](../powerbi/dax_measures.md) — Complete DAX definitions (`Total Movies`, `Average Rating`, `Total Revenue`, `Total Budget`, `Total Profit`, `Average Profit`, `Genre-wise Revenue`, `Genre-wise Average Rating`, `Year-wise Revenue`, `YoY Revenue Growth %`).
- [powerbi/dashboard_documentation.md](../powerbi/dashboard_documentation.md) — Detailed 4-page specification (*Movie Industry Overview*, *Genre Analysis*, *Box-Office Performance*, *Ratings Analysis*), global synced slicers, drill-down hierarchies, and step-by-step build instructions.
- [powerbi/cinematic_theme.json](../powerbi/cinematic_theme.json) — Importable Dark Cinematic Gold & Obsidian Power BI JSON theme.

> **Environment Note:** Power BI Desktop is not pre-installed on the development workstation, so no synthetic `.pbix` binary was created. Installing Power BI Desktop (see [Installation Guide](installation_guide.md)) and following `powerbi/dashboard_documentation.md` builds the reconciled `.pbix` directly from `data/processed/*.csv` or `sql/05_create_views.sql`.

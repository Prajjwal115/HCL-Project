"""End-to-end execution pipeline for Movie Ratings and Box-Office Analysis."""

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from analysis import compute_genre_metrics, compute_yearly_trends, run_analysis
from data_cleaning import clean_movies_data
from data_loading import CHARTS_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, run_loading
from data_merging import merge_movies_and_ratings
from eda import run_eda
from visualizations import generate_all_charts


def _json_default(obj: Any) -> Any:
    """Serialize numpy/pandas scalar types cleanly for JSON export."""
    if pd.isna(obj):
        return None
    if hasattr(obj, "item"):
        return obj.item()
    return str(obj)


def run_pipeline() -> Dict[str, Any]:
    """Execute loading, cleaning, merging, EDA, analysis, chart generation, and artifact export."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/6] Loading raw datasets...")
    movies_raw, ratings_raw, links_raw, loading_diagnostics = run_loading()

    print("[2/6] Cleaning movie records and normalizing genre bridge tables...")
    movies_cleaned, genres_df, movie_genres_df, cleaning_log = clean_movies_data(movies_raw)

    print("[3/6] Merging TMDB movies with MovieLens user ratings...")
    movies_final, ratings_table_df, merge_report = merge_movies_and_ratings(
        movies_cleaned, ratings_raw, links_raw
    )

    # Save processed CSVs for Python, Oracle SQL, Power BI, and website downloads
    movies_out = movies_final.copy()
    movies_out["release_date"] = movies_out["release_date"].dt.strftime("%Y-%m-%d")
    movies_out.to_csv(PROCESSED_DATA_DIR / "movies_cleaned.csv", index=False)
    genres_df.to_csv(PROCESSED_DATA_DIR / "genres.csv", index=False)
    movie_genres_df.to_csv(PROCESSED_DATA_DIR / "movie_genres.csv", index=False)
    ratings_table_df.to_csv(PROCESSED_DATA_DIR / "ratings_summary.csv", index=False)

    print("[4/6] Running Exploratory Data Analysis...")
    eda_results = run_eda(movies_final)

    print("[5/6] Computing KPIs, genre metrics, yearly trends, and notable cohorts...")
    analysis_results = run_analysis(movies_final, movie_genres_df, min_votes=500)
    genre_df = compute_genre_metrics(movies_final, movie_genres_df)
    yearly_df = compute_yearly_trends(movies_final)

    print("[6/6] Generating 10 cinematic Matplotlib/Seaborn charts...")
    chart_paths = generate_all_charts(movies_final, genre_df, yearly_df, CHARTS_DIR)

    # Manual audit verification data for 3 genres & top 10 profit movies
    audit_genres = {}
    for g in ["Action", "Drama", "Animation"]:
        g_ids = movie_genres_df.loc[movie_genres_df["genre_name"] == g, "movie_id"]
        sub = movies_final[movies_final["movie_id"].isin(g_ids) & movies_final["has_tmdb_votes"]]
        audit_genres[g] = {
            "total_movies": int(len(g_ids)),
            "rated_movies": int(len(sub)),
            "sum_ratings": round(float(sub["tmdb_rating_clean"].sum()), 4),
            "manual_avg_rating": round(float(sub["tmdb_rating_clean"].sum() / len(sub)), 4),
        }

    bundle: Dict[str, Any] = {
        "loading_diagnostics": loading_diagnostics,
        "cleaning_log": cleaning_log,
        "merge_report": merge_report,
        "eda": eda_results,
        "analysis": analysis_results,
        "audit_verification": {"sample_genres": audit_genres},
        "generated_charts": [Path(p).name for p in chart_paths],
    }

    with open(REPORTS_DIR / "analysis_results.json", "w", encoding="utf-8") as fp:
        json.dump(bundle, fp, indent=2, default=_json_default)

    kpis = analysis_results["kpis"]
    print("\n=== PIPELINE COMPLETE ===")
    print(f"Total Movies Analyzed      : {kpis['total_movies']:,}")
    print(f"Average TMDB Rating (Voted): {kpis['avg_tmdb_rating_clean']:.4f}")
    print(f"Total Box-Office Revenue   : ${kpis['total_revenue_usd']:,}")
    print(f"Average Valid Budget       : ${kpis['avg_budget_valid_usd']:,.2f}")
    print(f"Total Profit (Valid Fin.)  : ${kpis['total_profit_usd']:,}")
    print(f"Average Profit (Valid Fin.): ${kpis['avg_profit_usd']:,.2f}")
    print(f"Charts Saved               : {len(chart_paths)} files in {CHARTS_DIR}")
    return bundle


if __name__ == "__main__":
    run_pipeline()

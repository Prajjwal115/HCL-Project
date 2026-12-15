"""Core analytical calculations, KPI generation, genre/year aggregations, and cohort discovery."""

from typing import Any, Dict, List
import pandas as pd


def compute_overall_kpis(movies_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute top-level KPIs on the 1-row-per-movie table (zero genre double-counting).
    Transparently reports both valid-financial denominators and full-dataset counts.
    """
    valid_fin = movies_df[movies_df["has_valid_financials"]]
    valid_rev = movies_df[movies_df["has_valid_revenue"]]
    valid_bud = movies_df[movies_df["has_valid_budget"]]
    valid_votes = movies_df[movies_df["has_tmdb_votes"]]
    ml_matched = movies_df[movies_df["has_movielens_match"]]

    profitable_cnt = int((valid_fin["profit_usd"] > 0).sum())
    unprofitable_cnt = int((valid_fin["profit_usd"] <= 0).sum())

    return {
        "total_movies": int(len(movies_df)),
        "movies_with_tmdb_votes": int(len(valid_votes)),
        "avg_tmdb_rating_clean": round(float(valid_votes["tmdb_rating_clean"].mean()), 4),
        "avg_tmdb_rating_raw": round(float(movies_df["tmdb_rating"].mean()), 4),
        "median_tmdb_rating_clean": round(float(valid_votes["tmdb_rating_clean"].median()), 4),
        "movies_with_movielens_match": int(len(ml_matched)),
        "avg_movielens_rating": round(float(ml_matched["ml_avg_rating"].mean()), 4),
        "movies_with_valid_revenue": int(len(valid_rev)),
        "total_revenue_usd": int(movies_df["revenue_usd"].sum()),
        "avg_revenue_valid_usd": round(float(valid_rev["revenue_clean_usd"].mean()), 2),
        "avg_revenue_all_usd": round(float(movies_df["revenue_usd"].mean()), 2),
        "movies_with_valid_budget": int(len(valid_bud)),
        "total_budget_usd": int(movies_df["budget_usd"].sum()),
        "avg_budget_valid_usd": round(float(valid_bud["budget_clean_usd"].mean()), 2),
        "movies_with_complete_financials": int(len(valid_fin)),
        "total_profit_usd": int(valid_fin["profit_usd"].sum()),
        "avg_profit_usd": round(float(valid_fin["profit_usd"].mean()), 2),
        "median_profit_usd": round(float(valid_fin["profit_usd"].median()), 2),
        "mean_roi_pct": round(float(valid_fin["roi_pct"].mean()), 2),
        "median_roi_pct": round(float(valid_fin["roi_pct"].median()), 2),
        "profitable_movies_count": profitable_cnt,
        "unprofitable_movies_count": unprofitable_cnt,
        "profitability_rate_pct": round(100.0 * profitable_cnt / max(1, len(valid_fin)), 2),
    }


def compute_genre_metrics(
    movies_df: pd.DataFrame,
    movie_genres_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Aggregate movie counts, ratings, budgets, revenues, and profits by genre.
    Uses many-to-many full membership attribution via movie_genres bridge table.
    """
    joined = movie_genres_df.merge(movies_df, on="movie_id", how="inner")

    rows: List[Dict[str, Any]] = []
    for genre_name, grp in joined.groupby("genre_name"):
        valid_votes = grp[grp["has_tmdb_votes"]]
        valid_rev = grp[grp["has_valid_revenue"]]
        valid_bud = grp[grp["has_valid_budget"]]
        valid_fin = grp[grp["has_valid_financials"]]
        prof_cnt = int((valid_fin["profit_usd"] > 0).sum()) if len(valid_fin) > 0 else 0

        rows.append(
            {
                "genre_name": genre_name,
                "movie_count": int(grp["movie_id"].nunique()),
                "movies_with_votes": int(len(valid_votes)),
                "avg_rating": round(float(valid_votes["tmdb_rating_clean"].mean()), 4) if len(valid_votes) else None,
                "median_rating": round(float(valid_votes["tmdb_rating_clean"].median()), 4) if len(valid_votes) else None,
                "total_revenue_usd": int(grp["revenue_usd"].sum()),
                "movies_with_valid_revenue": int(len(valid_rev)),
                "avg_revenue_valid_usd": round(float(valid_rev["revenue_clean_usd"].mean()), 2) if len(valid_rev) else None,
                "avg_budget_valid_usd": round(float(valid_bud["budget_clean_usd"].mean()), 2) if len(valid_bud) else None,
                "complete_financials_count": int(len(valid_fin)),
                "total_profit_usd": int(valid_fin["profit_usd"].sum()) if len(valid_fin) else 0,
                "avg_profit_usd": round(float(valid_fin["profit_usd"].mean()), 2) if len(valid_fin) else None,
                "profitability_rate_pct": round(100.0 * prof_cnt / len(valid_fin), 2) if len(valid_fin) else None,
            }
        )

    return pd.DataFrame(rows).sort_values("total_revenue_usd", ascending=False).reset_index(drop=True)


def compute_yearly_trends(movies_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate movie releases, ratings, budgets, revenues, and profits by release year."""
    dated = movies_df.dropna(subset=["release_year"]).copy()
    rows: List[Dict[str, Any]] = []

    for year, grp in dated.groupby("release_year"):
        valid_votes = grp[grp["has_tmdb_votes"]]
        valid_rev = grp[grp["has_valid_revenue"]]
        valid_bud = grp[grp["has_valid_budget"]]
        valid_fin = grp[grp["has_valid_financials"]]

        rows.append(
            {
                "release_year": int(year),
                "movie_count": int(len(grp)),
                "avg_rating": round(float(valid_votes["tmdb_rating_clean"].mean()), 4) if len(valid_votes) else None,
                "total_revenue_usd": int(grp["revenue_usd"].sum()),
                "avg_revenue_valid_usd": round(float(valid_rev["revenue_clean_usd"].mean()), 2) if len(valid_rev) else None,
                "total_budget_usd": int(grp["budget_usd"].sum()),
                "avg_budget_valid_usd": round(float(valid_bud["budget_clean_usd"].mean()), 2) if len(valid_bud) else None,
                "total_profit_usd": int(valid_fin["profit_usd"].sum()) if len(valid_fin) else 0,
                "avg_profit_usd": round(float(valid_fin["profit_usd"].mean()), 2) if len(valid_fin) else None,
            }
        )

    return pd.DataFrame(rows).sort_values("release_year").reset_index(drop=True)


def extract_notable_cohorts(movies_df: pd.DataFrame, min_votes: int = 500) -> Dict[str, Any]:
    """Extract Top 10 lists and strategic anomaly cohorts (high-rating/low-revenue and vice versa)."""
    cols = [
        "movie_id",
        "title",
        "release_year",
        "primary_genre",
        "genres_pipe",
        "budget_usd",
        "revenue_usd",
        "profit_usd",
        "roi_pct",
        "tmdb_rating",
        "tmdb_vote_count",
        "ml_avg_rating",
        "ml_rating_count",
        "runtime_min",
    ]

    valid_fin = movies_df[movies_df["has_valid_financials"]].copy()

    top_10_profit = (
        valid_fin.sort_values(["profit_usd", "revenue_usd"], ascending=[False, False])
        .head(10)[cols]
        .to_dict(orient="records")
    )

    top_10_revenue = (
        movies_df[movies_df["has_valid_revenue"]]
        .sort_values(["revenue_usd", "tmdb_rating"], ascending=[False, False])
        .head(10)[cols]
        .to_dict(orient="records")
    )

    top_10_rated = (
        movies_df[movies_df["tmdb_vote_count"] >= min_votes]
        .sort_values(["tmdb_rating", "tmdb_vote_count"], ascending=[False, False])
        .head(10)[cols]
        .to_dict(orient="records")
    )

    # High rating (>=7.5, >=250 votes) with modest box-office revenue (<$15M, valid revenue > 0)
    hidden_gems = (
        movies_df[
            movies_df["has_valid_revenue"]
            & (movies_df["tmdb_rating"] >= 7.5)
            & (movies_df["tmdb_vote_count"] >= 250)
            & (movies_df["revenue_usd"] < 15_000_000)
        ]
        .sort_values(["tmdb_rating", "tmdb_vote_count"], ascending=[False, False])
        .head(10)[cols]
        .to_dict(orient="records")
    )

    # High revenue (>=$300M) with comparatively lower audience rating (<=6.2)
    low_rated_blockbusters = (
        movies_df[
            (movies_df["revenue_usd"] >= 300_000_000)
            & (movies_df["tmdb_rating"] <= 6.2)
            & movies_df["has_tmdb_votes"]
        ]
        .sort_values(["revenue_usd", "tmdb_rating"], ascending=[False, True])
        .head(10)[cols]
        .to_dict(orient="records")
    )

    # Worst commercial losses (valid financials, lowest profit)
    biggest_losses = (
        valid_fin.sort_values("profit_usd", ascending=True)
        .head(10)[cols]
        .to_dict(orient="records")
    )

    return {
        "min_vote_threshold": min_votes,
        "top_10_profit": top_10_profit,
        "top_10_revenue": top_10_revenue,
        "top_10_rated": top_10_rated,
        "hidden_gems": hidden_gems,
        "low_rated_blockbusters": low_rated_blockbusters,
        "biggest_losses": biggest_losses,
    }


def run_analysis(
    movies_df: pd.DataFrame,
    movie_genres_df: pd.DataFrame,
    min_votes: int = 500,
) -> Dict[str, Any]:
    """Run all analytical computations and return consolidated JSON-friendly results."""
    kpis = compute_overall_kpis(movies_df)
    genre_df = compute_genre_metrics(movies_df, movie_genres_df)
    yearly_df = compute_yearly_trends(movies_df)
    cohorts = extract_notable_cohorts(movies_df, min_votes=min_votes)

    return {
        "kpis": kpis,
        "genre_summary": genre_df.to_dict(orient="records"),
        "yearly_trends": yearly_df.to_dict(orient="records"),
        "cohorts": cohorts,
    }

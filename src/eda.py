"""Exploratory Data Analysis (EDA) for Movie Ratings and Box-Office Performance."""

from typing import Any, Dict
import numpy as np
import pandas as pd
from scipy import stats


def _corr_pair(df: pd.DataFrame, col_x: str, col_y: str) -> Dict[str, Any]:
    """Compute Pearson and Spearman correlation coefficients with sample size and p-values."""
    sub = df[[col_x, col_y]].dropna()
    if len(sub) < 3:
        return {"n": int(len(sub)), "pearson_r": None, "pearson_p": None, "spearman_rho": None, "spearman_p": None}
    pearson_r, pearson_p = stats.pearsonr(sub[col_x], sub[col_y])
    spearman_rho, spearman_p = stats.spearmanr(sub[col_x], sub[col_y])
    return {
        "n": int(len(sub)),
        "pearson_r": round(float(pearson_r), 4),
        "pearson_p": float(f"{pearson_p:.4e}"),
        "spearman_rho": round(float(spearman_rho), 4),
        "spearman_p": float(f"{spearman_p:.4e}"),
    }


def compute_descriptive_stats(movies_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Calculate descriptive statistics across key numeric metrics."""
    metrics = [
        "tmdb_rating_clean",
        "tmdb_vote_count",
        "budget_clean_usd",
        "revenue_clean_usd",
        "profit_usd",
        "roi_pct",
        "runtime_min",
        "popularity",
        "ml_avg_rating",
    ]
    summary: Dict[str, Dict[str, float]] = {}
    for col in metrics:
        s = movies_df[col].dropna()
        if s.empty:
            continue
        summary[col] = {
            "count": int(s.count()),
            "mean": round(float(s.mean()), 4),
            "std": round(float(s.std()), 4),
            "min": round(float(s.min()), 4),
            "p25": round(float(s.quantile(0.25)), 4),
            "median": round(float(s.median()), 4),
            "p75": round(float(s.quantile(0.75)), 4),
            "max": round(float(s.max()), 4),
        }
    return summary


def compute_correlations(movies_df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
    """Compute statistical correlations between ratings, financials, runtime, and popularity."""
    return {
        "rating_vs_revenue": _corr_pair(
            movies_df[movies_df["has_valid_revenue"] & movies_df["has_tmdb_votes"]],
            "tmdb_rating_clean",
            "revenue_clean_usd",
        ),
        "budget_vs_revenue": _corr_pair(
            movies_df[movies_df["has_valid_financials"]],
            "budget_clean_usd",
            "revenue_clean_usd",
        ),
        "rating_vs_budget": _corr_pair(
            movies_df[movies_df["has_valid_budget"] & movies_df["has_tmdb_votes"]],
            "tmdb_rating_clean",
            "budget_clean_usd",
        ),
        "runtime_vs_rating": _corr_pair(
            movies_df[movies_df["has_valid_runtime"] & movies_df["has_tmdb_votes"]],
            "runtime_min",
            "tmdb_rating_clean",
        ),
        "vote_count_vs_revenue": _corr_pair(
            movies_df[movies_df["has_valid_revenue"] & movies_df["has_tmdb_votes"]],
            "tmdb_vote_count",
            "revenue_clean_usd",
        ),
        "tmdb_vs_movielens_rating": _corr_pair(
            movies_df[movies_df["has_movielens_match"] & movies_df["has_tmdb_votes"]],
            "tmdb_rating_clean",
            "ml_avg_rating",
        ),
    }


def compute_breakdowns(movies_df: pd.DataFrame) -> Dict[str, Any]:
    """Compute categorical and temporal breakdowns for EDA."""
    fin_breakdown = movies_df["financial_status"].value_counts().to_dict()
    lang_top = movies_df["original_language"].value_counts().head(10).to_dict()

    rated = movies_df[movies_df["has_tmdb_votes"]].copy()
    rating_bins = pd.cut(
        rated["tmdb_rating_clean"],
        bins=[0, 4.0, 5.5, 6.5, 7.5, 8.5, 10.1],
        labels=["<4.0", "4.0-5.5", "5.5-6.5", "6.5-7.5", "7.5-8.5", "8.5+"],
        right=False,
    )
    rating_dist = {str(k): int(v) for k, v in rating_bins.value_counts().sort_index().items()}

    decade_summary = (
        movies_df.dropna(subset=["release_decade"])
        .groupby("release_decade", as_index=False)
        .agg(
            movie_count=("movie_id", "count"),
            avg_rating=("tmdb_rating_clean", "mean"),
            total_revenue=("revenue_usd", "sum"),
            avg_budget=("budget_clean_usd", "mean"),
            total_profit=("profit_usd", "sum"),
        )
        .sort_values("release_decade")
    )
    decade_records = decade_summary.round(2).to_dict(orient="records")

    return {
        "financial_status_counts": {str(k): int(v) for k, v in fin_breakdown.items()},
        "top_10_languages": {str(k): int(v) for k, v in lang_top.items()},
        "rating_bucket_counts": rating_dist,
        "decade_summary": decade_records,
    }


def run_eda(movies_df: pd.DataFrame) -> Dict[str, Any]:
    """Execute full exploratory data analysis and return structured metrics."""
    return {
        "descriptive_stats": compute_descriptive_stats(movies_df),
        "correlations": compute_correlations(movies_df),
        "breakdowns": compute_breakdowns(movies_df),
    }

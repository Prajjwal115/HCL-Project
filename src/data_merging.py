"""Dataset merging, join-key validation, and unmatched-record reporting."""

from typing import Any, Dict, Tuple
import pandas as pd


def prepare_movielens_ratings(
    ratings_raw: pd.DataFrame,
    links_raw: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Aggregate MovieLens user ratings to movie level and map MovieLens movieId -> TMDB movie_id.
    Resolves duplicate tmdbId mappings by computing weighted user-rating statistics.
    """
    ratings_clean = ratings_raw.dropna(subset=["movieId", "rating"]).copy()
    ratings_clean["movieId"] = pd.to_numeric(ratings_clean["movieId"], errors="coerce").astype("Int64")
    ratings_clean["rating"] = pd.to_numeric(ratings_clean["rating"], errors="coerce")
    ratings_clean = ratings_clean.dropna(subset=["movieId", "rating"])

    links_clean = links_raw.copy()
    links_null_tmdb = int(links_clean["tmdbId"].isna().sum())
    links_clean["tmdbId"] = pd.to_numeric(links_clean["tmdbId"], errors="coerce")
    links_clean = links_clean.dropna(subset=["tmdbId"]).copy()
    links_clean["movie_id"] = links_clean["tmdbId"].astype("int64")
    links_clean["movieId"] = pd.to_numeric(links_clean["movieId"], errors="coerce").astype("int64")

    dup_tmdb_in_links = int(links_clean.duplicated(subset=["movie_id"], keep=False).sum())

    # Join raw user ratings with links first so duplicate tmdbId mappings aggregate accurately across all user votes
    user_ratings_linked = ratings_clean.merge(
        links_clean[["movieId", "movie_id", "imdbId"]].drop_duplicates(subset=["movieId"]),
        on="movieId",
        how="inner",
    )

    ml_agg = (
        user_ratings_linked.groupby("movie_id", as_index=False)
        .agg(
            movielens_movie_id=("movieId", "first"),
            imdb_id=("imdbId", "first"),
            ml_avg_rating=("rating", "mean"),
            ml_rating_count=("rating", "count"),
            ml_rating_std=("rating", "std"),
            ml_min_rating=("rating", "min"),
            ml_max_rating=("rating", "max"),
        )
    )
    ml_agg["ml_avg_rating"] = ml_agg["ml_avg_rating"].round(4)
    ml_agg["ml_rating_std"] = ml_agg["ml_rating_std"].fillna(0.0).round(4)

    prep_stats: Dict[str, Any] = {
        "raw_user_ratings_rows": int(len(ratings_raw)),
        "unique_movielens_movies_rated": int(ratings_clean["movieId"].nunique()),
        "links_total_rows": int(len(links_raw)),
        "links_null_tmdb_id_count": links_null_tmdb,
        "links_duplicate_tmdb_id_rows": dup_tmdb_in_links,
        "linked_user_ratings_rows": int(len(user_ratings_linked)),
        "movielens_movies_with_tmdb_id": int(len(ml_agg)),
    }
    return ml_agg, prep_stats


def merge_movies_and_ratings(
    movies_cleaned: pd.DataFrame,
    ratings_raw: pd.DataFrame,
    links_raw: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Merge cleaned TMDB movie metadata/box-office records with MovieLens aggregated user ratings.
    Validates 1-to-1 key integrity on movie_id and reports unmatched records on both sides.
    """
    ml_agg, prep_stats = prepare_movielens_ratings(ratings_raw, links_raw)

    assert movies_cleaned["movie_id"].is_unique, "movies_cleaned.movie_id must be unique before merging!"
    assert ml_agg["movie_id"].is_unique, "ml_agg.movie_id must be unique before merging!"

    outer_check = movies_cleaned[["movie_id"]].merge(
        ml_agg[["movie_id"]],
        on="movie_id",
        how="outer",
        indicator=True,
    )
    merge_counts = outer_check["_merge"].value_counts().to_dict()

    merged_df = movies_cleaned.merge(ml_agg, on="movie_id", how="left")
    merged_df["has_movielens_match"] = merged_df["ml_rating_count"].notna()
    merged_df["ml_rating_count"] = merged_df["ml_rating_count"].fillna(0).astype("int64")
    # Convert 5-star MovieLens average to 10-point comparable scale for cross-platform correlation/comparison
    merged_df["ml_rating_10pt"] = (merged_df["ml_avg_rating"] * 2.0).round(3)

    assert len(merged_df) == len(movies_cleaned), "Left join altered movie cardinality!"

    ratings_table_df = merged_df[
        [
            "movie_id",
            "tmdb_rating",
            "tmdb_rating_clean",
            "tmdb_vote_count",
            "has_tmdb_votes",
            "popularity",
            "movielens_movie_id",
            "imdb_id",
            "ml_avg_rating",
            "ml_rating_10pt",
            "ml_rating_count",
            "ml_rating_std",
            "has_movielens_match",
        ]
    ].copy()

    merge_report: Dict[str, Any] = {
        **prep_stats,
        "tmdb_movies_total": int(len(movies_cleaned)),
        "matched_both_count": int(merge_counts.get("both", 0)),
        "tmdb_only_unmatched_count": int(merge_counts.get("left_only", 0)),
        "movielens_only_unmatched_count": int(merge_counts.get("right_only", 0)),
        "match_rate_pct": round(
            100.0 * int(merge_counts.get("both", 0)) / max(1, len(movies_cleaned)), 2
        ),
        "post_merge_row_count": int(len(merged_df)),
        "post_merge_unique_movie_ids": int(merged_df["movie_id"].nunique()),
    }

    return merged_df, ratings_table_df, merge_report

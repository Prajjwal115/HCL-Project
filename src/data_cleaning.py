"""Data cleaning, normalization, financial flagging, and genre bridge extraction."""

import json
from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd


def _safe_parse_json_list(value: Any) -> List[Dict[str, Any]]:
    """Parse a JSON-formatted list string safely, returning an empty list on failure."""
    if pd.isna(value) or not isinstance(value, str) or not value.strip():
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except (json.JSONDecodeError, TypeError, ValueError):
        return []


def normalize_genre_name(name: str) -> str:
    """Standardize genre names consistently across datasets."""
    cleaned = " ".join(str(name).strip().split())
    mapping = {
        "Sci-Fi": "Science Fiction",
        "Sci Fi": "Science Fiction",
        "Tv Movie": "TV Movie",
    }
    return mapping.get(cleaned, cleaned)


def extract_genre_tables(
    movies_df: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Normalize multi-valued JSON genres into:
      1. genres_df (unique genre_id, genre_name)
      2. movie_genres_df (bridge table: movie_id, genre_id, genre_name, genre_order)
      3. movie_genre_summary_df (per movie_id: genres_pipe, primary_genre, genre_count)
    """
    genre_catalog: Dict[int, str] = {}
    bridge_rows: List[Dict[str, Any]] = []
    summary_rows: List[Dict[str, Any]] = []

    for row in movies_df.itertuples(index=False):
        movie_id = int(row.movie_id)
        items = _safe_parse_json_list(row.genres)
        seen_genres = set()
        movie_genre_names: List[str] = []

        for item in items:
            if not isinstance(item, dict) or "id" not in item or "name" not in item:
                continue
            gid = int(item["id"])
            gname = normalize_genre_name(item["name"])
            if not gname or gid in seen_genres:
                continue
            seen_genres.add(gid)
            genre_catalog[gid] = gname
            movie_genre_names.append(gname)
            bridge_rows.append(
                {
                    "movie_id": movie_id,
                    "genre_id": gid,
                    "genre_name": gname,
                    "genre_order": len(movie_genre_names),
                }
            )

        summary_rows.append(
            {
                "movie_id": movie_id,
                "genres_pipe": "|".join(movie_genre_names) if movie_genre_names else "Unknown",
                "primary_genre": movie_genre_names[0] if movie_genre_names else "Unknown",
                "genre_count": len(movie_genre_names),
            }
        )

    genres_df = (
        pd.DataFrame(
            [{"genre_id": gid, "genre_name": gname} for gid, gname in genre_catalog.items()]
        )
        .sort_values("genre_name")
        .reset_index(drop=True)
    )
    movie_genres_df = pd.DataFrame(bridge_rows)
    movie_genre_summary_df = pd.DataFrame(summary_rows)
    return genres_df, movie_genres_df, movie_genre_summary_df


def _extract_first_field(json_str: Any, key: str = "name", default: str = "Unknown") -> Tuple[str, int]:
    """Return the first item's attribute and total item count from a JSON list string."""
    items = _safe_parse_json_list(json_str)
    names = [str(item[key]).strip() for item in items if isinstance(item, dict) and item.get(key)]
    if not names:
        return default, 0
    return names[0], len(names)


def clean_movies_data(
    movies_raw: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Clean raw TMDB movies DataFrame and extract normalized genre tables.

    Returns:
        movies_cleaned: 1-row-per-movie cleaned DataFrame
        genres_df: Unique genre dimension table
        movie_genres_df: Many-to-many bridge table (movie_id <-> genre_id)
        cleaning_log: Dictionary of exact cleaning diagnostics and counts
    """
    df = movies_raw.copy()
    raw_row_count = int(len(df))

    # Standardize primary key column name
    df = df.rename(columns={"id": "movie_id", "vote_average": "tmdb_rating", "vote_count": "tmdb_vote_count"})
    df["movie_id"] = pd.to_numeric(df["movie_id"], errors="coerce")
    invalid_id_count = int(df["movie_id"].isna().sum())
    df = df.dropna(subset=["movie_id"]).copy()
    df["movie_id"] = df["movie_id"].astype(int)

    # Remove duplicate movie_ids
    duplicate_id_count = int(df.duplicated(subset=["movie_id"], keep="first").sum())
    df = df.drop_duplicates(subset=["movie_id"], keep="first").reset_index(drop=True)

    # Clean text columns
    for col in ["title", "original_title", "status", "original_language"]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()
    df["original_language"] = df["original_language"].str.lower()
    df["tagline"] = df["tagline"].fillna("").astype(str).str.strip()
    df["homepage"] = df["homepage"].fillna("").astype(str).str.strip()

    # Release date & year extraction
    missing_raw_release_date = int(movies_raw["release_date"].isna().sum())
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    invalid_release_date_count = int(df["release_date"].isna().sum()) - missing_raw_release_date
    df["release_year"] = df["release_date"].dt.year.astype("Int64")
    df["release_month"] = df["release_date"].dt.month.astype("Int64")
    df["release_decade"] = ((df["release_year"] // 10) * 10).astype("Int64")

    # Check title + year duplicates (flag only; distinct TMDB IDs may represent valid entries)
    df["is_duplicate_title_year"] = df.duplicated(subset=["title", "release_year"], keep=False)
    duplicate_title_year_count = int(df["is_duplicate_title_year"].sum())

    # Runtime validation
    df["runtime_raw"] = pd.to_numeric(df["runtime"], errors="coerce")
    missing_or_zero_runtime_count = int((df["runtime_raw"].isna() | (df["runtime_raw"] <= 0)).sum())
    df["has_valid_runtime"] = df["runtime_raw"].notna() & (df["runtime_raw"] > 0)
    df["runtime_min"] = np.where(df["has_valid_runtime"], df["runtime_raw"], np.nan)

    # Financial validation (zero in TMDB represents unreported/missing financial figures)
    df["budget_usd"] = pd.to_numeric(df["budget"], errors="coerce").fillna(0).astype("int64")
    df["revenue_usd"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0).astype("int64")

    negative_budget_count = int((df["budget_usd"] < 0).sum())
    negative_revenue_count = int((df["revenue_usd"] < 0).sum())
    df.loc[df["budget_usd"] < 0, "budget_usd"] = 0
    df.loc[df["revenue_usd"] < 0, "revenue_usd"] = 0

    df["is_zero_budget"] = df["budget_usd"] == 0
    df["is_zero_revenue"] = df["revenue_usd"] == 0
    df["has_valid_budget"] = df["budget_usd"] > 0
    df["has_valid_revenue"] = df["revenue_usd"] > 0
    df["has_valid_financials"] = df["has_valid_budget"] & df["has_valid_revenue"]

    df["budget_clean_usd"] = np.where(df["has_valid_budget"], df["budget_usd"].astype(float), np.nan)
    df["revenue_clean_usd"] = np.where(df["has_valid_revenue"], df["revenue_usd"].astype(float), np.nan)

    # Profit and ROI computed strictly where BOTH budget > 0 and revenue > 0
    df["profit_usd"] = np.where(
        df["has_valid_financials"],
        (df["revenue_usd"] - df["budget_usd"]).astype(float),
        np.nan,
    )
    df["roi_pct"] = np.where(
        df["has_valid_financials"],
        ((df["revenue_usd"] - df["budget_usd"]) / df["budget_usd"]) * 100.0,
        np.nan,
    )
    df["is_profitable"] = pd.Series(pd.NA, index=df.index, dtype="boolean")
    valid_fin_mask = df["has_valid_financials"]
    df.loc[valid_fin_mask, "is_profitable"] = df.loc[valid_fin_mask, "profit_usd"] > 0

    df["financial_status"] = np.select(
        [
            df["has_valid_budget"] & df["has_valid_revenue"],
            df["has_valid_budget"] & ~df["has_valid_revenue"],
            ~df["has_valid_budget"] & df["has_valid_revenue"],
        ],
        [
            "Complete Financials",
            "Missing Revenue Only",
            "Missing Budget Only",
        ],
        default="Missing Both Financials",
    )

    # TMDB ratings validation
    df["tmdb_rating"] = pd.to_numeric(df["tmdb_rating"], errors="coerce")
    df["tmdb_vote_count"] = pd.to_numeric(df["tmdb_vote_count"], errors="coerce").fillna(0).astype("int64")
    df["popularity"] = pd.to_numeric(df["popularity"], errors="coerce")
    df["has_tmdb_votes"] = df["tmdb_vote_count"] > 0
    df["tmdb_rating_clean"] = np.where(df["has_tmdb_votes"], df["tmdb_rating"], np.nan)

    # Production company & country extraction
    company_parsed = df["production_companies"].apply(lambda v: _extract_first_field(v, "name", "Unknown"))
    df["primary_production_company"] = [item[0] for item in company_parsed]
    df["production_company_count"] = [item[1] for item in company_parsed]

    country_parsed = df["production_countries"].apply(lambda v: _extract_first_field(v, "iso_3166_1", "Unknown"))
    df["primary_country"] = [item[0] for item in country_parsed]

    # Genre normalization & bridge extraction
    genres_df, movie_genres_df, genre_summary_df = extract_genre_tables(df)
    df = df.merge(genre_summary_df, on="movie_id", how="left")

    # Select clean ordered columns
    selected_cols = [
        "movie_id",
        "title",
        "original_title",
        "release_date",
        "release_year",
        "release_month",
        "release_decade",
        "status",
        "original_language",
        "runtime_min",
        "has_valid_runtime",
        "genres_pipe",
        "primary_genre",
        "genre_count",
        "primary_production_company",
        "production_company_count",
        "primary_country",
        "budget_usd",
        "revenue_usd",
        "budget_clean_usd",
        "revenue_clean_usd",
        "profit_usd",
        "roi_pct",
        "is_zero_budget",
        "is_zero_revenue",
        "has_valid_budget",
        "has_valid_revenue",
        "has_valid_financials",
        "is_profitable",
        "financial_status",
        "tmdb_rating",
        "tmdb_rating_clean",
        "tmdb_vote_count",
        "has_tmdb_votes",
        "popularity",
        "is_duplicate_title_year",
        "tagline",
        "homepage",
    ]
    movies_cleaned = df[selected_cols].copy()

    cleaning_log: Dict[str, Any] = {
        "raw_row_count": raw_row_count,
        "cleaned_row_count": int(len(movies_cleaned)),
        "invalid_id_dropped": invalid_id_count,
        "duplicate_movie_id_removed": duplicate_id_count,
        "duplicate_title_year_flagged": duplicate_title_year_count,
        "missing_release_date_count": int(movies_cleaned["release_date"].isna().sum()),
        "invalid_release_date_count": max(0, invalid_release_date_count),
        "missing_or_zero_runtime_count": missing_or_zero_runtime_count,
        "negative_budget_corrected": negative_budget_count,
        "negative_revenue_corrected": negative_revenue_count,
        "zero_budget_count": int(movies_cleaned["is_zero_budget"].sum()),
        "zero_revenue_count": int(movies_cleaned["is_zero_revenue"].sum()),
        "complete_financials_count": int(movies_cleaned["has_valid_financials"].sum()),
        "missing_revenue_only_count": int((movies_cleaned["financial_status"] == "Missing Revenue Only").sum()),
        "missing_budget_only_count": int((movies_cleaned["financial_status"] == "Missing Budget Only").sum()),
        "missing_both_financials_count": int((movies_cleaned["financial_status"] == "Missing Both Financials").sum()),
        "zero_tmdb_votes_count": int((~movies_cleaned["has_tmdb_votes"]).sum()),
        "movies_without_genre_count": int((movies_cleaned["genre_count"] == 0).sum()),
        "unique_genres_count": int(len(genres_df)),
        "movie_genre_bridge_rows": int(len(movie_genres_df)),
        "multi_genre_movies_count": int((movies_cleaned["genre_count"] > 1).sum()),
    }

    return movies_cleaned, genres_df, movie_genres_df, cleaning_log

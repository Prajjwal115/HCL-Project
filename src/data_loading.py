"""Data loading and initial schema inspection utilities for Movie Ratings & Box-Office Analysis."""

from pathlib import Path
from typing import Any, Dict, Tuple
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = PROJECT_ROOT / "assets" / "charts"

RAW_MOVIES_PATH = RAW_DATA_DIR / "movies_raw.csv"
RAW_RATINGS_PATH = RAW_DATA_DIR / "ratings_raw.csv"
RAW_LINKS_PATH = RAW_DATA_DIR / "links_raw.csv"


def load_raw_datasets(
    movies_path: Path = RAW_MOVIES_PATH,
    ratings_path: Path = RAW_RATINGS_PATH,
    links_path: Path = RAW_LINKS_PATH,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load unmodified raw CSV datasets from data/raw/."""
    for path in (movies_path, ratings_path, links_path):
        if not path.exists():
            raise FileNotFoundError(f"Required raw dataset not found: {path}")

    movies_df = pd.read_csv(movies_path, low_memory=False)
    ratings_df = pd.read_csv(ratings_path, low_memory=False)
    links_df = pd.read_csv(links_path, dtype={"imdbId": str}, low_memory=False)
    return movies_df, ratings_df, links_df


def inspect_dataframe(df: pd.DataFrame, name: str) -> Dict[str, Any]:
    """Compute structural quality diagnostics (shape, dtypes, nulls, exact duplicates) for a DataFrame."""
    null_series = df.isna().sum()
    null_counts = {col: int(cnt) for col, cnt in null_series.items() if cnt > 0}
    return {
        "name": name,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": null_counts,
        "total_null_cells": int(null_series.sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "memory_mb": round(float(df.memory_usage(deep=True).sum() / (1024**2)), 3),
    }


def run_loading() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Load all raw datasets and return DataFrames along with inspection metadata."""
    movies_df, ratings_df, links_df = load_raw_datasets()
    diagnostics = {
        "movies_raw": inspect_dataframe(movies_df, "movies_raw"),
        "ratings_raw": inspect_dataframe(ratings_df, "ratings_raw"),
        "links_raw": inspect_dataframe(links_df, "links_raw"),
    }
    return movies_df, ratings_df, links_df, diagnostics


if __name__ == "__main__":
    _, _, _, info = run_loading()
    for key, stats in info.items():
        print(f"=== {key} ===")
        print(f"Shape: {stats['rows']:,} rows x {stats['columns']} cols | Duplicates: {stats['exact_duplicate_rows']}")
        print(f"Null columns: {stats['null_counts']}")

"""Publication-grade Matplotlib & Seaborn visualizations in a dark cinematic theme."""

from pathlib import Path
from typing import List
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

BG_DARK = "#0B0F19"
PANEL_DARK = "#131B2E"
GRID_COLOR = "#24304D"
TEXT_PRIMARY = "#F3F4F6"
TEXT_MUTED = "#9CA3AF"
GOLD = "#E5B842"
CYAN = "#38BDF8"
EMERALD = "#10B981"
CRIMSON = "#F43F5E"
AMBER = "#F59E0B"
VIOLET = "#A78BFA"


def _apply_cinematic_style() -> None:
    """Configure Matplotlib and Seaborn rcParams for a dark cinematic dashboard aesthetic."""
    sns.set_theme(style="darkgrid")
    plt.rcParams.update(
        {
            "figure.facecolor": BG_DARK,
            "axes.facecolor": PANEL_DARK,
            "axes.edgecolor": GRID_COLOR,
            "axes.labelcolor": TEXT_PRIMARY,
            "axes.titlecolor": TEXT_PRIMARY,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "grid.color": GRID_COLOR,
            "grid.linestyle": "--",
            "grid.alpha": 0.55,
            "text.color": TEXT_PRIMARY,
            "legend.facecolor": PANEL_DARK,
            "legend.edgecolor": GRID_COLOR,
            "font.family": "DejaVu Sans",
            "savefig.facecolor": BG_DARK,
            "savefig.edgecolor": BG_DARK,
        }
    )


def _fmt_billions(x: float, _pos: int) -> str:
    if abs(x) >= 1e9:
        return f"${x / 1e9:.1f}B"
    if abs(x) >= 1e6:
        return f"${x / 1e6:.0f}M"
    return f"${x:,.0f}"


def _save_fig(fig: plt.Figure, out_path: Path) -> str:
    fig.tight_layout(pad=1.6)
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return str(out_path)


def generate_all_charts(
    movies_df: pd.DataFrame,
    genre_df: pd.DataFrame,
    yearly_df: pd.DataFrame,
    output_dir: Path,
) -> List[str]:
    """Generate 10 analytical PNG charts in output_dir and return saved file paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    _apply_cinematic_style()
    saved_paths: List[str] = []

    # 1. Rating Distribution
    rated = movies_df[movies_df["has_tmdb_votes"]].copy()
    fig, ax = plt.subplots(figsize=(10, 5.6))
    sns.histplot(rated["tmdb_rating_clean"], bins=30, kde=True, color=GOLD, alpha=0.72, edgecolor=BG_DARK, ax=ax)
    mean_r = rated["tmdb_rating_clean"].mean()
    med_r = rated["tmdb_rating_clean"].median()
    ax.axvline(mean_r, color=CYAN, linestyle="--", linewidth=2, label=f"Mean: {mean_r:.2f}")
    ax.axvline(med_r, color=CRIMSON, linestyle=":", linewidth=2, label=f"Median: {med_r:.2f}")
    ax.set_title(f"TMDB Audience Rating Distribution (n = {len(rated):,} Rated Movies)", pad=12)
    ax.set_xlabel("TMDB Rating (0 - 10 Scale)")
    ax.set_ylabel("Number of Movies")
    ax.legend(frameon=True)
    saved_paths.append(_save_fig(fig, output_dir / "01_rating_distribution.png"))

    # 2. Revenue & Budget Distribution (Log Scale, valid > 0)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    rev_m = movies_df.loc[movies_df["has_valid_revenue"], "revenue_clean_usd"] / 1e6
    bud_m = movies_df.loc[movies_df["has_valid_budget"], "budget_clean_usd"] / 1e6
    sns.histplot(np.log10(rev_m), bins=28, kde=True, color=EMERALD, alpha=0.75, ax=axes[0])
    axes[0].set_title(f"Box-Office Revenue Distribution (n = {len(rev_m):,})")
    axes[0].set_xlabel("Log10(Revenue in $ Millions)  [1=$10M, 2=$100M, 3=$1B]")
    axes[0].set_ylabel("Movie Count")
    sns.histplot(np.log10(bud_m), bins=28, kde=True, color=CYAN, alpha=0.75, ax=axes[1])
    axes[1].set_title(f"Production Budget Distribution (n = {len(bud_m):,})")
    axes[1].set_xlabel("Log10(Budget in $ Millions)  [0=$1M, 1=$10M, 2=$100M]")
    axes[1].set_ylabel("Movie Count")
    saved_paths.append(_save_fig(fig, output_dir / "02_revenue_budget_distribution.png"))

    # 3. Genre Movie Count & Average Rating
    top_genres = genre_df.sort_values("movie_count", ascending=False).head(15).copy()
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.5), sharey=True)
    ordered = top_genres.sort_values("movie_count", ascending=True)
    axes[0].barh(ordered["genre_name"], ordered["movie_count"], color=CYAN, alpha=0.85)
    axes[0].set_title("Top 15 Genres by Movie Count")
    axes[0].set_xlabel("Number of Movies (Multi-Genre Membership)")
    for idx, val in enumerate(ordered["movie_count"]):
        axes[0].text(val + 30, idx, f"{val:,}", va="center", fontsize=8.5, color=TEXT_PRIMARY)

    axes[1].hlines(y=ordered["genre_name"], xmin=5.0, xmax=ordered["avg_rating"], color=GOLD, linewidth=2.2, alpha=0.8)
    axes[1].scatter(ordered["avg_rating"], ordered["genre_name"], color=GOLD, s=75, zorder=3)
    axes[1].set_xlim(5.2, 7.3)
    axes[1].set_title("Average TMDB Rating by Genre")
    axes[1].set_xlabel("Average Rating (Vote Count > 0)")
    for idx, val in enumerate(ordered["avg_rating"]):
        axes[1].text(val + 0.04, idx, f"{val:.2f}", va="center", fontsize=8.5, color=GOLD)
    saved_paths.append(_save_fig(fig, output_dir / "03_genre_movie_count_and_rating.png"))

    # 4. Genre Total Revenue & Average Profit
    rev_genres = genre_df.sort_values("total_revenue_usd", ascending=False).head(12).sort_values("total_revenue_usd", ascending=True)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.2), sharey=True)
    axes[0].barh(rev_genres["genre_name"], rev_genres["total_revenue_usd"] / 1e9, color=GOLD, alpha=0.88)
    axes[0].set_title("Top 12 Genres by Total Attributed Revenue")
    axes[0].set_xlabel("Total Revenue ($ Billions)")
    for idx, val in enumerate(rev_genres["total_revenue_usd"] / 1e9):
        axes[0].text(val + 2.5, idx, f"${val:.1f}B", va="center", fontsize=8.5, color=TEXT_PRIMARY)

    axes[1].barh(rev_genres["genre_name"], rev_genres["avg_profit_usd"] / 1e6, color=EMERALD, alpha=0.85)
    axes[1].set_title("Average Profit per Complete-Financial Film")
    axes[1].set_xlabel("Average Profit ($ Millions)")
    for idx, val in enumerate(rev_genres["avg_profit_usd"] / 1e6):
        axes[1].text(val + 2.0, idx, f"${val:.1f}M", va="center", fontsize=8.5, color=EMERALD)
    saved_paths.append(_save_fig(fig, output_dir / "04_genre_revenue_and_profit.png"))

    # 5. Year-wise Box-Office Revenue & Release Volume (1980-2016)
    yr = yearly_df[(yearly_df["release_year"] >= 1980) & (yearly_df["release_year"] <= 2016)].copy()
    fig, ax1 = plt.subplots(figsize=(12, 5.6))
    ax1.fill_between(yr["release_year"], yr["total_revenue_usd"] / 1e9, color=GOLD, alpha=0.22)
    ax1.plot(yr["release_year"], yr["total_revenue_usd"] / 1e9, color=GOLD, linewidth=2.6, marker="o", markersize=4, label="Total Revenue ($B)")
    ax1.set_xlabel("Release Year")
    ax1.set_ylabel("Total Box-Office Revenue ($ Billions)", color=GOLD)
    ax1.tick_params(axis="y", labelcolor=GOLD)

    ax2 = ax1.twinx()
    ax2.bar(yr["release_year"], yr["movie_count"], color=CYAN, alpha=0.28, width=0.65, label="Movies Released")
    ax2.set_ylabel("Number of Movies Released", color=CYAN)
    ax2.tick_params(axis="y", labelcolor=CYAN)
    ax2.grid(False)

    peak_row = yr.loc[yr["total_revenue_usd"].idxmax()]
    ax1.annotate(
        f"Peak: {int(peak_row['release_year'])} (${peak_row['total_revenue_usd']/1e9:.2f}B)",
        xy=(peak_row["release_year"], peak_row["total_revenue_usd"] / 1e9),
        xytext=(peak_row["release_year"] - 8, peak_row["total_revenue_usd"] / 1e9 * 0.92),
        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.4),
        fontsize=9.5,
        fontweight="bold",
        color=GOLD,
    )
    ax1.set_title("Year-Wise Box-Office Revenue & Movie Release Volume (1980 - 2016)", pad=12)
    saved_paths.append(_save_fig(fig, output_dir / "05_yearly_box_office_trends.png"))

    # 6. Budget vs Revenue Scatter Plot
    fin = movies_df[movies_df["has_valid_financials"]].copy()
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    colors = np.where(fin["profit_usd"] > 0, EMERALD, CRIMSON)
    ax.scatter(
        fin["budget_clean_usd"] / 1e6,
        fin["revenue_clean_usd"] / 1e6,
        c=colors,
        alpha=0.52,
        s=28,
        edgecolors="none",
    )
    max_b = max(fin["budget_clean_usd"].max() / 1e6, 380)
    x_line = np.linspace(0, max_b, 100)
    ax.plot(x_line, x_line, color=GOLD, linestyle="--", linewidth=1.8, label="Break-Even Line (Revenue = Budget)")
    for _, row in fin.nlargest(4, "revenue_clean_usd").iterrows():
        ax.annotate(
            row["title"],
            (row["budget_clean_usd"] / 1e6, row["revenue_clean_usd"] / 1e6),
            xytext=(6, 4),
            textcoords="offset points",
            fontsize=8.2,
            color=TEXT_PRIMARY,
        )
    ax.set_title(f"Production Budget vs. Box-Office Revenue (n = {len(fin):,} Complete-Financial Movies)")
    ax.set_xlabel("Budget ($ Millions)")
    ax.set_ylabel("Revenue ($ Millions)")
    ax.legend(loc="upper left")
    saved_paths.append(_save_fig(fig, output_dir / "06_budget_vs_revenue_scatter.png"))

    # 7. Rating vs Revenue Quadrant Analysis
    rv = movies_df[movies_df["has_valid_revenue"] & movies_df["has_tmdb_votes"]].copy()
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    sc = ax.scatter(
        rv["tmdb_rating_clean"],
        rv["revenue_clean_usd"] / 1e6,
        c=np.log1p(rv["tmdb_vote_count"]),
        cmap="YlOrRd",
        alpha=0.65,
        s=32,
        edgecolors="none",
    )
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("Log(Vote Count + 1)", color=TEXT_PRIMARY)
    cbar.ax.yaxis.set_tick_params(color=TEXT_MUTED)
    ax.axhline(300, color=CYAN, linestyle=":", linewidth=1.4, label="$300M Blockbuster Threshold")
    ax.axvline(7.5, color=EMERALD, linestyle=":", linewidth=1.4, label="7.5+ High-Rating Threshold")
    ax.set_title(f"Audience Rating vs. Box-Office Revenue (n = {len(rv):,})")
    ax.set_xlabel("TMDB Rating (0 - 10)")
    ax.set_ylabel("Box-Office Revenue ($ Millions)")
    ax.legend(loc="upper left")
    saved_paths.append(_save_fig(fig, output_dir / "07_rating_vs_revenue_quadrants.png"))

    # 8. Top 10 Most Profitable Movies
    top10 = fin.nlargest(10, "profit_usd").sort_values("profit_usd", ascending=True)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    bars = ax.barh(top10["title"], top10["profit_usd"] / 1e9, color=GOLD, alpha=0.9)
    ax.set_title("Top 10 Most Profitable Movies (Profit = Revenue - Budget)", pad=12)
    ax.set_xlabel("Net Profit ($ Billions)")
    for bar, (_, row) in zip(bars, top10.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 0.03,
            bar.get_y() + bar.get_height() / 2,
            f"${w:.2f}B (Rating: {row['tmdb_rating']:.1f})",
            va="center",
            fontsize=8.8,
            color=TEXT_PRIMARY,
        )
    ax.set_xlim(0, top10["profit_usd"].max() / 1e9 * 1.28)
    saved_paths.append(_save_fig(fig, output_dir / "08_top10_profit_movies.png"))

    # 9. Runtime vs Rating & Decade Evolution
    rt = movies_df[movies_df["has_valid_runtime"] & movies_df["has_tmdb_votes"] & (movies_df["runtime_min"] <= 240)].copy()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    sns.regplot(
        data=rt,
        x="runtime_min",
        y="tmdb_rating_clean",
        scatter_kws={"alpha": 0.28, "s": 16, "color": CYAN},
        line_kws={"color": GOLD, "linewidth": 2.2},
        ax=axes[0],
    )
    axes[0].set_title("Runtime vs. TMDB Rating (<= 240 min)")
    axes[0].set_xlabel("Runtime (Minutes)")
    axes[0].set_ylabel("TMDB Rating")

    dec = (
        movies_df.dropna(subset=["release_decade"])
        .loc[lambda d: d["release_decade"] >= 1950]
        .groupby("release_decade", as_index=False)
        .agg(avg_rev=("revenue_clean_usd", "mean"), avg_rat=("tmdb_rating_clean", "mean"))
    )
    axes[1].bar(dec["release_decade"].astype(str), dec["avg_rev"] / 1e6, color=VIOLET, alpha=0.82)
    axes[1].set_title("Average Revenue per Reported Movie by Decade")
    axes[1].set_xlabel("Release Decade")
    axes[1].set_ylabel("Mean Valid Revenue ($ Millions)")
    saved_paths.append(_save_fig(fig, output_dir / "09_runtime_vs_rating_and_era.png"))

    # 10. Correlation Heatmap
    corr_cols = {
        "tmdb_rating_clean": "TMDB Rating",
        "tmdb_vote_count": "TMDB Votes",
        "ml_avg_rating": "MovieLens Rating",
        "budget_clean_usd": "Budget",
        "revenue_clean_usd": "Revenue",
        "profit_usd": "Profit",
        "runtime_min": "Runtime",
        "popularity": "Popularity",
    }
    corr_df = movies_df[list(corr_cols.keys())].rename(columns=corr_cols).corr()
    fig, ax = plt.subplots(figsize=(9.5, 7.2))
    sns.heatmap(
        corr_df,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.6,
        linecolor=BG_DARK,
        cbar_kws={"shrink": 0.85},
        ax=ax,
    )
    ax.set_title("Correlation Matrix: Ratings, Engagement, Runtime & Box-Office Financials", pad=12)
    saved_paths.append(_save_fig(fig, output_dir / "10_correlation_heatmap.png"))

    return saved_paths

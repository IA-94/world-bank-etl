"""Exploratory data analysis of World Bank observations."""

import sqlite3
from contextlib import closing

import matplotlib.pyplot as plt
import pandas as pd

from pipeline.config import DATABASE_FILE, API_PARAMS, PROJECT_ROOT

FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

def get_observations():
    """Retrieve economic observations from SQLite."""

    query = """
    SELECT year, value
    FROM observations
    WHERE database_id = ?
      AND indicator_id = ?
      AND country_code = ?
      AND year BETWEEN ? AND ?
    ORDER BY year
    """

    params = (
        API_PARAMS["DATABASE_ID"],
        API_PARAMS["INDICATOR"],
        API_PARAMS["REF_AREA"],
        API_PARAMS["timePeriodFrom"],
        API_PARAMS["timePeriodTo"],
    )

    with closing(
        sqlite3.connect(
            DATABASE_FILE.as_uri() + "?mode=ro",
            uri=True,
        )
    ) as connection:
        df = pd.read_sql_query(
            query,
            connection,
            params=params,
        )

    return df


def plot_trend(df):
    """Visualize the manufacturing share and its moving average."""

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.plot(
        df["year"],
        df["value"],
        marker="o",
        label="Annual manufacturing share",
    )

    ax.plot(
        df["year"],
        df["ma_5y"],
        linestyle="--",
        linewidth=2,
        label="Five-year moving average",
    )

    ax.set_title("Manufacturing Share of Chilean GDP")
    ax.set_xlabel("Year")
    ax.set_ylabel("Percentage of GDP")

    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "trend.png",
        dpi=150,
        bbox_inches="tight",
    )

    plt.close(fig)


def plot_annual_changes(df):
    """Visualize annual absolute changes."""

    fig, ax = plt.subplots(figsize=(12, 6))

    colors = [
        "tab:red" if value < 0 else "tab:blue"
        for value in df["annual_abs_change"].fillna(0)
    ]

    ax.bar(
        df["year"],
        df["annual_abs_change"],
        color=colors,
    )

    ax.axhline(
        y=0,
        color="black",
        linewidth=1,
    )

    ax.set_title("Annual Change in Manufacturing Share")
    ax.set_xlabel("Year")
    ax.set_ylabel("Percentage Points (pp)")

    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "annual_changes.png",
        dpi=150,
        bbox_inches="tight",
    )

    plt.close(fig)


def plot_period_averages(period_avg):
    """Visualize average manufacturing share by period."""

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(
        period_avg.index.astype(str),
        period_avg.values,
        color="tab:blue",
    )

    ax.set_title("Average Manufacturing Share by Period")
    ax.set_xlabel("Period")
    ax.set_ylabel("Average Percentage of GDP")

    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "period_averages.png",
        dpi=150,
        bbox_inches="tight",
    )

    plt.close(fig)


def main():
    """Execute exploratory data analysis."""

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    df = get_observations()

    print("--- Dataset ---")
    print(df)

    print("\n--- Dataset dimensions ---")
    print(df.shape)

    print("\n--- Descriptive statistics ---")
    print(df["value"].describe())

    # --------------------------------------------------
    # Absolute and relative change
    # --------------------------------------------------

    start_value = df["value"].iloc[0]
    end_value = df["value"].iloc[-1]

    absolute_change = end_value - start_value
    relative_change = (absolute_change / start_value) * 100

    print("\n--- Change between 2000 and 2024 ---")
    print(f"Absolute change: {absolute_change:.2f} pp")
    print(f"Relative change: {relative_change:.2f}%")

    # --------------------------------------------------
    # Annual changes
    # --------------------------------------------------

    df["annual_abs_change"] = df["value"].diff()
    df["annual_pct_change"] = df["value"].pct_change() * 100

    print("\n--- Annual changes ---")
    print(
        df[
            [
                "year",
                "value",
                "annual_abs_change",
                "annual_pct_change",
            ]
        ]
    )

    # --------------------------------------------------
    # Largest annual decrease
    # --------------------------------------------------

    min_idx = df["annual_abs_change"].idxmin()

    print("\n--- Largest annual decrease ---")
    print(
        f"Year: {df.loc[min_idx, 'year']} | "
        f"Change: {df.loc[min_idx, 'annual_abs_change']:.2f} pp"
    )

    # --------------------------------------------------
    # Largest annual increase
    # --------------------------------------------------

    max_idx = df["annual_abs_change"].idxmax()

    print("\n--- Largest annual increase ---")
    print(
        f"Year: {df.loc[max_idx, 'year']} | "
        f"Change: {df.loc[max_idx, 'annual_abs_change']:.2f} pp"
    )

    # --------------------------------------------------
    # Five-year moving average
    # --------------------------------------------------

    df["ma_5y"] = df["value"].rolling(window=5).mean()

    print("\n--- Five-year moving average ---")
    print(df[["year", "value", "ma_5y"]])

    # --------------------------------------------------
    # Average manufacturing share by period
    # --------------------------------------------------

    df["period"] = pd.cut(
        df["year"],
        bins=[1999, 2008, 2016, 2024],
        labels=[
            "2000-2008",
            "2009-2016",
            "2017-2024",
        ],
    )

    period_avg = (
        df.groupby("period", observed=True)["value"]
        .mean()
        .round(2)
    )

    print("\n--- Average manufacturing share by period ---")

    for period, avg in period_avg.items():
        print(f"{period}: {avg:.2f}%")

    # --------------------------------------------------
    # Visualizations
    # --------------------------------------------------

    plot_trend(df)
    plot_annual_changes(df)
    plot_period_averages(period_avg)


if __name__ == "__main__":
    main()

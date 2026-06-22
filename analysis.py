"""
analysis.py

Loads the Finland housing CSV, cleans it, makes four charts, and prints
four numeric findings to stdout.

Run from this folder:

    python3 analysis.py

Output:
    plots/01_nationwide_trend.png
    plots/02_by_ownership.png
    plots/03_helsinki_vs_tampere.png
    plots/04_helsinki_room_size_gap.png

Plus a short text summary printed to the terminal.
"""

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# Color palette. Trying to keep it calm and readable.
NAVY = "#1f3a5f"
NAVY_DARK = "#16294a"
WARM_GREY = "#6d665b"
ACCENT = "#c97b4a"
LIGHT_GREY = "#c9c3b8"

CSV_PATH = os.path.join(os.path.dirname(__file__), "data_raw", "finland_housing_api_data.csv")
PLOTS_DIR = os.path.join(os.path.dirname(__file__), "plots")


def _style():
    """Set up the matplotlib + seaborn defaults so every chart looks the same."""
    sns.set_theme(style="white", context="notebook")
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": WARM_GREY,
        "axes.labelcolor": NAVY_DARK,
        "axes.titlecolor": NAVY_DARK,
        "xtick.color": WARM_GREY,
        "ytick.color": WARM_GREY,
        "axes.grid": True,
        "grid.color": LIGHT_GREY,
        "grid.alpha": 0.4,
        "grid.linewidth": 0.6,
        "font.family": ["DejaVu Sans", "sans-serif"],
    })


def load_and_clean(csv_path):
    """Load the CSV, drop rows we can't use, and return a tidy DataFrame."""
    if not os.path.isfile(csv_path):
        print(f"Error: dataset not found at {csv_path}", file=sys.stderr)
        print("Run `python3 download_data.py` for instructions on where to put it.", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(csv_path)

    # Quality summary so I can see what I'm working with up front.
    print("Loaded dataset:")
    print(f"  shape: {df.shape[0]} rows x {df.shape[1]} cols")
    print(f"  nulls in value: {df['value'].isna().sum()}")
    print(f"  duplicates: {df.duplicated().sum()}")
    print()

    # Keep only the price-per-m2 rows. The other half of the dataset is
    # transaction counts, which is a different question.
    df = df[df["Information"] == "Price per square meter (eur/m2)"].copy()

    # Drop rows where the price is missing. About 8000 of the 10800 source
    # rows have null values, which I think is small-sample privacy suppression
    # in the underlying Statistics Finland data.
    df = df.dropna(subset=["value"])

    # Coerce value to numeric, just in case anything sneaks in as string.
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    # Strip + title-case the two text columns we'll filter on. This avoids
    # subtle "Helsinki " vs "Helsinki" string-mismatch bugs.
    df["Region"] = df["Region"].astype(str).str.strip().str.title()
    df["Form of ownership of plot"] = (
        df["Form of ownership of plot"].astype(str).str.strip().str.title()
    )

    # Outlier filter. 500 EUR/m2 is below any plausible city housing price,
    # and 10000 EUR/m2 is above the top end of Helsinki. I learned this is
    # called outlier filtering and it matters a lot for averages.
    before = len(df)
    df = df[(df["value"] >= 500) & (df["value"] <= 10000)].copy()
    after = len(df)
    print(f"After cleaning + outlier filter: {after} rows (dropped {before - after})")
    print()

    return df


def _whole_country_aggregate(df):
    """The 'one row per year' slice for the nationwide trend.

    Whole Country is the only region that has the full aggregate combination
    (Building types total + Total rooms + Plot Forms In Total). City-level
    regions only have detail rows.
    """
    return df[
        (df["Region"] == "Whole Country")
        & (df["Building type"] == "Building types total")
        & (df["Number of rooms"] == "Total")
        & (df["Form of ownership of plot"] == "Plot Forms In Total")
    ].copy().sort_values("Year")


def plot_1_nationwide_trend(df, out_path):
    nationwide = _whole_country_aggregate(df)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(nationwide["Year"], nationwide["value"],
            color=NAVY, linewidth=2.4, marker="o", markersize=6,
            markerfacecolor=ACCENT, markeredgecolor="white", markeredgewidth=1.2)

    ax.set_title("Finland nationwide average price per m², 2015 to 2024",
                 fontsize=13, loc="left", pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("EUR per m²")
    ax.set_xticks(sorted(nationwide["Year"].unique()))

    for _, row in nationwide.iterrows():
        ax.text(row["Year"], row["value"] + 30, f"€{int(row['value']):,}",
                ha="center", fontsize=8, color=NAVY_DARK)

    sns.despine(ax=ax)
    plt.tight_layout()
    plt.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close()


def plot_2_by_ownership(df, out_path):
    """Whole Country, Blocks of flats Total rooms, broken down by ownership.

    The 'Building types total' aggregate row only has the 'Plot Forms In Total'
    ownership label, so to see the Own vs Rented split I have to use the
    'Blocks of flats' Total-rooms row instead. (It took me a while to figure
    this out from the data.)
    """
    sliced = df[
        (df["Region"] == "Whole Country")
        & (df["Building type"] == "Blocks of flats")
        & (df["Number of rooms"] == "Total")
        & (df["Form of ownership of plot"].isin(["Own Plot", "Rented Plot"]))
    ].copy().sort_values(["Form of ownership of plot", "Year"])

    fig, ax = plt.subplots(figsize=(9, 5))
    palette = {"Own Plot": NAVY, "Rented Plot": ACCENT}

    sns.lineplot(
        data=sliced,
        x="Year", y="value", hue="Form of ownership of plot",
        marker="o", linewidth=2.2, palette=palette, ax=ax,
    )

    ax.set_title("Nationwide price per m², by plot ownership form",
                 fontsize=13, loc="left", pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("EUR per m²")
    ax.set_xticks(sorted(sliced["Year"].unique()))
    ax.legend(title=None, frameon=False, loc="best")

    sns.despine(ax=ax)
    plt.tight_layout()
    plt.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close()


def _city_total_blocks(df, region):
    """One row per year for a city: Blocks of flats, averaged across the available
    detail rows (room sizes and ownership types).

    City rows in this dataset don't include the same aggregate cross-cut that
    Whole Country has, and the "Total" rooms row is missing in several years.
    So I'm taking the unweighted mean across the detail rows for each year.
    Blocks of flats is the common urban housing type.
    """
    sliced = df[
        (df["Region"] == region)
        & (df["Building type"] == "Blocks of flats")
        & (df["Number of rooms"] != "Total")  # avoid mixing aggregate + detail
    ].copy()
    out = (
        sliced.groupby("Year", as_index=False)["value"]
        .mean()
        .sort_values("Year")
    )
    out["Region"] = region
    return out


def plot_3_helsinki_vs_tampere(df, out_path):
    hki = _city_total_blocks(df, "Helsinki")
    tre = _city_total_blocks(df, "Tampere")
    combined = pd.concat([hki, tre], ignore_index=True)

    fig, ax = plt.subplots(figsize=(9, 5))
    palette = {"Helsinki": NAVY, "Tampere": ACCENT}

    sns.lineplot(
        data=combined,
        x="Year", y="value", hue="Region",
        marker="o", linewidth=2.4, palette=palette, ax=ax,
    )

    ax.set_title("Helsinki vs Tampere, average price per m² (Blocks of flats)",
                 fontsize=13, loc="left", pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("EUR per m²")
    ax.set_xticks(sorted(combined["Year"].unique()))
    ax.legend(title=None, frameon=False, loc="best")

    sns.despine(ax=ax)
    plt.tight_layout()
    plt.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close()


def plot_4_helsinki_room_size_gap(df, out_path):
    """Helsinki only, one line per Number of rooms.

    Smaller apartments cost more per m² because the kitchen and bathroom are
    fixed-cost over a smaller floor area. I wanted to see how big the gap is
    and whether it shifts year to year.
    """
    sliced = df[
        (df["Region"] == "Helsinki")
        & (df["Building type"] == "Blocks of flats")
        & (df["Number of rooms"].isin(["One-room flat", "Two-room flat", "Three-room flat+"]))
    ].copy()
    # Average across ownership types so each (year, room) gives a single point.
    sliced = (
        sliced.groupby(["Year", "Number of rooms"], as_index=False)["value"]
        .mean()
        .sort_values(["Number of rooms", "Year"])
    )

    fig, ax = plt.subplots(figsize=(9, 5))
    palette = {
        "One-room flat": ACCENT,
        "Two-room flat": NAVY,
        "Three-room flat+": WARM_GREY,
    }

    sns.lineplot(
        data=sliced,
        x="Year", y="value", hue="Number of rooms",
        marker="o", linewidth=2.2, palette=palette, ax=ax,
    )

    ax.set_title("Helsinki price per m², by apartment size (Blocks of flats)",
                 fontsize=13, loc="left", pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("EUR per m²")
    ax.set_xticks(sorted(sliced["Year"].unique()))
    ax.legend(title=None, frameon=False, loc="best")

    sns.despine(ax=ax)
    plt.tight_layout()
    plt.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close()


def compute_findings(df):
    """Compute the four numeric findings the README references."""
    # Helsinki 2024 average: mean of available Blocks of flats Total ownership rows.
    hki_2024 = _city_total_blocks(df, "Helsinki")
    hki_2024_avg = float(hki_2024[hki_2024["Year"] == 2024]["value"].iloc[0])

    # Helsinki / Tampere ratio in 2024.
    tre_2024 = _city_total_blocks(df, "Tampere")
    tre_2024_avg = float(tre_2024[tre_2024["Year"] == 2024]["value"].iloc[0])
    helsinki_over_tampere = hki_2024_avg / tre_2024_avg

    # 1-room vs 3-room gap in Helsinki 2024 (percent).
    hki_rooms_2024 = df[
        (df["Region"] == "Helsinki")
        & (df["Year"] == 2024)
        & (df["Building type"] == "Blocks of flats")
    ]
    one_room = float(
        hki_rooms_2024[hki_rooms_2024["Number of rooms"] == "One-room flat"]["value"].mean()
    )
    three_room = float(
        hki_rooms_2024[hki_rooms_2024["Number of rooms"] == "Three-room flat+"]["value"].mean()
    )
    one_vs_three_pct = (one_room / three_room - 1) * 100

    # Nationwide growth 2015 to 2024 from the aggregate slice.
    nat = _whole_country_aggregate(df).set_index("Year")["value"]
    nationwide_growth_pct = (nat.loc[2024] / nat.loc[2015] - 1) * 100

    return {
        "helsinki_2024_avg": hki_2024_avg,
        "helsinki_over_tampere_2024": helsinki_over_tampere,
        "helsinki_1room_vs_3room_2024_pct": one_vs_three_pct,
        "nationwide_growth_2015_to_2024_pct": nationwide_growth_pct,
    }


def main():
    _style()
    df = load_and_clean(CSV_PATH)

    os.makedirs(PLOTS_DIR, exist_ok=True)

    print("Generating plots...")
    plot_1_nationwide_trend(df, os.path.join(PLOTS_DIR, "01_nationwide_trend.png"))
    print("  -> plots/01_nationwide_trend.png")
    plot_2_by_ownership(df, os.path.join(PLOTS_DIR, "02_by_ownership.png"))
    print("  -> plots/02_by_ownership.png")
    plot_3_helsinki_vs_tampere(df, os.path.join(PLOTS_DIR, "03_helsinki_vs_tampere.png"))
    print("  -> plots/03_helsinki_vs_tampere.png")
    plot_4_helsinki_room_size_gap(df, os.path.join(PLOTS_DIR, "04_helsinki_room_size_gap.png"))
    print("  -> plots/04_helsinki_room_size_gap.png")
    print()

    findings = compute_findings(df)
    print("Findings:")
    print(f"  Helsinki 2024 average price per m²:           "
          f"{findings['helsinki_2024_avg']:,.0f} EUR")
    print(f"  Helsinki / Tampere ratio in 2024:             "
          f"{findings['helsinki_over_tampere_2024']:.2f}x")
    print(f"  Helsinki 1-room vs 3-room gap in 2024:        "
          f"{findings['helsinki_1room_vs_3room_2024_pct']:+.1f}%")
    print(f"  Whole-country growth 2015 to 2024:            "
          f"{findings['nationwide_growth_2015_to_2024_pct']:+.1f}%")
    print()
    print("Done.")


if __name__ == "__main__":
    main()

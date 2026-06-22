"""
analysis.py

A beginner walk through the Finland housing dataset. I wanted to know how
prices changed across cities and apartment sizes between 2015 and 2024.

Run from this folder:
    python3 analysis.py

This script produces four PNG charts in plots/ and prints four numeric
findings to the terminal.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Colors I'm reusing across all the plots so they feel like one project.
NAVY = "#1f3a5f"
NAVY_DARK = "#16294a"
WARM_GREY = "#6d665b"
ACCENT = "#c97b4a"
LIGHT_GREY = "#c9c3b8"

# Set up the matplotlib + seaborn defaults so all four charts look consistent.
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


# ============================================================================
# Load and poke at the data
# ============================================================================

csv_path = os.path.join(os.path.dirname(__file__), "data_raw", "finland_housing_api_data.csv")
df = pd.read_csv(csv_path)

print("Loaded the CSV:")
print("  shape:", df.shape)
print()

print("First few rows:")
print(df.head())
print()

print("Null counts per column:")
print(df.isnull().sum())
print()
# huh, 8049 nulls out of 10800. weird. let me see why

print("Unique values in 'Information':")
print(df["Information"].unique())
print()
# ok so half the rows are "Number" (transaction counts) and half are price.
# I bet the "Number" rows are where most of the value nulls live, or that
# the source data suppresses small-sample cells. Let me move on and find out.


# ============================================================================
# Clean the data, step by step
# ============================================================================

# Keep only the price-per-m2 rows. The "Number" rows are transaction counts,
# which is a different question.
df = df[df["Information"] == "Price per square meter (eur/m2)"]
print(f"After filtering to price rows: {df.shape[0]} rows")

# Drop rows where the price is null. There are still a lot of nulls even
# after the Information filter, which I think is Statistics Finland
# suppressing cells that come from too few transactions.
# I tried filtering by Region first but got an empty frame. Turns out I needed
# to filter Information first. Sequence matters.
# df_price = df.dropna()   # tried this first, way too aggressive, dropped almost everything
df = df.dropna(subset=["value"])
print(f"After dropping null prices: {df.shape[0]} rows")

# Coerce value to numeric in case anything sneaks in as a string.
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df = df.dropna(subset=["value"])

# Strip and title-case the two text columns I'll filter on. Without this,
# "Helsinki " and "Helsinki" count as different categories in pandas. That
# bug ate an hour of my life.
df = df.copy()  # the .copy() avoids SettingWithCopyWarning later
df["Region"] = df["Region"].str.strip().str.title()
df["Form of ownership of plot"] = df["Form of ownership of plot"].str.strip().str.title()

# Outlier filter. 500 EUR/m² is way below any plausible city price, and
# 10000 EUR/m² is above the top of central Helsinki. I learned this is
# called outlier filtering and it matters a lot for averages.
before = len(df)
df = df[(df["value"] >= 500) & (df["value"] <= 10000)].copy()
print(f"After outlier filter (500 to 10000 EUR/m²): {len(df)} rows (dropped {before - len(df)})")
print()

print("Cities I have data for after cleaning:")
print(df["Region"].value_counts())
print()


# ============================================================================
# Set up the plots folder
# ============================================================================

plots_dir = os.path.join(os.path.dirname(__file__), "plots")
os.makedirs(plots_dir, exist_ok=True)


# ============================================================================
# Plot 1: nationwide price trend
# ============================================================================
# Whole Country is the only region with a fully aggregated row:
#   Building types total + Total rooms + Plot Forms In Total
# One row per year. The cleanest possible trend line for the country.

nationwide = df[
    (df["Region"] == "Whole Country")
    & (df["Building type"] == "Building types total")
    & (df["Number of rooms"] == "Total")
    & (df["Form of ownership of plot"] == "Plot Forms In Total")
].sort_values("Year")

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
plt.savefig(os.path.join(plots_dir, "01_nationwide_trend.png"), dpi=140, bbox_inches="tight")
plt.close()
print("Saved plots/01_nationwide_trend.png")


# ============================================================================
# Plot 2: nationwide by plot ownership
# ============================================================================
# The "Building types total" aggregate only has "Plot Forms In Total" ownership,
# not the Own/Rented split. To see Own vs Rented I have to step down to
# "Blocks of flats" / Total rooms. Took me a while of staring at value_counts()
# to figure out which slice carried the ownership breakdown.

by_ownership = df[
    (df["Region"] == "Whole Country")
    & (df["Building type"] == "Blocks of flats")
    & (df["Number of rooms"] == "Total")
    & (df["Form of ownership of plot"].isin(["Own Plot", "Rented Plot"]))
].sort_values(["Form of ownership of plot", "Year"])

fig, ax = plt.subplots(figsize=(9, 5))
sns.lineplot(
    data=by_ownership,
    x="Year", y="value", hue="Form of ownership of plot",
    marker="o", linewidth=2.2,
    palette={"Own Plot": NAVY, "Rented Plot": ACCENT},
    ax=ax,
)
ax.set_title("Nationwide price per m², by plot ownership form",
             fontsize=13, loc="left", pad=12)
ax.set_xlabel("Year")
ax.set_ylabel("EUR per m²")
ax.set_xticks(sorted(by_ownership["Year"].unique()))
ax.legend(title=None, frameon=False, loc="best")
sns.despine(ax=ax)
plt.tight_layout()
plt.savefig(os.path.join(plots_dir, "02_by_ownership.png"), dpi=140, bbox_inches="tight")
plt.close()
print("Saved plots/02_by_ownership.png")


# ============================================================================
# Plot 3: Helsinki vs Tampere
# ============================================================================
# City rows don't have the same big aggregate that Whole Country does, and the
# "Total rooms" row is missing for some years. So for the city comparison I
# pick "Blocks of flats" and average across whatever room and ownership rows
# the dataset has for each year. Unweighted mean, which is rough but works.

city_blocks = df[
    (df["Region"].isin(["Helsinki", "Tampere"]))
    & (df["Building type"] == "Blocks of flats")
    & (df["Number of rooms"] != "Total")  # avoid mixing aggregate + detail
]
city_yearly = city_blocks.groupby(["Region", "Year"], as_index=False)["value"].mean()

fig, ax = plt.subplots(figsize=(9, 5))
sns.lineplot(
    data=city_yearly,
    x="Year", y="value", hue="Region",
    marker="o", linewidth=2.4,
    palette={"Helsinki": NAVY, "Tampere": ACCENT},
    ax=ax,
)
ax.set_title("Helsinki vs Tampere, average price per m² (Blocks of flats)",
             fontsize=13, loc="left", pad=12)
ax.set_xlabel("Year")
ax.set_ylabel("EUR per m²")
ax.set_xticks(sorted(city_yearly["Year"].unique()))
ax.legend(title=None, frameon=False, loc="best")
sns.despine(ax=ax)
plt.tight_layout()
plt.savefig(os.path.join(plots_dir, "03_helsinki_vs_tampere.png"), dpi=140, bbox_inches="tight")
plt.close()
print("Saved plots/03_helsinki_vs_tampere.png")


# ============================================================================
# Plot 4: Helsinki by apartment size
# ============================================================================
# Small flats are usually more expensive per m² because the kitchen and
# bathroom are fixed-cost spread over less floor area. I wanted to see the gap.

hki_rooms = df[
    (df["Region"] == "Helsinki")
    & (df["Building type"] == "Blocks of flats")
    & (df["Number of rooms"].isin(["One-room flat", "Two-room flat", "Three-room flat+"]))
]
hki_rooms_yearly = (
    hki_rooms.groupby(["Year", "Number of rooms"], as_index=False)["value"].mean()
    .sort_values(["Number of rooms", "Year"])
)

fig, ax = plt.subplots(figsize=(9, 5))
sns.lineplot(
    data=hki_rooms_yearly,
    x="Year", y="value", hue="Number of rooms",
    marker="o", linewidth=2.2,
    palette={
        "One-room flat": ACCENT,
        "Two-room flat": NAVY,
        "Three-room flat+": WARM_GREY,
    },
    ax=ax,
)
ax.set_title("Helsinki price per m², by apartment size (Blocks of flats)",
             fontsize=13, loc="left", pad=12)
ax.set_xlabel("Year")
ax.set_ylabel("EUR per m²")
ax.set_xticks(sorted(hki_rooms_yearly["Year"].unique()))
ax.legend(title=None, frameon=False, loc="best")
sns.despine(ax=ax)
plt.tight_layout()
plt.savefig(os.path.join(plots_dir, "04_helsinki_room_size_gap.png"), dpi=140, bbox_inches="tight")
plt.close()
print("Saved plots/04_helsinki_room_size_gap.png")


# ============================================================================
# Findings
# ============================================================================

# Helsinki 2024 average (across blocks of flats, all rooms, both ownerships).
hki_2024 = city_yearly[
    (city_yearly["Region"] == "Helsinki") & (city_yearly["Year"] == 2024)
]["value"].iloc[0]

# Tampere 2024 average for the ratio.
tre_2024 = city_yearly[
    (city_yearly["Region"] == "Tampere") & (city_yearly["Year"] == 2024)
]["value"].iloc[0]
hki_over_tre = hki_2024 / tre_2024

# 1-room vs 3-room gap in Helsinki 2024.
hki_2024_rooms = (
    hki_rooms[hki_rooms["Year"] == 2024]
    .groupby("Number of rooms")["value"].mean()
)
one_room = hki_2024_rooms.loc["One-room flat"]
three_room = hki_2024_rooms.loc["Three-room flat+"]
one_vs_three_pct = (one_room / three_room - 1) * 100

# Nationwide growth 2015 to 2024.
nat_by_year = nationwide.set_index("Year")["value"]
growth_pct = (nat_by_year.loc[2024] / nat_by_year.loc[2015] - 1) * 100

print()
print("Findings:")
print(f"  Helsinki 2024 average price per m²:           {hki_2024:,.0f} EUR")
print(f"  Helsinki / Tampere ratio in 2024:             {hki_over_tre:.2f}x")
print(f"  Helsinki 1-room vs 3-room gap in 2024:        {one_vs_three_pct:+.1f}%")
print(f"  Whole-country growth 2015 to 2024:            {growth_pct:+.1f}%")
print()
print("Done.")

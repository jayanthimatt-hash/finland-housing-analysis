# Finland housing analysis

I wanted to know how Finnish housing prices changed across cities and apartment sizes between 2015 and 2024. The data lives on Kaggle thanks to [yanakrylova](https://www.kaggle.com/yanakrylova), who scraped it from Statistics Finland.

## The dataset

Source: [Finland Housing Market Data 2015-2024](https://www.kaggle.com/datasets/yanakrylova/finland-housing-market-data-20152024) on Kaggle, originally pulled from [Statistics Finland](https://www.stat.fi/) (Tilastokeskus). All credit to them for the underlying figures.

- 10,800 rows by 7 columns
- Years 2015 through 2024
- Cities and regions covered: Helsinki, Espoo-Kauniainen, Vantaa, Greater Helsinki, Tampere, Turku, Oulu, Jyväskylä, plus several "rest of region" rollups and Whole Country
- Two measurements per row: price per m² in euros, and number of transactions
- Three slicing dimensions: building type (Blocks of flats / Terraced houses / aggregate), number of rooms (1 / 2 / 3+ / aggregate), and form of plot ownership (Own / Rented / aggregate)

## What I did

A short cleaning pipeline, all in `analysis.py`. Steps:

- Read the CSV with pandas.
- Filtered to only the `Price per square meter (eur/m2)` rows (the other half of the dataset is transaction counts, which is a separate question).
- Dropped rows where `value` was null. That dropped about three-quarters of the rows, which surprised me. I think it's small-sample privacy suppression in the source.
- Coerced `value` to numeric so I could safely run comparisons on it.
- Stripped and title-cased the `Region` and `Form of ownership of plot` columns. I learned the hard way that `"Helsinki "` and `"Helsinki"` count as different categories in pandas, and that one bug ate an hour.
- Filtered to keep only rows with 500 ≤ value ≤ 10000 EUR/m². I learned this is called outlier filtering. The bounds knock out the few impossible-looking rows without cutting any plausible city data.
- Used `.copy()` after each filter because pandas was warning me about `SettingWithCopyWarning`. I now understand why that warning exists.

For the four charts, I picked slices that work consistently across regions:

- Whole Country trend uses the aggregate row (`Building types total` / `Total` rooms / `Plot Forms In Total`).
- Whole Country by ownership uses `Blocks of flats / Total rooms` because that's where the Own vs Rented split lives.
- City comparisons (Helsinki vs Tampere) use `Blocks of flats`, averaging across whatever room and ownership rows the dataset has for each year.
- Helsinki by room size uses `Blocks of flats`, broken out by room category.

## Key findings

Helsinki averaged `7,307` EUR/m² in 2024 for blocks of flats. The gap between 1-room and 3-room+ flats in Helsinki in 2024 was about `11.1` percent, which surprised me because I'd expected a bigger spread (small flats cost more per m² because the kitchen and bathroom are fixed-cost over less floor area).

Helsinki sat at roughly `Helsinki was 1.53 times more expensive than Tampere`× the price of Tampere in 2024, which lines up with what you'd expect: capital city premium. Across the whole country the average price per m² grew by `33.2 percent` percent between 2015 and 2024, with a clear dip in 2023 that the news at the time attributed to the rate hikes.

Run `python analysis.py` to see the numbers printed to your terminal. The four placeholders above match the four numeric findings in that order.

## What I learned

- Pandas filtering is just boolean masks. Once that clicked, the whole library got simpler. `df[df["col"] == "x"]` reads cleanly once you stop fighting it.
- `.copy()` after a chained filter avoids `SettingWithCopyWarning`. The warning is real, not cosmetic. I learned this when an in-place edit silently didn't apply.
- `dropna(subset=["col"])` drops by a single column instead of any-null, which is what I usually want.
- Seaborn's `hue` parameter is how you get one line per category in a line plot without writing a loop. I'd been doing the loop version before I learned this.
- Outlier filtering matters a lot for averages. A handful of bogus rows can swing a mean by hundreds of euros.
- Aggregate rows and detail rows can both exist in the same dataset, and you have to pick which to use or you'll double-count.

I used Claude as a tutor when I got stuck on the cleaning steps. The analysis and the conclusions are mine; the AI was the tutor that explained the tools.

## From the synthetic version to real data

I started this project with synthetic data while I was learning pandas. Once I got more comfortable, I came back and redid the whole thing on the real Kaggle dataset. The biggest surprise was how many rows in the source file have missing values for the price column. About 75% of the rows are null, and it turns out the underlying data product (Statistics Finland) hides cells when the sample is too small. So the real dataset is sparser than I expected, and you have to be careful which slices you ask for.

## Things I'm still figuring out

- Why are so many rows null? I'm pretty sure it's privacy suppression for small samples, but I'd like to confirm by reading the original Statistics Finland documentation.
- The `Plot forms in total` value is the aggregate of `Own Plot` and `Rented Plot`, but the math doesn't quite add to a clean mean. There's probably a weight (number of transactions) I'm not using.
- A few rows at the top of the price range look high. I'm not sure if those are luxury new-builds in central Helsinki or data-entry errors. The outlier filter handles the worst of it but I'd like to look at the rest.

## Getting the dataset

I downloaded the CSV manually from the Kaggle page linked above and put it in `data_raw/`. The repo already includes the file so you don't have to do this unless you want to start fresh.

If you're cloning this and want to reproduce: download the ZIP from the [Kaggle dataset page](https://www.kaggle.com/datasets/yanakrylova/finland-housing-market-data-20152024) (free account required), extract it, and put `finland_housing_api_data.csv` into `data_raw/`.

## How to run this

You need Python 3.9 or newer. Open Terminal (Mac/Linux) or PowerShell (Windows) and:

```bash
# 1. Go into this project folder
cd finland-housing-analysis

# 2. Create a fresh virtual environment
python3 -m venv .venv

# 3. Activate it
#    Mac/Linux:
source .venv/bin/activate
#    Windows PowerShell:
.venv\Scripts\Activate.ps1

# 4. Install the three dependencies
pip install -r requirements.txt

# 5. Run the analysis. This produces the four PNG charts in plots/
#    and prints the four numeric findings to your terminal.
python analysis.py
```

You'll see:

- The CSV's shape and a peek at the first few rows.
- Null counts per column.
- The unique values in the `Information` column.
- How many rows survive each cleaning step.
- Four `Saved plots/...` lines as each chart is written.
- A `Findings:` block with the four numbers used in the section above.

Open the PNGs in `plots/` in any image viewer to see the charts.

## Files

```
finland-housing-analysis/
├── README.md
├── requirements.txt
├── analysis.py                 (the analysis pipeline)
├── data_raw/
│   └── finland_housing_api_data.csv
└── plots/
    ├── 01_nationwide_trend.png
    ├── 02_by_ownership.png
    ├── 03_helsinki_vs_tampere.png
    └── 04_helsinki_room_size_gap.png
```

<!-- TODO: try a grouped bar chart instead of a line for the ownership comparison in v2 -->

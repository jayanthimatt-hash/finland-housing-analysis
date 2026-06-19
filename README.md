# Finland housing analysis

> The question: how have apartment prices moved across the major Finnish cities over the last ten years, and what's the most interesting thing in that picture?

I built this as my first proper pandas project. The picking-the-question part actually took longer than the code. I'd noticed I keep arguing with friends about whether Helsinki is "expensive" compared to Tampere or Turku, so I figured I'd get the numbers and stop having that argument with my gut.

A note before anything else: **the data here is synthetic.** I generated it with `generate_data.py` to look like what news coverage suggests is the rough shape of the Finnish market (rising 2015 to 2022, dip with the rate hikes in 2023 and 2024, partial recovery in 2025). The exact numbers are made up. I'd love to redo this with real Tilastokeskus data once I figure out their API, but for now this is plausible-shaped data, not real.

## What I did

Five Finnish cities (Helsinki, Espoo, Tampere, Turku, Oulu), four apartment sizes (1-room, 2-room, 3-room, 4+ rooms), eleven years of data (2015 through 2025). 220 rows total.

I built three plots:

1. **`01_price_trend_by_city.png`** ... price per m² for 2-room apartments, one line per city, over the eleven years.
2. **`02_price_by_apartment_size.png`** ... average 2025 price per m² for each apartment size category. Shows how smaller apartments cost a lot more per square meter.
3. **`03_yoy_growth.png`** ... year-over-year percentage change for the same 2-room apartments, with a reference line at zero so the dip years jump out.

## What I found

- **Helsinki 2-room rose from about €4,400 to €5,400 per m²** across the eleven years, a 24% gain. Oulu rose 20% over the same window. The story isn't "Helsinki crushed everywhere else" so much as "Helsinki is still the most expensive in absolute terms by a wide margin, but smaller cities grew nearly as much in percent." That surprised me. I expected Helsinki to have pulled away more.
- **The 2023-2024 dip is visible in every city, and bigger in smaller cities.** Turku takes the worst single-year hit (about -8% in 2024 in my model). Helsinki dips too but less. The narrative I'd heard ("smaller cities hurt more when rates jump") seems to be in the data, at least the way I modeled it.
- **1-room apartments cost about 65% more per m² than 4+ room apartments in Helsinki, 2025.** This is the gap I'd most want to push on if I were doing this for a real analysis. It's a known pattern (fixed-cost components like kitchens and bathrooms get spread over fewer square meters in studios) but the size of the gap is striking.

## Limitations (the part I want to be honest about)

- Synthetic data, modeled on what I've read but not pulled from a real source. Don't quote any of these numbers anywhere they matter.
- I am not controlling for anything. Apartment age, neighborhood, floor level, building condition, anything. Real housing analysis is mostly about those controls, and this isn't doing any of them. So "Helsinki prices rose 24%" is at best a rough average and probably hides a lot of variation between, say, Töölö and Itäkeskus.
- I'm using mean prices. Real housing data uses medians because the mean is sensitive to a few very expensive sales. I picked mean here because the synthetic data doesn't have the long tail; with real data I'd switch.
- No statistical tests, just descriptive plots. Beginner-honest: I don't yet know which tests would even be the right ones for this kind of time series.

## How to run it yourself

You need Python 3.9 or newer installed. Open Terminal (Mac/Linux) or PowerShell (Windows) and:

```bash
# 1. Go into this project folder
cd finland-housing-analysis

# 2. Create a fresh virtual environment so this doesn't pollute your system Python
python3 -m venv .venv

# 3. Activate it
#    Mac/Linux:
source .venv/bin/activate
#    Windows PowerShell:
.venv\Scripts\Activate.ps1

# 4. Install the two dependencies
pip install -r requirements.txt

# 5. (Optional) regenerate the dataset. housing_data.csv is already in the folder,
#    so you can skip this and go straight to step 6.
python generate_data.py

# 6. Run the analysis. This produces the three PNG charts in plots/.
python analysis.py
```

What you should see:

- `generate_data.py` (if you run it) prints `Wrote 220 rows to housing_data.csv` and a sample of the first few rows.
- `analysis.py` prints `Saved plots/01_price_trend_by_city.png` (and 02, 03), then a short summary block: Helsinki and Oulu 2-room price changes 2015 to 2025, the biggest single-year drop, and the 1-room price premium in Helsinki for 2025.
- After it finishes, look in `plots/` for the three PNG files. Open them in any image viewer.

You'll see a `FutureWarning` from pandas about using `float()` on a single-element Series. I know about it. I want to fix it (the right pattern is `.iloc[0]` first) but I left it in because I'd rather show the version I actually wrote than a polished-up one. The script still produces correct output. <!-- TODO: clean up the float(series) warnings -->

## What I learned building this

- `df.pivot()` is much cleaner than `groupby` + `unstack` for "one line per category" plots. Worth knowing this pattern.
- Default alphabetical sorting of categorical axes is rarely what I actually want. I had to manually reorder "1-room, 2-room, 3-room, 4+ rooms" because pandas was putting them in a weird order.
- `pct_change()` for year-over-year is built in. I was about to write the calculation by hand and ChatGPT pointed me at it.
- Putting value labels on top of bars with `ax.text` made the chart way more readable. Small thing, big difference.
- Save the plots, don't `plt.show()`. I went back and forth on this. For something that's going in a repo, saving PNGs is the right answer because then the rendered output is part of the deliverable.

## Files

```
finland-housing-analysis/
├── README.md
├── requirements.txt       (pandas + matplotlib)
├── generate_data.py       (generates housing_data.csv from my made-up trend assumptions)
├── analysis.py            (the actual analysis script; produces the plots)
├── housing_data.csv       (220 rows of synthetic data)
└── plots/
    ├── 01_price_trend_by_city.png
    ├── 02_price_by_apartment_size.png
    └── 03_yoy_growth.png
```

## Things I want to do next

- Pull real data from Tilastokeskus once I figure out their open data API.
- Add Espoo / Helsinki / Vantaa as a "metropolitan area" combined view.
- Try the same analysis with rental prices, not sale prices. The rental market has moved differently and the comparison would be interesting.

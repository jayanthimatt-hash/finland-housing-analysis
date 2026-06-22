# Finland housing analysis

A small project looking at how Finnish housing prices changed between 2015 and 2024. Real data from a Kaggle dump of Statistics Finland figures, cleaned and plotted with pandas + matplotlib + seaborn.

## The dataset

[Finland Housing Market Data 2015-2024](https://www.kaggle.com/datasets/yanakrylova/finland-housing-market-data-20152024) on Kaggle, scraped by [yanakrylova](https://www.kaggle.com/yanakrylova) from [Statistics Finland](https://www.stat.fi/). All credit to them for the underlying figures. I downloaded the CSV from Kaggle and put it in `data_raw/`.

## Findings

- Helsinki averaged about **7,307 EUR/m²** in 2024 for blocks of flats.
- That's roughly **1.53×** the price per m² of Tampere in the same year.
- One-room flats in Helsinki cost **+11.1%** more per m² than three-room+ flats in 2024.
- Nationwide average grew by **+33.2%** between 2015 and 2024, with a clear dip in 2023.

## How to run this

```bash
cd finland-housing-analysis
python3 -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python analysis.py
```

Produces four PNG charts in `plots/` and prints the four findings to the terminal.

<!-- TODO: try a grouped bar chart instead of a line for the ownership comparison in v2 -->

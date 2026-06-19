"""
Generate synthetic Finnish housing data.

I wrote this so I'd have something realistic-looking to practice pandas on.
The price levels and the rough shape of the trend (rising 2015-2022,
flattening/dipping in 2023-2024 with the rate hikes, partial recovery in 2025)
are modeled on what I've read in news coverage of the Finnish housing market.
The exact numbers are made up.

Run this script once to (re)generate housing_data.csv.
"""

import csv
import random

random.seed(11)  # so the output is the same every time I run it

# Cities and a rough "base" price per square meter in 2015, for a 2-room apt.
# These are ballpark figures from news coverage I read, not pulled from a real source.
CITY_BASE_2015 = {
    "Helsinki": 4400,
    "Espoo":    3700,
    "Tampere":  2700,
    "Turku":    2400,
    "Oulu":     1950,
}

# Multipliers for apartment size. Smaller apartments cost more per m².
# (A 25 m² studio in central Helsinki is way more expensive per m² than a 110 m² family flat.)
SIZE_MULT = {
    "1-room":      1.30,
    "2-room":      1.00,
    "3-room":      0.88,
    "4+ rooms":    0.78,
}

# Year-over-year growth assumptions.
# I'm modeling: rising through 2022, dip in 2023 and 2024 with high interest rates,
# small bounce-back in 2025.
YOY_GROWTH = {
    2015: 0.000,
    2016: 0.025,
    2017: 0.038,
    2018: 0.041,
    2019: 0.032,
    2020: 0.018,   # pandemic year, mostly flat with regional variation
    2021: 0.067,   # post-pandemic surge
    2022: 0.045,
    2023: -0.038,  # rate hike pain
    2024: -0.022,
    2025: 0.015,
}

# How sticky Helsinki is vs. smaller cities during the downturn.
# Helsinki and Espoo held up better; Oulu and Turku dipped more.
CITY_DOWNTURN_RESILIENCE = {
    "Helsinki": 1.0,
    "Espoo":    1.0,
    "Tampere":  0.85,
    "Turku":    0.75,
    "Oulu":     0.70,
}

rows = []
for city, base in CITY_BASE_2015.items():
    for size, mult in SIZE_MULT.items():
        price = base * mult
        for year in sorted(YOY_GROWTH.keys()):
            growth = YOY_GROWTH[year]
            # In downturn years, smaller-resilience cities take more of the hit.
            if growth < 0:
                growth = growth * (2 - CITY_DOWNTURN_RESILIENCE[city])
            price = price * (1 + growth)

            # Add a little random noise so the chart doesn't look unnaturally clean.
            noise = random.gauss(0, 0.012)
            observed_price = round(price * (1 + noise), 0)

            # Made-up volume figures so I have a "transactions" column to play with.
            # Smaller cities have lower volume; smaller apartments transact more often.
            base_volume = {
                "Helsinki": 1800, "Espoo": 800, "Tampere": 700, "Turku": 500, "Oulu": 400,
            }[city]
            size_volume_mult = {
                "1-room": 1.4, "2-room": 1.2, "3-room": 0.9, "4+ rooms": 0.5,
            }[size]
            transactions = int(base_volume * size_volume_mult * (1 + random.gauss(0, 0.07)))

            rows.append({
                "year": year,
                "city": city,
                "apartment_size": size,
                "price_per_m2_eur": int(observed_price),
                "transactions": transactions,
            })

out_path = "housing_data.csv"
with open(out_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"Wrote {len(rows)} rows to {out_path}")
print("Sample of the data:")
for r in rows[:5]:
    print(" ", r)

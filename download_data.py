"""
download_data.py

This project uses the "Finland Housing Market Data 2015-2024" dataset from
Kaggle, scraped from Statistics Finland by yanakrylova. It's free but you do
need a Kaggle account to grab the ZIP.

This script does NOT download anything by itself (no kagglehub, no auth, no
network calls). It just tells you where to put the file once you have it.

If the CSV is already in this folder under data_raw/, you don't need to run
this at all. analysis.py reads it directly.

Usage:
    python3 download_data.py
    python3 download_data.py --from /path/to/finland_housing_api_data.csv

The --from option just copies an existing CSV into the right place for you.
"""

import argparse
import os
import shutil
import sys

DATASET_URL = "https://www.kaggle.com/datasets/yanakrylova/finland-housing-market-data-20152024"
TARGET_PATH = os.path.join(os.path.dirname(__file__), "data_raw", "finland_housing_api_data.csv")


def main():
    parser = argparse.ArgumentParser(description="Set up the Finland housing CSV.")
    parser.add_argument("--from", dest="src", help="Path to an existing finland_housing_api_data.csv to copy into place")
    args = parser.parse_args()

    target_dir = os.path.dirname(TARGET_PATH)
    os.makedirs(target_dir, exist_ok=True)

    if args.src:
        if not os.path.isfile(args.src):
            print(f"Error: source file not found: {args.src}", file=sys.stderr)
            sys.exit(1)
        shutil.copyfile(args.src, TARGET_PATH)
        print(f"Copied to {TARGET_PATH}")
        return

    if os.path.isfile(TARGET_PATH):
        print(f"Looks like the dataset is already in place: {TARGET_PATH}")
        return

    print("Steps:")
    print(f"  1. Visit {DATASET_URL}")
    print("  2. Sign in to Kaggle (free account).")
    print("  3. Click the Download button. You'll get a ZIP file.")
    print("  4. Unzip it. The file inside is named 'finland_housing_api_data.csv'.")
    print(f"  5. Move that CSV to: {TARGET_PATH}")
    print()
    print("Or, if the CSV is already somewhere on your machine, re-run:")
    print(f"  python3 {os.path.basename(__file__)} --from /path/to/finland_housing_api_data.csv")


if __name__ == "__main__":
    main()

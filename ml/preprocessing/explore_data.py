from pathlib import Path
import pandas as pd

# Project Root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Your CSV is directly inside data/raw
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "formula_e_race_results.csv"

print(f"\nLoading: {DATA_PATH}\n")

df = pd.read_csv(DATA_PATH)

print("=" * 60)
print("Dataset Shape")
print(df.shape)

print("\nColumns")
print(df.columns.tolist())

print("\nData Types")
print(df.dtypes)

print("\nMissing Values")
print(df.isnull().sum())

print("\nFirst 5 Rows")
print(df.head())

print("\nStatistics")
print(df.describe(include="all"))
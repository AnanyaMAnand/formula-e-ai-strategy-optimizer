from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA = PROJECT_ROOT / "data" / "raw" / "formula_e_race_results.csv"

OUTPUT = PROJECT_ROOT / "data" / "processed"

OUTPUT.mkdir(exist_ok=True)

df = pd.read_csv(RAW_DATA)

print("Original Shape:", df.shape)

# Remove duplicates
df = df.drop_duplicates()

# Fill missing values
df["time_retired"] = df["time_retired"].fillna("Finished")

# Convert race_date
df["race_date"] = pd.to_datetime(df["race_date"])

# Convert rank_num
df["rank_num"] = pd.to_numeric(df["rank_num"])

# Binary target
df["top10"] = (df["rank_num"] <= 10).astype(int)

print("Cleaned Shape:", df.shape)

df.to_csv(
    OUTPUT / "cleaned_formula_e.csv",
    index=False
)

print("Saved!")
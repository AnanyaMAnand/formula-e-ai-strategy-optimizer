from pathlib import Path
import pandas as pd

# ----------------------------------------------------
# Paths
# ----------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT = PROJECT_ROOT / "data" / "processed" / "cleaned_formula_e.csv"

OUTPUT = PROJECT_ROOT / "data" / "processed" / "featured_formula_e.csv"

# ----------------------------------------------------
# Load
# ----------------------------------------------------

df = pd.read_csv(INPUT)

print("Loaded:", df.shape)

# ----------------------------------------------------
# Feature Engineering
# ----------------------------------------------------

# Driver experience
df["driver_experience"] = (
    df.groupby("driver").cumcount() + 1
)

# Career points before current race
df["career_points"] = (
    df.groupby("driver")["points"]
    .cumsum()
    - df["points"]
)

# Average finish before current race
df["avg_finish"] = (
    df.groupby("driver")["rank_num"]
    .expanding()
    .mean()
    .reset_index(level=0, drop=True)
)

# Average starting position
df["avg_grid"] = (
    pd.to_numeric(df["grid"], errors="coerce")
)

df["avg_grid"] = (
    df.groupby("driver")["avg_grid"]
    .transform("mean")
)

# Team strength
df["team_strength"] = (
    df.groupby("team")["points"]
    .transform("mean")
)

# Season progress
df["season_progress"] = (
    df["race_num"] / df["race_num"].max()
)

# ----------------------------------------------------
# Fill Missing Values
# ----------------------------------------------------

df = df.fillna(0)

print(df.head())

# ----------------------------------------------------
# Save
# ----------------------------------------------------

df.to_csv(OUTPUT, index=False)

print("\nSaved Feature Dataset")
print(OUTPUT)

print(df.shape)
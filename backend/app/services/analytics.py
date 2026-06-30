from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "featured_formula_e.csv"
)

df = pd.read_csv(DATA)

PROFILE_COLUMNS = [
    "driver_experience",
    "career_points",
    "avg_finish",
    "avg_grid",
    "team_strength",
    "season_progress",
]


def get_driver_history(driver: str):
    driver_df = (
        df[df["driver"] == driver]
        .sort_values(["season", "race_num"])
    )

    return [
        {
            "season": int(row["season"]),
            "race": int(row["race_num"]),
            "race_name": str(row["race_name"]),
            "finish": int(row["rank_num"]),
        }
        for _, row in driver_df.iterrows()
    ]


def get_team_points():
    team_df = (
        df.groupby("team", as_index=False)
        .agg(points=("points", "sum"))
        .sort_values("points", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )

    return [
        {
            "team": row["team"],
            "points": round(row["points"], 2),
        }
        for _, row in team_df.iterrows()
    ]


def get_overview():
    return {
        "drivers": int(df["driver"].nunique()),
        "teams": int(df["team"].nunique()),
        "races": int(df["race_name"].nunique()),
        "seasons": int(df["season"].nunique()),
        "records": int(len(df)),
        "latest_season": int(df["season"].max()),
    }


def get_prediction_options():
    latest_rows = (
        df.sort_values(["season", "race_num"])
        .groupby("driver", as_index=False)
        .tail(1)
        .sort_values("driver")
    )

    drivers = []
    for _, row in latest_rows.iterrows():
        profile = {
            column: round(float(row[column]), 3)
            for column in PROFILE_COLUMNS
        }
        drivers.append(
            {
                "driver": str(row["driver"]),
                "team": str(row["team"]),
                "profile": profile,
            }
        )

    return {
        "drivers": drivers,
        "teams": sorted(df["team"].dropna().astype(str).unique().tolist()),
        "seasons": sorted(df["season"].dropna().astype(int).unique().tolist()),
    }

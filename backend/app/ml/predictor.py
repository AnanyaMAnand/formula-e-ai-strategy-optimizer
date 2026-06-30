import pandas as pd

from app.ml.registry import registry

FEATURES = [
    "season",
    "race_num",
    "driver",
    "team",
    "driver_experience",
    "career_points",
    "avg_finish",
    "avg_grid",
    "team_strength",
    "season_progress",
]


def predict_finish(data: dict):
    model = registry.get("finish")

    df = pd.DataFrame([data], columns=FEATURES)

    prediction = model.predict(df)[0]

    probability = model.predict_proba(df)[0][1]

    return {
        "prediction": bool(prediction),
        "probability": round(float(probability), 4),
    }

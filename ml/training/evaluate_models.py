from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL = PROJECT_ROOT / "ml" / "saved_models" / "finish_probability_model.joblib"

DATA = PROJECT_ROOT / "data" / "processed" / "featured_formula_e.csv"

REPORT = PROJECT_ROOT / "ml" / "reports"

REPORT.mkdir(exist_ok=True)

model = joblib.load(MODEL)

df = pd.read_csv(DATA)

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

X = df[FEATURES]

y = df["top10"]

pred = model.predict(X)

metrics = {
    "accuracy": accuracy_score(y, pred),
    "precision": precision_score(y, pred),
    "recall": recall_score(y, pred),
    "f1": f1_score(y, pred),
    "confusion_matrix": confusion_matrix(y, pred).tolist(),
}

with open(REPORT / "finish_model_metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

print(metrics)
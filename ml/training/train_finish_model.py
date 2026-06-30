from pathlib import Path
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    accuracy_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "featured_formula_e.csv"

MODEL_PATH = PROJECT_ROOT / "ml" / "saved_models"
MODEL_PATH.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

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

TARGET = "top10"

X = df[FEATURES]
y = df[TARGET]

categorical = ["driver", "team"]
numeric = [c for c in FEATURES if c not in categorical]

preprocessor = ColumnTransformer(
    [
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("num", "passthrough", numeric),
    ]
)

pipeline = Pipeline(
    [
        ("preprocessor", preprocessor),
        (
            "model",
            RandomForestClassifier(
                n_estimators=300,
                random_state=42,
                n_jobs=-1,
            ),
        ),
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

pipeline.fit(X_train, y_train)

pred = pipeline.predict(X_test)

print("=" * 60)
print("Accuracy:", round(accuracy_score(y_test, pred), 4))
print("=" * 60)
print(classification_report(y_test, pred))

joblib.dump(
    pipeline,
    MODEL_PATH / "finish_probability_model.joblib",
)

print("\nModel saved successfully!")
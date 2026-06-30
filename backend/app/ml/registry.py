import joblib

from app.core.config import MODEL_DIR


class ModelRegistry:

    def __init__(self):
        self.models = {}

    def load(self):
        if "finish" not in self.models:
            self.models["finish"] = joblib.load(
                MODEL_DIR / "finish_probability_model.joblib"
            )

    def get(self, name):
        if name not in self.models:
            self.load()
        return self.models[name]

    @property
    def is_loaded(self):
        return "finish" in self.models


registry = ModelRegistry()

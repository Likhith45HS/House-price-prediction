"""Simple model loader: loads the trained sklearn pipeline once at startup.
"""
from pathlib import Path
from typing import Optional
import joblib

MODEL_PATH = Path(__file__).parent / "models" / "house_price_model.pkl"

model = None  # type: Optional[object]
model_name = "Ridge Regression"


def load_model() -> None:
    """Load the model from disk into the module-level `model` variable.

    Raises FileNotFoundError if the model file is not present.
    """
    global model
    if model is not None:
        return
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Run train_model.py first.")
    model = joblib.load(MODEL_PATH)


def get_model():
    if model is None:
        load_model()
    return model

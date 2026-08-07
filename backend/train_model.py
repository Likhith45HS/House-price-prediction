"""Train a simple Ridge Regression model on synthetic Ames-like data and save it.

This script generates a synthetic dataset with features that match the API
input schema, trains a `StandardScaler` + `Ridge` pipeline, and writes the
model to `backend/models/house_price_model.pkl`.

Run::

    python train_model.py

"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
import joblib


OUT_DIR = Path(__file__).parent / "models"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = OUT_DIR / "house_price_model.pkl"


def generate_synthetic_data(n_samples: int = 5000, random_state: int = 42):
    rng = np.random.RandomState(random_state)
    overall_qual = rng.randint(1, 11, size=n_samples)
    gr_liv_area = rng.randint(300, 4000, size=n_samples)
    total_bsmt_sf = rng.randint(0, 3000, size=n_samples)
    garage_cars = rng.randint(0, 4, size=n_samples)
    full_bath = rng.randint(0, 4, size=n_samples)
    half_bath = rng.randint(0, 2, size=n_samples)
    fireplaces = rng.randint(0, 3, size=n_samples)
    pool_area = rng.choice([0, 300, 500, 800], size=n_samples, p=[0.9, 0.05, 0.03, 0.02])
    year_built = rng.randint(1870, 2020, size=n_samples)
    # remodel year is between built and 2021
    year_remod_add = [rng.randint(b, 2021) for b in year_built]

    df = pd.DataFrame(
        {
            "overall_qual": overall_qual,
            "gr_liv_area": gr_liv_area,
            "total_bsmt_sf": total_bsmt_sf,
            "garage_cars": garage_cars,
            "full_bath": full_bath,
            "half_bath": half_bath,
            "fireplaces": fireplaces,
            "pool_area": pool_area,
            "year_remod_add": year_remod_add,
            "year_built": year_built,
        }
    )

    # Create a realistic-ish sale price as a linear function + noise
    price = (
        15000 * df["overall_qual"]
        + 75 * df["gr_liv_area"]
        + 30 * df["total_bsmt_sf"]
        + 8000 * df["garage_cars"]
        + 6000 * df["full_bath"]
        + 3000 * df["half_bath"]
        + 5000 * df["fireplaces"]
        + 12000 * (df["pool_area"] > 0).astype(int)
        - 200 * (df["year_remod_add"] - df["year_built"])  # small penalty for age since remodel
    )
    noise = rng.normal(0, 40000, size=n_samples)
    df["sale_price"] = np.maximum(20000, price + noise)
    return df


def train_and_save(n_samples: int = 5000):
    print("Generating synthetic data...")
    df = generate_synthetic_data(n_samples=n_samples)

    X = df.drop(columns=["sale_price"])
    y = df["sale_price"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("ridge", Ridge(alpha=1.0, random_state=42)),
        ]
    )

    print("Training Ridge Regression model...")
    pipeline.fit(X_train, y_train)

    score = pipeline.score(X_test, y_test)
    print(f"Model R^2 on synthetic test set: {score:.4f}")

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved trained model to {MODEL_PATH.resolve()}")


if __name__ == "__main__":
    train_and_save()

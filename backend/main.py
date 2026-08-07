"""FastAPI app exposing a POST /predict endpoint for house prices.

Loads the model once at startup via `model_loader.load_model()` and validates
incoming requests with Pydantic models defined in `schemas.py`.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import status
import numpy as np

from . import model_loader
from .schemas import PredictionRequest, PredictionResponse

app = FastAPI(title="House Price Prediction API")

# Allow CORS so the Vercel frontend can call this API. For security, you can
# restrict `allow_origins` to your frontend domain. Currently permissive.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    """Load the ML model once when the application starts."""
    try:
        model_loader.load_model()
    except FileNotFoundError as exc:
        # Keep server up but fail predict requests with a clear message.
        app.state.model_error = str(exc)
    else:
        app.state.model_error = None


@app.get("/", status_code=status.HTTP_200_OK)
def health_check():
    """Health check endpoint.

    Returns a simple JSON indicating the API is reachable and which model
    is configured (if available).
    """
    return {
        "status": "ok",
        "model": model_loader.model_name,
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(req: PredictionRequest):
    """Return a predicted sale price for the provided house features.

    The model expects features in the same order used by `train_model.py`.
    """
    if getattr(app.state, "model_error", None):
        raise HTTPException(status_code=500, detail=app.state.model_error)

    model = model_loader.get_model()

    # Build a feature vector in the same order used during training
    features = np.array([
        req.overall_qual,
        req.gr_liv_area,
        req.total_bsmt_sf,
        req.garage_cars,
        req.full_bath,
        req.half_bath,
        req.fireplaces,
        req.pool_area,
        req.year_remod_add,
        req.year_built,
    ], dtype=float).reshape(1, -1)

    try:
        pred = model.predict(features)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Model prediction error: {exc}")

    price = float(np.squeeze(pred))

    return PredictionResponse(predicted_price=round(price, 2), currency="USD", model=model_loader.model_name)

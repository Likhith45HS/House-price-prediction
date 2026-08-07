# House Price Prediction Backend

This FastAPI backend provides a single POST `/predict` endpoint that returns
predicted house sale prices using a Ridge Regression model trained on
synthetic Ames-style data.

Structure

backend/
├── main.py
├── schemas.py
├── model_loader.py
├── train_model.py
├── models/
│   └── house_price_model.pkl  (created by running `train_model.py`)
├── requirements.txt
└── README.md

Quickstart

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
```

2. Train the model (this creates `backend/models/house_price_model.pkl`):

```bash
python backend/train_model.py
```

3. Run the FastAPI server with uvicorn:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

4. Health check:

Open `http://localhost:8000/` to verify the server is running.

5. Predict:

POST JSON to `http://localhost:8000/predict` with the schema defined in
`backend/schemas.py`. Example request body:

```json
{
  "overall_qual": 7,
  "gr_liv_area": 1500,
  "total_bsmt_sf": 850,
  "garage_cars": 2,
  "full_bath": 2,
  "half_bath": 1,
  "fireplaces": 1,
  "pool_area": 0,
  "year_remod_add": 2008,
  "year_built": 1995
}
```

Response example:

```json
{
  "predicted_price": 248500.0,
  "currency": "USD",
  "model": "Ridge Regression"
}
```

Notes

- The API enables CORS for all origins by default. For production, restrict
  `allow_origins` in `backend/main.py` to your frontend domain.
- The model is a simple Ridge regression trained on synthetic data. Replace
  it with a real trained model for production-quality predictions.

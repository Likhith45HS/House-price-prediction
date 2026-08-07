from pydantic import BaseModel, Field, validator


class PredictionRequest(BaseModel):
    overall_qual: int = Field(..., ge=1, le=10, description="Overall material and finish quality (1-10)")
    gr_liv_area: int = Field(..., ge=0, description="Above ground living area (sqft)")
    total_bsmt_sf: int = Field(..., ge=0, description="Basement square feet")
    garage_cars: int = Field(..., ge=0, description="Number of garage car spaces")
    full_bath: int = Field(..., ge=0, description="Number of full bathrooms")
    half_bath: int = Field(..., ge=0, description="Number of half bathrooms")
    fireplaces: int = Field(..., ge=0, description="Number of fireplaces")
    pool_area: int = Field(..., ge=0, description="Pool area (0 if none)")
    year_remod_add: int = Field(..., ge=1800, le=2100, description="Year remodel/addition completed")
    year_built: int = Field(..., ge=1800, le=2100, description="Year built")

    @validator("year_remod_add")
    def check_remod_year(cls, v, values):
        built = values.get("year_built")
        if built is not None and v < built:
            raise ValueError("`year_remod_add` must be the same year or after `year_built`")
        return v


class PredictionResponse(BaseModel):
    predicted_price: float
    currency: str = "USD"
    model: str = "Ridge Regression"

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class PredictRequest(BaseModel):
    complaint_text: str


class PredictResponse(BaseModel):
    category: str
    confidence: float
    sentiment: str


class AlertOut(BaseModel):
    category: str
    current_week_count: int
    previous_week_count: int
    growth_percentage: float
    risk_level: str

    class Config:
        from_attributes = True


class ForecastOut(BaseModel):
    category: str
    forecast_date: date
    predicted_count: float
    horizon_days: int

    class Config:
        from_attributes = True


class RecommendationOut(BaseModel):
    category: str
    risk_level: str
    recommendation: str

    class Config:
        from_attributes = True

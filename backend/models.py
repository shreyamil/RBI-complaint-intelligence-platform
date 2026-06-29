from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Text
from database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(String, unique=True, index=True)
    complaint_date = Column(Date, index=True)
    complaint_text = Column(Text)
    product = Column(String)
    region = Column(String)
    resolution_status = Column(String)
    predicted_category = Column(String, index=True)
    confidence = Column(Float)
    sentiment = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    current_week_count = Column(Integer)
    previous_week_count = Column(Integer)
    growth_percentage = Column(Float)
    risk_level = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    forecast_date = Column(Date)
    predicted_count = Column(Float)
    horizon_days = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class PolicyRecommendation(Base):
    __tablename__ = "policy_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    risk_level = Column(String)
    recommendation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

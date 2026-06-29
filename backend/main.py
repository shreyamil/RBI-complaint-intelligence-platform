"""
RBI Complaint Intelligence Platform (Mini Version) - FastAPI backend.

Endpoints:
  POST /upload              upload a CSV of complaints (classified + scored on ingest)
  POST /predict-category     classify a single complaint text on demand
  GET  /analytics            totals, top category, sentiment split, daily/weekly/monthly trends
  GET  /alerts                emerging-issue alerts (weekly growth > 30%)
  GET  /forecast              7-day and 30-day ARIMA forecasts per category
  GET  /recommendations       rules-based policy recommendations tied to active alerts
"""
import io
import os
import uuid
from datetime import datetime

import pandas as pd
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import Base, engine, get_db
from models import Complaint, Alert, Forecast, PolicyRecommendation
from schemas import PredictRequest, PredictResponse, AlertOut, ForecastOut, RecommendationOut
from ml.classifier import predict_category
from ml.sentiment import analyze_sentiment
from ml.issue_detection import compute_alerts, CATEGORIES
from ml.forecast import generate_forecasts
from ml.recommendations import generate_recommendations

Base.metadata.create_all(bind=engine)

app = FastAPI(title="RBI Complaint Intelligence Platform (Mini)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception):
    """
    Without this, an unhandled crash can surface in the browser as a
    misleading 'CORS policy' error. This guarantees a clean JSON error
    instead, with CORS headers still applied.
    """
    return JSONResponse(status_code=500, content={"detail": f"Server error: {exc}"})


# Only complaint_text is truly required to run the ML pipeline. Everything
# else has a sensible fallback so real-world, slightly-messy CSVs still work.
REQUIRED_COLUMNS = {"complaint_text"}
OPTIONAL_COLUMNS = {"complaint_id", "complaint_date", "product", "region", "resolution_status"}


@app.post("/load-sample")
def load_sample_data(db: Session = Depends(get_db)):
    """Loads the bundled demo dataset on request (not automatically on startup)."""
    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_complaints.csv")
    if not os.path.exists(sample_path):
        raise HTTPException(status_code=404, detail="Bundled sample dataset not found.")
    with open(sample_path, "rb") as f:
        inserted, skipped = _ingest_csv(f.read(), db)
    return {"message": "Sample dataset loaded", "rows_ingested": inserted, "rows_skipped": skipped}


@app.post("/reset")
def reset_data(db: Session = Depends(get_db)):
    """Clears all complaints, alerts, forecasts, and recommendations."""
    db.query(Complaint).delete()
    db.query(Alert).delete()
    db.query(Forecast).delete()
    db.query(PolicyRecommendation).delete()
    db.commit()
    return {"message": "All data cleared."}


def _read_csv_flexibly(file_bytes: bytes) -> pd.DataFrame:
    """Tries common encodings so files saved from Excel/Notepad on Windows still load."""
    last_error = None
    for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            return pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
        except (UnicodeDecodeError, pd.errors.ParserError) as e:
            last_error = e
            continue
    raise HTTPException(status_code=400, detail=f"Could not parse CSV file: {last_error}")


def _ingest_csv(file_bytes: bytes, db: Session):
    if not file_bytes or not file_bytes.strip():
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    df = _read_csv_flexibly(file_bytes)
    df.columns = [str(c).strip().lower() for c in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required column(s): {sorted(missing)}. "
                   f"At minimum a 'complaint_text' column is required.",
        )

    inserted, skipped, seen_ids = 0, 0, set()
    today = datetime.utcnow().date()

    for _, row in df.iterrows():
        # complaint_text is the only hard requirement -- skip truly empty rows.
        raw_text = row.get("complaint_text")
        if pd.isna(raw_text) or not str(raw_text).strip():
            skipped += 1
            continue
        text = str(raw_text).strip()

        # complaint_date: parse flexibly, default to today if missing/unparseable.
        raw_date = row.get("complaint_date")
        try:
            complaint_date = pd.to_datetime(raw_date).date() if pd.notna(raw_date) else today
        except Exception:
            complaint_date = today

        # complaint_id: generate one if missing/blank so the row isn't lost.
        raw_id = row.get("complaint_id")
        complaint_id = str(raw_id).strip() if pd.notna(raw_id) and str(raw_id).strip() else f"AUTO-{uuid.uuid4().hex[:10]}"

        # Guard against duplicate IDs *within the same file* too (not just across uploads).
        if complaint_id in seen_ids:
            complaint_id = f"{complaint_id}-{uuid.uuid4().hex[:6]}"
        seen_ids.add(complaint_id)

        product = str(row.get("product")).strip() if pd.notna(row.get("product")) else "Unspecified"
        region = str(row.get("region")).strip() if pd.notna(row.get("region")) else "Unspecified"
        resolution_status = str(row.get("resolution_status")).strip() if pd.notna(row.get("resolution_status")) else "Unknown"

        try:
            category, confidence = predict_category(text)
            sentiment = analyze_sentiment(text)
        except Exception:
            # Never let one bad row's ML step take down the whole batch.
            skipped += 1
            continue

        existing = db.query(Complaint).filter_by(complaint_id=complaint_id).first()
        if existing:
            existing.complaint_date = complaint_date
            existing.complaint_text = text
            existing.product = product
            existing.region = region
            existing.resolution_status = resolution_status
            existing.predicted_category = category
            existing.confidence = confidence
            existing.sentiment = sentiment
        else:
            db.add(Complaint(
                complaint_id=complaint_id,
                complaint_date=complaint_date,
                complaint_text=text,
                product=product,
                region=region,
                resolution_status=resolution_status,
                predicted_category=category,
                confidence=confidence,
                sentiment=sentiment,
            ))
        inserted += 1

    db.commit()
    return inserted, skipped


@app.post("/upload")
def upload_complaints(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a file with a .csv extension")

    content = file.file.read()
    inserted, skipped = _ingest_csv(content, db)

    message = "Upload processed"
    if skipped:
        message += f" ({skipped} row(s) skipped due to missing/invalid complaint text)"

    return {"message": message, "rows_ingested": inserted, "rows_skipped": skipped}


@app.post("/predict-category", response_model=PredictResponse)
def predict_single(payload: PredictRequest):
    category, confidence = predict_category(payload.complaint_text)
    sentiment = analyze_sentiment(payload.complaint_text)
    return PredictResponse(category=category, confidence=confidence, sentiment=sentiment)


@app.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):
    total = db.query(func.count(Complaint.id)).scalar() or 0

    top_category_row = (
        db.query(Complaint.predicted_category, func.count(Complaint.id).label("n"))
        .group_by(Complaint.predicted_category)
        .order_by(func.count(Complaint.id).desc())
        .first()
    )
    top_category = top_category_row[0] if top_category_row else None

    sentiment_rows = (
        db.query(Complaint.sentiment, func.count(Complaint.id))
        .group_by(Complaint.sentiment)
        .all()
    )
    sentiment_distribution = {s: c for s, c in sentiment_rows}

    daily_rows = (
        db.query(Complaint.complaint_date, func.count(Complaint.id))
        .group_by(Complaint.complaint_date)
        .order_by(Complaint.complaint_date)
        .all()
    )
    daily = [{"date": str(d), "count": c} for d, c in daily_rows]

    df = pd.DataFrame(daily_rows, columns=["date", "count"]) if daily_rows else pd.DataFrame(columns=["date", "count"])
    weekly, monthly = [], []
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        weekly_series = df.set_index("date")["count"].resample("W-MON").sum()
        monthly_series = df.set_index("date")["count"].resample("MS").sum()
        weekly = [{"week": str(idx.date()), "count": int(v)} for idx, v in weekly_series.items()]
        monthly = [{"month": idx.strftime("%Y-%m"), "count": int(v)} for idx, v in monthly_series.items()]

    category_counts = (
        db.query(Complaint.predicted_category, func.count(Complaint.id))
        .group_by(Complaint.predicted_category)
        .all()
    )

    return {
        "total_complaints": total,
        "top_category": top_category,
        "sentiment_distribution": sentiment_distribution,
        "category_distribution": {c: n for c, n in category_counts},
        "daily_trend": daily,
        "weekly_trend": weekly,
        "monthly_trend": monthly,
    }


@app.get("/alerts", response_model=list[AlertOut])
def get_alerts(db: Session = Depends(get_db)):
    alerts = compute_alerts(db)
    return alerts


@app.get("/forecast", response_model=list[ForecastOut])
def get_forecast(db: Session = Depends(get_db)):
    forecasts = generate_forecasts(db)
    return forecasts


@app.get("/recommendations", response_model=list[RecommendationOut])
def get_recommendations(db: Session = Depends(get_db)):
    # Recommendations are generated from whatever alerts are currently active.
    compute_alerts(db)
    recs = generate_recommendations(db)
    return recs


@app.get("/")
def root():
    return {"status": "ok", "service": "RBI Complaint Intelligence Platform (Mini)"}

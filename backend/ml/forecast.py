"""
ARIMA-based forecasting of daily complaint counts per category.
"""
import warnings
from datetime import timedelta
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func
from statsmodels.tsa.arima.model import ARIMA
from models import Complaint, Forecast
from ml.issue_detection import CATEGORIES

warnings.filterwarnings("ignore")


def _daily_series(db: Session, category: str) -> pd.Series:
    rows = db.query(Complaint.complaint_date, func.count(Complaint.id)).filter(
        Complaint.predicted_category == category
    ).group_by(Complaint.complaint_date).order_by(Complaint.complaint_date).all()

    if not rows:
        return pd.Series(dtype=float)

    df = pd.DataFrame(rows, columns=["date", "count"]).set_index("date")
    full_range = pd.date_range(df.index.min(), df.index.max(), freq="D")
    series = df["count"].reindex(full_range, fill_value=0).astype(float)
    return series


def _forecast_series(series: pd.Series, horizon: int):
    if len(series) < 10 or series.sum() == 0:
        # Not enough signal: flat forecast using the recent mean
        avg = float(series.tail(7).mean()) if len(series) else 0.0
        return [max(avg, 0.0)] * horizon
    try:
        model = ARIMA(series.values, order=(2, 1, 2))
        fit = model.fit()
        preds = fit.forecast(steps=horizon)
        return [max(float(p), 0.0) for p in preds]
    except Exception:
        avg = float(series.tail(7).mean())
        return [max(avg, 0.0)] * horizon


def generate_forecasts(db: Session, horizons=(7, 30)):
    db.query(Forecast).delete()
    results = []

    for category in CATEGORIES:
        series = _daily_series(db, category)
        if series.empty:
            continue
        last_date = series.index.max()

        for horizon in horizons:
            preds = _forecast_series(series, horizon)
            for i, value in enumerate(preds, start=1):
                f_date = (last_date + timedelta(days=i)).date()
                row = Forecast(
                    category=category,
                    forecast_date=f_date,
                    predicted_count=round(value, 2),
                    horizon_days=horizon,
                )
                db.add(row)
                results.append(row)

    db.commit()
    return results

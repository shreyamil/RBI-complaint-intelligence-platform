"""
Emerging issue detection.
For each complaint category, compares the current 7-day complaint count
against the previous 7-day count and flags an alert if growth > 30%.
"""
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Complaint, Alert

CATEGORIES = [
    "UPI Issues", "Failed Transactions", "Card Problems", "Fraud Complaints",
    "KYC Issues", "Loan Complaints", "Internet Banking Issues",
    "Customer Service Issues",
]


def _risk_level(growth: float):
    if growth > 80:
        return "Critical"
    if growth > 50:
        return "High"
    if growth > 30:
        return "Medium"
    return None


def compute_alerts(db: Session):
    """Recomputes alerts for all categories and persists active ones."""
    latest_date = db.query(func.max(Complaint.complaint_date)).scalar()
    if latest_date is None:
        return []

    current_start = latest_date - timedelta(days=6)
    previous_start = current_start - timedelta(days=7)
    previous_end = current_start - timedelta(days=1)

    db.query(Alert).delete()
    alerts = []

    for category in CATEGORIES:
        current_count = db.query(func.count(Complaint.id)).filter(
            Complaint.predicted_category == category,
            Complaint.complaint_date >= current_start,
            Complaint.complaint_date <= latest_date,
        ).scalar() or 0

        previous_count = db.query(func.count(Complaint.id)).filter(
            Complaint.predicted_category == category,
            Complaint.complaint_date >= previous_start,
            Complaint.complaint_date <= previous_end,
        ).scalar() or 0

        if previous_count == 0:
            growth = 100.0 if current_count > 0 else 0.0
        else:
            growth = ((current_count - previous_count) / previous_count) * 100

        risk = _risk_level(growth)
        if risk:
            alert = Alert(
                category=category,
                current_week_count=current_count,
                previous_week_count=previous_count,
                growth_percentage=round(growth, 2),
                risk_level=risk,
            )
            db.add(alert)
            alerts.append(alert)

    db.commit()
    return alerts

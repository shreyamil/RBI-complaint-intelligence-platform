"""
Rules-based policy recommendation engine.
Maps each complaint category to a recommended policy action whenever it
shows an active growth alert.
"""
from sqlalchemy.orm import Session
from models import Alert, PolicyRecommendation

RULES = {
    "UPI Issues": "Investigate payment infrastructure bottlenecks and engage UPI switch/NPCI on reliability.",
    "Failed Transactions": "Mandate auto-reversal SLAs for failed transactions and audit payment gateway uptime.",
    "Card Problems": "Review card issuance and POS/ATM uptime processes; tighten card-service SLAs.",
    "Fraud Complaints": "Strengthen customer fraud awareness campaigns and improve real-time fraud monitoring.",
    "KYC Issues": "Simplify onboarding and KYC verification process; expand video-KYC capacity.",
    "Loan Complaints": "Review loan approval transparency and EMI/interest disclosure practices.",
    "Internet Banking Issues": "Audit net-banking platform stability and strengthen IT infrastructure capacity.",
    "Customer Service Issues": "Improve grievance redressal turnaround time and strengthen call-centre staffing.",
}


def generate_recommendations(db: Session):
    """Generates and persists a recommendation for every currently active alert."""
    db.query(PolicyRecommendation).delete()
    alerts = db.query(Alert).all()
    results = []

    for alert in alerts:
        text = RULES.get(alert.category, "Monitor category closely and review root causes.")
        rec = PolicyRecommendation(
            category=alert.category,
            risk_level=alert.risk_level,
            recommendation=text,
        )
        db.add(rec)
        results.append(rec)

    db.commit()
    return results

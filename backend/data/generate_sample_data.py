"""
Generates a synthetic but realistic banking-complaints dataset
(data/sample_complaints.csv) spanning ~70 days, across 8 categories and
6 regions, with a deliberate upward spike in 'Fraud Complaints' and
'UPI Issues' in the most recent week so the alert/forecast/recommendation
features have something meaningful to detect.

Run: python data/generate_sample_data.py
"""
import random
import csv
from datetime import date, timedelta

random.seed(42)

CATEGORY_TEMPLATES = {
    "UPI Issues": [
        "UPI transaction failed but amount was debited from my account",
        "Unable to complete UPI payment, app keeps showing pending",
        "Money deducted but UPI transfer never reached the receiver",
        "UPI PIN authentication keeps failing during payment",
    ],
    "Failed Transactions": [
        "NEFT transfer failed and the amount was not refunded",
        "Online payment failed during checkout but money was deducted",
        "ATM transaction failed and cash was not dispensed",
        "Fund transfer has been stuck in processing for two days",
    ],
    "Card Problems": [
        "My debit card was blocked without any reason given",
        "Credit card is not working at the POS terminal",
        "Card transaction got declined despite sufficient balance",
        "ATM machine swallowed my card during withdrawal",
    ],
    "Fraud Complaints": [
        "An unauthorized transaction was made on my account",
        "I received a phishing call asking for OTP and lost money",
        "Fraudulent withdrawal happened from my savings account",
        "My card details were used without my permission",
    ],
    "KYC Issues": [
        "My KYC verification was rejected without explanation",
        "Unable to update KYC documents through the online portal",
        "Account got frozen due to pending KYC re-verification",
        "Video KYC call kept failing during verification",
    ],
    "Loan Complaints": [
        "Loan application was rejected without a valid reason",
        "Bank is charging a very high interest rate on my loan",
        "Loan EMI was deducted twice in the same month",
        "There has been a long delay in loan disbursement",
    ],
    "Internet Banking Issues": [
        "Unable to login to net banking since yesterday",
        "Internet banking portal is not loading on any browser",
        "Net banking session keeps timing out during transfer",
        "Online banking dashboard shows an incorrect balance",
    ],
    "Customer Service Issues": [
        "Customer care executive is not responding to my complaint",
        "Branch staff was rude and unhelpful during my visit",
        "No response from the bank after multiple follow ups",
        "Complaint has not been resolved even after weeks",
    ],
}

REGIONS = ["North", "South", "East", "West", "Central", "North-East"]
STATUSES = ["Resolved", "Pending", "Escalated", "Closed"]

CATEGORIES = list(CATEGORY_TEMPLATES.keys())
START_DATE = date.today() - timedelta(days=69)
TOTAL_DAYS = 70

# Baseline daily volume per category (complaints/day on an average day)
BASELINE = {
    "UPI Issues": 3,
    "Failed Transactions": 2,
    "Card Problems": 2,
    "Fraud Complaints": 1,
    "KYC Issues": 2,
    "Loan Complaints": 1,
    "Internet Banking Issues": 2,
    "Customer Service Issues": 2,
}

# Categories that spike sharply in the final 7 days (to trigger alerts)
SPIKE_CATEGORIES = {"Fraud Complaints": 3.2, "UPI Issues": 1.8, "KYC Issues": 1.6}


def daily_count(category, day_index):
    base = BASELINE[category]
    # mild week-to-week random noise
    noise = random.randint(-1, 1)
    if day_index >= TOTAL_DAYS - 7 and category in SPIKE_CATEGORIES:
        base = round(base * SPIKE_CATEGORIES[category])
    return max(base + noise, 0)


def main():
    rows = []
    complaint_id = 1
    for day_index in range(TOTAL_DAYS):
        current_date = START_DATE + timedelta(days=day_index)
        for category in CATEGORIES:
            n = daily_count(category, day_index)
            for _ in range(n):
                text = random.choice(CATEGORY_TEMPLATES[category])
                rows.append({
                    "complaint_id": f"C{complaint_id:05d}",
                    "complaint_date": current_date.isoformat(),
                    "complaint_text": text,
                    "product": category.split(" ")[0],
                    "region": random.choice(REGIONS),
                    "resolution_status": random.choice(STATUSES),
                })
                complaint_id += 1

    out_path = "sample_complaints.csv" if __name__ != "__main__" else \
        __file__.replace("generate_sample_data.py", "sample_complaints.csv")
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} rows -> {out_path}")


if __name__ == "__main__":
    main()

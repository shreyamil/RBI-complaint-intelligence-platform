# RBI Complaint Intelligence Platform (Mini Version)

A lightweight banking-complaint analytics & ML platform built for the RBI
Young Professional (Data Analytics & Policy Research) portfolio.

It ingests banking complaints, auto-classifies them into 8 categories
(TF-IDF + Logistic Regression), runs sentiment analysis (NLTK VADER),
detects emerging issues via week-over-week growth, forecasts volumes with
ARIMA, and generates rules-based policy recommendations — all surfaced on
a React + Recharts executive dashboard.

## Folder structure
```
backend/        FastAPI app, SQLAlchemy models, ML modules
  ml/            classifier.py, sentiment.py, forecast.py, issue_detection.py, recommendations.py, train_model.py
  data/          sample_complaints.csv (synthetic demo dataset) + generator script
frontend/       React + TypeScript dashboard (Recharts)
```

## 1. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Database:** Create a local PostgreSQL database, then set `DATABASE_URL`
(or edit the default in `database.py`):

```bash
createdb rbi_complaints
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/rbi_complaints"
```

> Quick local testing without installing Postgres? `export DATABASE_URL="sqlite:///./rbi.db"`
> works with the exact same code.

**Run the API:**
```bash
uvicorn main:app --reload --port 8000
```

On first run, the app automatically:
- trains and saves the TF-IDF + Logistic Regression classifier (`ml/model.joblib`)
- loads `data/sample_complaints.csv` into the database if it's empty

API docs available at `http://localhost:8000/docs`.

## 2. Frontend setup

```bash
cd frontend
npm install
npm start
```
Opens at `http://localhost:3000` and talks to the backend at `http://localhost:8000`.

## API Endpoints
| Method | Path                | Description |
|--------|----------------------|--------------|
| POST   | `/upload`            | Upload a CSV of complaints (auto-classified + sentiment-scored on ingest) |
| POST   | `/predict-category`  | Classify a single complaint text on demand |
| GET    | `/analytics`         | Totals, top category, sentiment split, daily/weekly/monthly trends |
| GET    | `/alerts`            | Emerging-issue alerts (weekly growth > 30%) |
| GET    | `/forecast`          | 7-day and 30-day ARIMA forecasts per category |
| GET    | `/recommendations`   | Rules-based policy recommendations tied to active alerts |

## CSV format for `/upload`
Columns required: `complaint_id, complaint_date, complaint_text, product, region, resolution_status`

## Notes
- Categories: UPI Issues, Failed Transactions, Card Problems, Fraud Complaints,
  KYC Issues, Loan Complaints, Internet Banking Issues, Customer Service Issues.
- Risk levels: Medium (30–50% growth), High (50–80%), Critical (>80%).
- The bundled `sample_complaints.csv` is a synthetic dataset (~1,080 rows,
  70 days) with a deliberate spike in Fraud/UPI/KYC complaints in the final
  week, so the alert, forecast, and recommendation features have realistic
  signal to demonstrate out of the box.

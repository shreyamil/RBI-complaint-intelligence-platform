"""
Trains a TF-IDF + Logistic Regression complaint classifier on a small
hand-labelled seed dataset (8 categories) and saves it to model.joblib.

Run once: python ml/train_model.py
"""
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

SEED_DATA = {
    "UPI Issues": [
        "UPI transaction failed but amount got debited from my account",
        "Unable to complete UPI payment using the mobile app",
        "UPI app shows pending status for hours with no update",
        "Money deducted but UPI transfer never reached the beneficiary",
        "UPI PIN keeps failing during payment confirmation",
        "Scan and pay through UPI is not working at merchant store",
        "UPI auto debit happened without my authorization",
        "Unable to link my bank account to UPI application",
        "UPI refund for failed transaction not credited back",
        "Payment via UPI shows success on app but merchant did not receive it",
    ],
    "Failed Transactions": [
        "NEFT transfer failed and amount was not refunded",
        "Online payment failed multiple times during checkout",
        "Fund transfer is stuck in processing for two days",
        "ATM transaction failed but cash was not dispensed",
        "RTGS transaction declined without any reason given",
        "IMPS transfer failed but money was debited from account",
        "Bill payment transaction failed after debiting my account",
        "Transaction shows failed status but balance was deducted",
        "Mobile recharge payment failed but amount was charged",
        "Wallet top up transaction did not go through successfully",
    ],
    "Card Problems": [
        "Debit card got blocked without any reason or notice",
        "Credit card is not working at the POS terminal",
        "Card transaction declined despite having sufficient balance",
        "Unable to activate my newly issued debit card",
        "ATM machine swallowed my card during withdrawal",
        "Credit card statement shows wrong billing amount",
        "Debit card PIN generation is not working on the app",
        "International usage on my card is not getting enabled",
        "Card renewal request has been pending for a long time",
        "Duplicate card charges appeared on my credit card bill",
    ],
    "Fraud Complaints": [
        "Unauthorized transaction was made on my account without consent",
        "Someone used my card details without my permission",
        "Phishing call asked for OTP and money was stolen from my account",
        "Fraudulent withdrawal happened from my savings account",
        "A scam message led to an unauthorized debit from my account",
        "My account was hacked and funds were transferred illegally",
        "Received fake bank call and lost money to fraudsters",
        "Identity theft was used to open a loan in my name",
        "Cloned card was used to withdraw cash from ATM",
        "Online shopping fraud resulted in unauthorized card charges",
    ],
    "KYC Issues": [
        "My KYC verification was rejected without any explanation",
        "Unable to update KYC documents through the online portal",
        "Account got frozen due to pending KYC update",
        "KYC process at the branch is taking too long to complete",
        "Branch staff refused to accept my KYC documents",
        "Re-KYC request is not being processed by the bank",
        "Address proof submitted for KYC was not accepted",
        "Video KYC failed repeatedly during the verification call",
        "Account access blocked until KYC re-verification is completed",
        "PAN and Aadhaar linking for KYC keeps showing an error",
    ],
    "Loan Complaints": [
        "Loan application was rejected without giving any valid reason",
        "Bank is charging a very high interest rate on my personal loan",
        "Loan EMI was deducted twice from my account in the same month",
        "There has been a long delay in loan disbursement after approval",
        "Loan closure certificate has still not been issued to me",
        "Hidden processing charges were added to my loan amount",
        "Prepayment of my loan is not being allowed by the bank",
        "Loan account is showing incorrect outstanding balance",
        "Foreclosure request for my loan is being repeatedly delayed",
        "Interest rate on my home loan was changed without notice",
    ],
    "Internet Banking Issues": [
        "Unable to login to net banking portal since yesterday",
        "Internet banking website is not loading on any browser",
        "Net banking session keeps timing out during fund transfer",
        "Unable to reset my internet banking password online",
        "Online banking dashboard is showing an incorrect account balance",
        "Net banking OTP is not being received on my registered mobile",
        "Internet banking portal crashes while generating statement",
        "Unable to add a new beneficiary in net banking",
        "Net banking login is locked after one failed attempt",
        "Statement download from internet banking is not working",
    ],
    "Customer Service Issues": [
        "Customer care executive is not responding to my complaint",
        "Branch staff was rude and unhelpful during my visit",
        "No response from the bank after multiple complaint follow ups",
        "Long wait time on the customer service helpline every time",
        "Complaint has not been resolved even after several follow ups",
        "Bank representative gave incorrect information about my account",
        "Email complaints to customer support go unanswered for weeks",
        "Grievance redressal process at the branch is extremely slow",
        "Customer service call keeps getting disconnected repeatedly",
        "No proper acknowledgment was given for my written complaint",
    ],
}


def train_and_save(model_path: str = None):
    texts, labels = [], []
    for category, samples in SEED_DATA.items():
        texts.extend(samples)
        labels.extend([category] * len(samples))

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, stop_words="english")),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    pipeline.fit(texts, labels)

    model_path = model_path or os.path.join(os.path.dirname(__file__), "model.joblib")
    joblib.dump(pipeline, model_path)
    print(f"Model trained on {len(texts)} samples and saved to {model_path}")
    return pipeline


if __name__ == "__main__":
    train_and_save()

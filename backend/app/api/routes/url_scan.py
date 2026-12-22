
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session
from urllib.parse import urlparse
from pathlib import Path
import ipaddress
import pandas as pd
import joblib

from app.db.database import get_db
from app.services.history_service import save_scan

router = APIRouter()

# Find project folder
PROJECT_DIR = Path(__file__).resolve().parents[4]

MODEL_PATH = (
    PROJECT_DIR
    / "ml-training"
    / "saved_models"
    / "url_random_forest.joblib"
)

# Load trained AI model
try:
    saved_data = joblib.load(MODEL_PATH)
    model = saved_data["model"]
    feature_names = saved_data["feature_names"]

    print("ScamShield AI URL model loaded successfully!")

except Exception as error:
    raise RuntimeError(f"Model loading failed: {error}")


# URL request schema
class URLRequest(BaseModel):
    url: HttpUrl


# Suspicious words
SUSPICIOUS_WORDS = [
    "login", "verify", "update", "secure",
    "account", "banking", "signin", "confirm",
    "password", "wallet", "paypal"
]


# Extract URL features
def extract_url_features(url: str):

    url = str(url).strip()

    parsed = urlparse(
        url if "://" in url else "//" + url
    )

    domain = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""

    try:
        ipaddress.ip_address(domain)
        is_ip = 1
    except ValueError:
        is_ip = 0

    features = {
        "url_length": len(url),
        "domain_length": len(domain),
        "path_length": len(path),
        "query_length": len(query),
        "uses_https": int(url.lower().startswith("https://")),
        "contains_ip_address": is_ip,
        "contains_at_symbol": int("@" in url),
        "contains_hyphen": int("-" in domain),
        "subdomain_count": max(
            0, len(domain.split(".")) - 2
        ),
        "digit_count": sum(c.isdigit() for c in url),
        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "special_character_count": sum(
            not c.isalnum() for c in url
        ),
        "path_depth": len(
            [part for part in path.split("/") if part]
        ),
        "suspicious_word_count": sum(
            word in url.lower()
            for word in SUSPICIOUS_WORDS
        )
    }

    return features


# Explain URL characteristics
def explain_url(features, url):

    reasons = []
    lower_url = url.lower()

    if features["uses_https"] == 0:
        reasons.append(
            "This URL does not use HTTPS encryption."
        )

    if features["contains_ip_address"] == 1:
        reasons.append(
            "This URL uses an IP address instead of a regular domain name."
        )

    if features["contains_at_symbol"] == 1:
        reasons.append(
            "This URL contains an '@' symbol, which can be used to disguise a destination."
        )

    if features["subdomain_count"] >= 2:
        reasons.append(
            "This URL contains multiple subdomains."
        )

    matched_words = [
        word for word in SUSPICIOUS_WORDS
        if word in lower_url
    ]

    if matched_words:
        reasons.append(
            "Suspicious words found: " + ", ".join(matched_words)
        )

    if features["url_length"] > 75:
        reasons.append(
            "The URL is unusually long."
        )

    if features["path_depth"] >= 4:
        reasons.append(
            "The URL contains several nested path segments."
        )

    if features["digit_count"] >= 5:
        reasons.append(
            "The URL contains many numeric characters."
        )

    if features["hyphen_count"] >= 3:
        reasons.append(
            "The URL contains several hyphens."
        )

    if not reasons:
        reasons.append(
            "No obvious warning indicators were found by these checks. "
            "This does not guarantee that the website is safe."
        )

    return reasons


# URL scanning endpoint
@router.post("/scan/url")
def scan_url(
    request: URLRequest,
    db: Session = Depends(get_db)
):

    try:
        # Normalize URL
        url = str(request.url).rstrip("/")

        # Extract features
        features = extract_url_features(url)

        # Generate explanation
        explanation = explain_url(features, url)

        input_data = pd.DataFrame(
            [features],
            columns=feature_names
        )

        # AI prediction
        prediction = int(model.predict(input_data)[0])

        probabilities = model.predict_proba(input_data)[0]

        phishing_index = list(model.classes_).index(0)

        phishing_probability = float(
            probabilities[phishing_index]
        )

        # Calculate risk level
        if phishing_probability >= 0.70:
            risk_level = "High"
        elif phishing_probability >= 0.40:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        # Prediction result
        result = (
            "Phishing" if prediction == 0
            else "Legitimate"
        )

        # Save scan result to database
        save_scan(
            db=db,
            scan_type="URL",
            scanned_content=url,
            prediction=result,
            risk_level=risk_level,
            probability=round(
                phishing_probability * 100, 2
            )
        )

        # Return API response
        return {
            "project": "ScamShield AI",
            "submitted_url": url,
            "prediction": result,
            "risk_level": risk_level,
            "phishing_probability": round(
                phishing_probability * 100, 2
            ),
            "extracted_features": features,
            "explanation": explanation,
            "message": (
                "Potential phishing URL detected."
                if prediction == 0
                else "URL classified as legitimate by the AI model. "
                     "This does not guarantee the website is safe."
            )
        }

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"URL scanning failed: {str(error)}"
        )

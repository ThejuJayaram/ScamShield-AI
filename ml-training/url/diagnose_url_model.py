
import joblib
import pandas as pd
from pathlib import Path
from urllib.parse import urlparse
import ipaddress

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_FILE = BASE_DIR / "saved_models" / "url_random_forest.joblib"

saved_data = joblib.load(MODEL_FILE)

model = saved_data["model"]
feature_names = saved_data["feature_names"]

SUSPICIOUS_WORDS = [
    "login", "verify", "update", "secure",
    "account", "banking", "signin", "confirm",
    "password", "wallet", "paypal"
]

def extract_features(url):
    url = str(url).strip()
    parsed = urlparse(url if "://" in url else "//" + url)

    domain = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""

    try:
        ipaddress.ip_address(domain)
        is_ip = 1
    except ValueError:
        is_ip = 0

    return {
        "url_length": len(url),
        "domain_length": len(domain),
        "path_length": len(path),
        "query_length": len(query),
        "uses_https": int(url.lower().startswith("https://")),
        "contains_ip_address": is_ip,
        "contains_at_symbol": int("@" in url),
        "contains_hyphen": int("-" in domain),
        "subdomain_count": max(0, len(domain.split(".")) - 2),
        "digit_count": sum(c.isdigit() for c in url),
        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "special_character_count": sum(not c.isalnum() for c in url),
        "path_depth": len([p for p in path.split("/") if p]),
        "suspicious_word_count": sum(
            word in url.lower() for word in SUSPICIOUS_WORDS
        )
    }

test_urls = [
    "https://www.google.com",
    "https://www.google.com/",
    "https://www.youtube.com",
    "https://www.microsoft.com",
    "https://www.amazon.com",
]

print("\nSCAMSHIELD AI - MODEL DIAGNOSTICS")
print("=" * 55)

print("\nModel classes:", model.classes_)
print("\nTesting URLs:\n")

for url in test_urls:
    features = extract_features(url)
    data = pd.DataFrame([features], columns=feature_names)

    prediction = int(model.predict(data)[0])
    probabilities = model.predict_proba(data)[0]

    phishing_index = list(model.classes_).index(0)
    phishing_probability = probabilities[phishing_index] * 100

    result = "Phishing" if prediction == 0 else "Legitimate"

    print("URL:", url)
    print("Prediction:", result)
    print("Phishing probability:", round(phishing_probability, 2), "%")
    print("-" * 55)

print("\nTOP 10 IMPORTANT FEATURES:")
importance = pd.DataFrame({
    "Feature": feature_names,
    "Importance": model.feature_importances_
})

print(
    importance.sort_values(
        "Importance", ascending=False
    ).head(10).to_string(index=False)
)

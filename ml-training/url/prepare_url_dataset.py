
import pandas as pd
import re
import ipaddress
from pathlib import Path
from urllib.parse import urlparse

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "url_features.csv"
)

# Suspicious words commonly found in phishing URLs
SUSPICIOUS_WORDS = [
    "login", "verify", "update", "secure",
    "account", "banking", "signin", "confirm",
    "password", "wallet", "paypal"
]


def extract_features(url):

    url = str(url).strip()

    # Parse URL
    parsed = urlparse(url if "://" in url else "//" + url)

    domain = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""

    # Check whether domain is an IP address
    try:
        ipaddress.ip_address(domain)
        is_ip = 1
    except ValueError:
        is_ip = 0

    # Calculate URL features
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


def main():

    print("Loading original dataset...")

    df = pd.read_csv(INPUT_FILE, low_memory=False)

    print("Extracting URL features...")

    feature_data = pd.DataFrame(
        df["URL"].apply(extract_features).tolist()
    )

    # Add original classification label
    feature_data["label"] = df["label"].astype(int)

    # Save processed data
    OUTPUT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    feature_data.to_csv(OUTPUT_FILE, index=False)

    print("\nURL DATA PREPARATION COMPLETED")
    print("--------------------------------")
    print("Total records:", len(feature_data))
    print("Total features:", len(feature_data.columns) - 1)

    print("\nLabel distribution:")
    print(feature_data["label"].value_counts())

    print("\nSaved file:")
    print(OUTPUT_FILE)

    print("\nFirst five records:")
    print(feature_data.head())


if __name__ == "__main__":
    main()

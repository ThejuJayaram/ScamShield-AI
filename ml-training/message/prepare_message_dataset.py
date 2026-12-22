
import pandas as pd
import re
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw" / "messages"
    / "SMSSpamCollection"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed" / "messages"
    / "messages_processed.csv"
)

def clean_message(message):
    message = str(message).lower()
    message = re.sub(r"http\S+|www\S+", " URL ", message)
    message = re.sub(r"\s+", " ", message)
    return message.strip()

def main():

    print("=" * 55)
    print("SCAMSHIELD AI - MESSAGE DATA PREPARATION")
    print("=" * 55)

    print("\n1. Loading SMS dataset...")

    df = pd.read_csv(
        INPUT_FILE,
        sep="\t",
        header=None,
        names=["label", "message"],
        encoding="utf-8"
    )

    print("Total messages:", len(df))

    print("\n2. Cleaning messages...")

    df["clean_message"] = df["message"].apply(clean_message)

    # Convert labels into numbers:
    # ham = 0 (Normal)
    # spam = 1 (Spam)
    df["label"] = df["label"].map({
        "ham": 0,
        "spam": 1
    })

    df = df.dropna(subset=["label", "clean_message"])

    df["label"] = df["label"].astype(int)

    print("\n3. Message distribution:")

    print("Normal messages:", (df["label"] == 0).sum())
    print("Spam messages:", (df["label"] == 1).sum())

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df[["clean_message", "label"]].to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n4. Dataset saved successfully!")
    print("Saved location:", OUTPUT_FILE)

    print("\nSample messages:")
    print(df[["clean_message", "label"]].head())

    print("\nMESSAGE DATA PREPARATION COMPLETED")

if __name__ == "__main__":
    main()

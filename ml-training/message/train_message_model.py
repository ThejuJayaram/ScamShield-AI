
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed" / "messages"
    / "messages_processed.csv"
)

MODEL_DIR = BASE_DIR / "saved_models"
MODEL_FILE = MODEL_DIR / "message_spam_model.joblib"

print("=" * 60)
print("SCAMSHIELD AI - MESSAGE MODEL TRAINING")
print("=" * 60)

# 1. Load processed dataset
print("\n1. Loading message dataset...")

df = pd.read_csv(DATA_FILE)

X = df["clean_message"].astype(str)
y = df["label"].astype(int)

print("Total messages:", len(df))

# 2. Split dataset
print("\n2. Splitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training messages:", len(X_train))
print("Testing messages:", len(X_test))

# 3. Create AI pipeline
print("\n3. Creating TF-IDF and Logistic Regression model...")

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=20000,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# 4. Train model
print("\n4. Training message detection model...")

model.fit(X_train, y_train)

print("Model training completed!")

# 5. Evaluate model
print("\n5. Evaluating model...")

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred,
        labels=[0, 1],
        target_names=["Normal", "Spam"],
        zero_division=0
    )
)

print("\nConfusion Matrix:")

print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

# 6. Save trained model
print("\n6. Saving trained model...")

MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "label_mapping": {
            0: "Normal",
            1: "Spam"
        }
    },
    MODEL_FILE
)

print("\nModel saved successfully!")
print("Saved location:", MODEL_FILE)

print("\n" + "=" * 60)
print("MESSAGE MODEL TRAINING COMPLETED")
print("=" * 60)

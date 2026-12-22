
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed"
    / "url_features.csv"
)

MODEL_DIR = BASE_DIR / "saved_models"
MODEL_FILE = MODEL_DIR / "url_random_forest.joblib"

print("=" * 60)
print("SCAMSHIELD AI - URL PHISHING MODEL TRAINING")
print("=" * 60)

# 1. Load prepared dataset
print("\n1. Loading processed dataset...")

df = pd.read_csv(DATA_FILE)

# 2. Separate features and target
X = df.drop(columns=["label"])
y = df["label"]

print("Dataset records:", len(df))
print("Input features:", X.shape[1])

# 3. Split into training and testing data
print("\n2. Splitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# 4. Create Random Forest model
print("\n3. Creating Random Forest model...")

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)

# 5. Train the model
print("\n4. Training model...")

model.fit(X_train, y_train)

print("Model training completed!")

# 6. Predict test data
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
        target_names=[
            "Phishing",
            "Legitimate"
        ],
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

# 7. Display important features
print("\n6. Important URL features:")

importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print(importance.to_string(index=False))

# 8. Save trained model and feature names
print("\n7. Saving trained model...")

MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "feature_names": list(X.columns),
        "label_mapping": {
            0: "Phishing",
            1: "Legitimate"
        }
    },
    MODEL_FILE
)

print("\nModel saved successfully!")
print("Saved location:", MODEL_FILE)

print("\n" + "=" * 60)
print("SCAMSHIELD AI URL MODEL TRAINING COMPLETED")
print("=" * 60)

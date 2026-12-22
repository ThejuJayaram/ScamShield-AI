
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from pathlib import Path
import joblib
import re

from app.db.database import get_db
from app.services.history_service import save_scan

router = APIRouter()

# Find project folder
PROJECT_DIR = Path(__file__).resolve().parents[4]

MODEL_PATH = (
    PROJECT_DIR
    / "ml-training"
    / "saved_models"
    / "message_spam_model.joblib"
)

# Load trained message AI model
try:
    saved_data = joblib.load(MODEL_PATH)
    model = saved_data["model"]

    print("ScamShield AI message model loaded successfully!")

except Exception as error:
    raise RuntimeError(f"Could not load message model: {error}")


# Message request schema
class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


# Clean message
def clean_message(message):
    message = str(message).lower()
    message = re.sub(r"http\S+|www\S+", " URL ", message)
    message = re.sub(r"\s+", " ", message)
    return message.strip()


# Explain message characteristics
def explain_message(message):

    text = message.lower()
    reasons = []

    # Urgency indicators
    urgency_words = [
        "urgent", "immediately", "hurry",
        "limited time", "act now", "expire",
        "expires", "final warning"
    ]

    matched_urgency = [
        word for word in urgency_words if word in text
    ]

    if matched_urgency:
        reasons.append(
            "Urgency-related language found: "
            + ", ".join(matched_urgency)
        )

    # Sensitive information requests
    sensitive_words = [
        "otp", "password", "pin",
        "cvv", "bank details", "account details"
    ]

    matched_sensitive = [
        word for word in sensitive_words if word in text
    ]

    if matched_sensitive:
        reasons.append(
            "The message mentions sensitive information: "
            + ", ".join(matched_sensitive)
        )

    # Prize and reward indicators
    reward_words = [
        "won", "winner", "prize",
        "lottery", "reward", "claim"
    ]

    matched_rewards = [
        word for word in reward_words if word in text
    ]

    if matched_rewards:
        reasons.append(
            "Prize or reward-related words found: "
            + ", ".join(matched_rewards)
        )

    # Money-related indicators
    money_words = [
        "transfer money", "send money",
        "payment required", "upi",
        "refund", "free money"
    ]

    matched_money = [
        word for word in money_words if word in text
    ]

    if matched_money:
        reasons.append(
            "Money or payment-related language found: "
            + ", ".join(matched_money)
        )

    # Link detection
    if re.search(r"https?://|www\.", text):
        reasons.append(
            "The message contains a website link. "
            "Verify the destination before opening it."
        )

    # Click instructions
    click_words = [
        "click here", "click the link",
        "open this link", "visit now"
    ]

    matched_click = [
        word for word in click_words if word in text
    ]

    if matched_click:
        reasons.append(
            "The message encourages the recipient to open a link."
        )

    if not reasons:
        reasons.append(
            "No obvious warning indicators were found by these checks. "
            "This does not guarantee that the message is safe."
        )

    return reasons


# Message scanning endpoint
@router.post("/scan/message")
def scan_message(
    request: MessageRequest,
    db: Session = Depends(get_db)
):
    try:
        message = clean_message(request.message)

        # AI prediction
        prediction = int(model.predict([message])[0])

        probabilities = model.predict_proba([message])[0]

        spam_index = list(model.classes_).index(1)

        spam_probability = float(
            probabilities[spam_index]
        )

        # Calculate risk level
        if spam_probability >= 0.70:
            risk_level = "High"
        elif spam_probability >= 0.40:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        # Prediction result
        result = "Spam" if prediction == 1 else "Normal"

        # Generate explanation
        explanation = explain_message(request.message)

        # Save scan result to database
        save_scan(
            db=db,
            scan_type="Message",
            scanned_content=request.message,
            prediction=result,
            risk_level=risk_level,
            probability=round(
                spam_probability * 100, 2
            )
        )

        # Return API response
        return {
            "project": "ScamShield AI",
            "prediction": result,
            "risk_level": risk_level,
            "spam_probability": round(
                spam_probability * 100, 2
            ),
            "explanation": explanation,
            "message": (
                "Potential spam message detected."
                if prediction == 1
                else "Message classified as normal by the AI model."
            )
        }

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Message scanning failed: {str(error)}"
        )

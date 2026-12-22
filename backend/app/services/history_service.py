
from sqlalchemy.orm import Session

from app.db.models import ScanHistory


def save_scan(
    db: Session,
    scan_type: str,
    scanned_content: str,
    prediction: str,
    risk_level: str,
    probability: float
):
    history = ScanHistory(
        scan_type=scan_type,
        scanned_content=scanned_content,
        prediction=prediction,
        risk_level=risk_level,
        probability=probability
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history

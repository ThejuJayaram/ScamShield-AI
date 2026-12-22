
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import ScanHistory

router = APIRouter()


@router.get("/history")
def get_scan_history(
    db: Session = Depends(get_db)
):
    records = (
        db.query(ScanHistory)
        .order_by(ScanHistory.id.desc())
        .limit(100)
        .all()
    )

    return {
        "project": "ScamShield AI",
        "total_records": len(records),
        "history": [
            {
                "id": record.id,
                "scan_type": record.scan_type,
                "scanned_content": record.scanned_content,
                "prediction": record.prediction,
                "risk_level": record.risk_level,
                "probability": record.probability,
                "created_at": record.created_at
            }
            for record in records
        ]
    }

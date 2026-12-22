from app.core.security import get_current_admin
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, HttpUrl, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SuspiciousReport

router = APIRouter()


class ReportRequest(BaseModel):
    url: HttpUrl
    reason: str | None = Field(default=None, max_length=1000)


# API 1: Submit a suspicious URL report
@router.post("/report/url")
def report_suspicious_url(
    request: ReportRequest,
    db: Session = Depends(get_db)
):
    try:
        report = SuspiciousReport(
            reported_url=str(request.url),
            reason=request.reason,
            status="Received"
        )

        db.add(report)
        db.commit()
        db.refresh(report)

        return {
            "project": "ScamShield AI",
            "message": "Suspicious URL reported successfully.",
            "report_id": report.id,
            "reported_url": report.reported_url,
            "status": report.status
        }

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Report submission failed."
        )


# API 2: Retrieve all suspicious URL reports
@router.get("/reports")
def get_all_reports(db: Session = Depends(get_db)):

    reports = (
        db.query(SuspiciousReport)
        .order_by(SuspiciousReport.id.desc())
        .limit(100)
        .all()
    )

    return {
        "project": "ScamShield AI",
        "total_reports": len(reports),
        "reports": [
            {
                "id": report.id,
                "reported_url": report.reported_url,
                "reason": report.reason,
                "status": report.status,
                "created_at": report.created_at
            }
            for report in reports
        ]
    }

from pydantic import BaseModel
from fastapi import HTTPException

class ReportStatusUpdate(BaseModel):
    status: str



@router.patch("/reports/{report_id}/status")
def update_report_status(
    report_id: int,
    request: ReportStatusUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    allowed_statuses = [
        "Received",
        "Under Review",
        "Confirmed",
        "Rejected"
    ]

    if request.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid report status."
        )

    report = (
        db.query(SuspiciousReport)
        .filter(SuspiciousReport.id == report_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found."
        )

    report.status = request.status

    db.commit()
    db.refresh(report)

    return {
        "message": "Report status updated successfully.",
        "report_id": report.id,
        "status": report.status
    }

def update_report_status(
    report_id: int,
    request: ReportStatusUpdate,
    db: Session = Depends(get_db)
):
    allowed_statuses = [
        "Received",
        "Under Review",
        "Confirmed",
        "Rejected"
    ]

    if request.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid report status."
        )

    report = (
        db.query(SuspiciousReport)
        .filter(SuspiciousReport.id == report_id)
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found."
        )

    report.status = request.status

    db.commit()
    db.refresh(report)

    return {
        "message": "Report status updated successfully.",
        "report_id": report.id,
        "status": report.status
    }

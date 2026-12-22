
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func

from app.db.database import Base


class ScanHistory(Base):
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    scan_type = Column(String(50), nullable=False)
    scanned_content = Column(String(10000), nullable=False)
    prediction = Column(String(50), nullable=False)
    risk_level = Column(String(30), nullable=False)
    probability = Column(Float, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


class SuspiciousReport(Base):
    __tablename__ = "suspicious_reports"

    id = Column(Integer, primary_key=True, index=True)

    reported_url = Column(String(2048), nullable=False)

    reason = Column(String(1000), nullable=True)

    status = Column(
        String(30),
        nullable=False,
        default="Received"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

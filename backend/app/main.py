
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import API routers
from app.api.routes.url_scan import router as url_scan_router
from app.api.routes.message_scan import router as message_scan_router
from app.api.routes.history import router as history_router
from app.api.routes.report import router as report_router
from app.api.routes.admin import router as admin_router

# Import database
from app.db.database import engine, Base
from app.db import models


# Create FastAPI application
app = FastAPI(
    title="ScamShield AI",
    description="AI-Based Phishing and Digital Scam Detection API",
    version="1.0.0"
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(
    url_scan_router,
    prefix="/api/v1",
    tags=["URL Scanning"]
)

app.include_router(
    message_scan_router,
    prefix="/api/v1",
    tags=["Message Scanning"]
)

app.include_router(
    history_router,
    prefix="/api/v1",
    tags=["Scan History"]
)

app.include_router(
    report_router,
    prefix="/api/v1",
    tags=["Suspicious Link Reports"]
)

app.include_router(
    admin_router,
    prefix="/api/v1",
    tags=["Admin Authentication"]
)


# Home endpoint
@app.get("/")
def home():
    return {
        "project": "ScamShield AI",
        "message": "Welcome to ScamShield AI Backend",
        "status": "Running"
    }


# Health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "ScamShield AI"
    }

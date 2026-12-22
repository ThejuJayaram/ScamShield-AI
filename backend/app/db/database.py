
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Find the backend folder
BACKEND_DIR = Path(__file__).resolve().parents[2]

# SQLite database location
DATABASE_PATH = BACKEND_DIR / "scamshield.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
Base = declarative_base()


# Database connection function
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Dedicated read-only engine for Agent 2 (Healthcare Discovery Agent)
readonly_engine = create_engine(
    settings.DATABASE_READONLY_URL or settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
ReadOnlySessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=readonly_engine)

Base = declarative_base()


def get_db():
    """Read-write database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_readonly_db():
    """Read-only database session dependency for Citizen Discovery Agent (Agent 2)."""
    db = ReadOnlySessionLocal()
    try:
        yield db
    finally:
        db.close()

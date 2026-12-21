import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api import admin, ai_search, districts, feedback, health, hospitals, schemes, verification
from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.pipeline.scheduler import start_scheduler, stop_scheduler
from app.pipeline.seed_official import bootstrap_reference_data

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if settings.APP_ENV != "test":
        try:
            with engine.begin() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
            Base.metadata.create_all(bind=engine)
            with engine.begin() as conn:
                conn.execute(
                    text(
                        """
                        DO $$
                        BEGIN
                            IF EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'swasthya_reader') THEN
                                GRANT SELECT ON ALL TABLES IN SCHEMA public TO swasthya_reader;
                            END IF;
                        END
                        $$;
                        """
                    )
                )
            db = SessionLocal()
            try:
                bootstrap_reference_data(db, run_live_collection=False)
            finally:
                db.close()
            start_scheduler()
        except Exception as exc:
            logger.error("Startup initialization encountered an error: %s", exc)
    yield
    stop_scheduler()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Swasthya Telangana API",
        description="AI-Powered Government Healthcare & Hospital Discovery Platform for Telangana",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    prefix = "/api"
    app.include_router(health.router, prefix=prefix)
    app.include_router(hospitals.router, prefix=prefix)
    app.include_router(schemes.router, prefix=prefix)
    app.include_router(districts.router, prefix=prefix)
    app.include_router(ai_search.router, prefix=prefix)
    app.include_router(verification.router, prefix=prefix)
    app.include_router(feedback.router, prefix=prefix)
    app.include_router(admin.router, prefix=prefix)

    return app


app = create_app()

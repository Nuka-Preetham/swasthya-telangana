"""CLI entrypoint for Agent 1 (Research and Data Collection Agent)."""
import logging
from sqlalchemy import text
from app.database import Base, SessionLocal, engine
from app.pipeline.seed_official import bootstrap_reference_data
from app.agents.research_agent import research_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main():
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
        summary = research_agent.run_full_refresh(db, compute_embeddings=True)
        print("=== Autonomous Data Collection Summary ===")
        for item in summary:
            print(item)
    finally:
        db.close()


if __name__ == "__main__":
    main()

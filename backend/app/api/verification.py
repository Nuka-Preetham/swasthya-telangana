from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.entities import DataSource, IngestionLog, VerificationHistory
from app.schemas.api import DataSourceOut, IngestionLogOut, VerificationHistoryOut

router = APIRouter(tags=["Verification Centre"])


@router.get("/verification/sources", response_model=List[DataSourceOut])
def list_data_sources(db: Session = Depends(get_db)):
    sources = db.query(DataSource).options(joinedload(DataSource.scheme)).order_by(DataSource.id.asc()).all()
    return [
        DataSourceOut(
            id=s.id,
            name=s.name,
            scheme_id=s.scheme_id,
            scheme_name=s.scheme.name if s.scheme else None,
            source_type=s.source_type,
            source_url=s.source_url,
            access_status=s.access_status,
            robots_policy=s.robots_policy,
            notes=s.notes,
            last_checked_at=s.last_checked_at,
            last_success_at=s.last_success_at,
            is_active=s.is_active,
        )
        for s in sources
    ]


@router.get("/verification/logs", response_model=List[IngestionLogOut])
def list_ingestion_logs(limit: int = Query(default=30, ge=1, le=100), db: Session = Depends(get_db)):
    logs = (
        db.query(IngestionLog)
        .options(joinedload(IngestionLog.data_source))
        .order_by(IngestionLog.started_at.desc())
        .limit(limit)
        .all()
    )
    return [
        IngestionLogOut(
            id=l.id,
            data_source_id=l.data_source_id,
            data_source_name=l.data_source.name if l.data_source else None,
            job_type=l.job_type,
            status=l.status,
            records_fetched=l.records_fetched,
            records_inserted=l.records_inserted,
            records_updated=l.records_updated,
            duplicates_merged=l.duplicates_merged,
            outdated_flagged=l.outdated_flagged,
            error_message=l.error_message,
            started_at=l.started_at,
            finished_at=l.finished_at,
        )
        for l in logs
    ]


@router.get("/verification/history", response_model=List[VerificationHistoryOut])
def list_verification_history(limit: int = Query(default=40, ge=1, le=200), db: Session = Depends(get_db)):
    rows = db.query(VerificationHistory).order_by(VerificationHistory.changed_at.desc()).limit(limit).all()
    return [VerificationHistoryOut.model_validate(r) for r in rows]

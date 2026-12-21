from fastapi import APIRouter, Depends
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import (
    District,
    Hospital,
    HospitalScheme,
    IngestionLog,
    Scheme,
    Specialty,
    UserFeedback,
    VerificationStatus,
)
from app.schemas.api import PlatformStatsOut

router = APIRouter(tags=["Health & Stats"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "Swasthya Telangana API"}


@router.get("/stats", response_model=PlatformStatsOut)
def get_platform_stats(db: Session = Depends(get_db)):
    real_hospitals = db.query(Hospital).filter(Hospital.is_demo.is_(False)).count()
    demo_hospitals = db.query(Hospital).filter(Hospital.is_demo.is_(True)).count()

    verified_assoc = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.OFFICIALLY_VERIFIED,
        )
        .count()
    )
    pending_assoc = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.VERIFICATION_PENDING,
        )
        .count()
    )
    outdated_assoc = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.OUTDATED,
        )
        .count()
    )
    conflicting_assoc = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.CONFLICTING_INFORMATION,
        )
        .count()
    )

    districts_covered = (
        db.query(func.count(func.distinct(Hospital.district_id)))
        .filter(Hospital.is_demo.is_(False))
        .scalar()
        or 0
    )
    total_schemes = db.query(Scheme).filter(Scheme.is_active.is_(True)).count()
    total_specialties = db.query(Specialty).count()
    pending_feedback = db.query(UserFeedback).filter(UserFeedback.status == "pending").count()
    last_log = db.query(func.max(IngestionLog.finished_at)).scalar()

    return PlatformStatsOut(
        total_hospitals=real_hospitals + demo_hospitals,
        real_hospitals=real_hospitals,
        demo_hospitals=demo_hospitals,
        verified_associations=verified_assoc,
        pending_associations=pending_assoc,
        outdated_associations=outdated_assoc,
        conflicting_associations=conflicting_assoc,
        total_districts_covered=districts_covered,
        total_schemes=total_schemes,
        total_specialties=total_specialties,
        pending_feedback=pending_feedback,
        last_ingestion_at=last_log,
    )

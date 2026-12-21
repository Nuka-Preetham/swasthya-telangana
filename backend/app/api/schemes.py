from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.entities import Hospital, HospitalScheme, Scheme, TreatmentPackage, VerificationStatus
from app.schemas.api import SchemeDetailOut, SchemeSummaryOut, TreatmentPackageOut

router = APIRouter(tags=["Schemes"])


@router.get("/schemes", response_model=List[SchemeSummaryOut])
def list_schemes(db: Session = Depends(get_db)):
    schemes = db.query(Scheme).order_by(Scheme.id.asc()).all()

    total_counts = dict(
        db.query(HospitalScheme.scheme_id, func.count(HospitalScheme.id))
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(Hospital.is_demo.is_(False))
        .group_by(HospitalScheme.scheme_id)
        .all()
    )
    verified_counts = dict(
        db.query(HospitalScheme.scheme_id, func.count(HospitalScheme.id))
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.OFFICIALLY_VERIFIED,
        )
        .group_by(HospitalScheme.scheme_id)
        .all()
    )

    return [
        SchemeSummaryOut(
            id=s.id,
            slug=s.slug,
            code=s.code,
            name=s.name,
            full_name=s.full_name,
            administering_body=s.administering_body,
            coverage_limit=s.coverage_limit,
            description=s.description,
            official_url=s.official_url,
            helpline=s.helpline,
            is_active=s.is_active,
            hospital_count=total_counts.get(s.id, 0),
            verified_hospital_count=verified_counts.get(s.id, 0),
        )
        for s in schemes
    ]


@router.get("/schemes/{slug}", response_model=SchemeDetailOut)
def get_scheme_detail(slug: str, db: Session = Depends(get_db)):
    s = (
        db.query(Scheme)
        .options(joinedload(Scheme.treatment_packages))
        .filter((Scheme.slug == slug) | (Scheme.code.ilike(slug)))
        .first()
    )
    if not s:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    total_count = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(HospitalScheme.scheme_id == s.id, Hospital.is_demo.is_(False))
        .count()
    )
    verified_count = (
        db.query(HospitalScheme)
        .join(Hospital, Hospital.id == HospitalScheme.hospital_id)
        .filter(
            HospitalScheme.scheme_id == s.id,
            Hospital.is_demo.is_(False),
            HospitalScheme.verification_status == VerificationStatus.OFFICIALLY_VERIFIED,
        )
        .count()
    )

    packages = (
        db.query(TreatmentPackage)
        .filter(TreatmentPackage.scheme_id == s.id)
        .order_by(TreatmentPackage.package_code.asc())
        .limit(50)
        .all()
    )

    return SchemeDetailOut(
        id=s.id,
        slug=s.slug,
        code=s.code,
        name=s.name,
        full_name=s.full_name,
        administering_body=s.administering_body,
        coverage_limit=s.coverage_limit,
        description=s.description,
        official_url=s.official_url,
        helpline=s.helpline,
        is_active=s.is_active,
        hospital_count=total_count,
        verified_hospital_count=verified_count,
        eligibility_summary=s.eligibility_summary,
        benefits_summary=s.benefits_summary,
        coverage_details=s.coverage_details,
        exclusions=s.exclusions,
        required_documents=list(s.required_documents or []),
        application_process=list(s.application_process or []),
        packages=[
            TreatmentPackageOut(
                id=p.id,
                scheme_id=p.scheme_id,
                scheme_code=s.code,
                package_code=p.package_code,
                package_name=p.package_name,
                procedure_details=p.procedure_details,
                max_coverage_inr=p.max_coverage_inr,
                official_source_url=p.official_source_url,
            )
            for p in packages
        ],
    )

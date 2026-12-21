from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from geoalchemy2.elements import WKTElement
from sqlalchemy.orm import Session, joinedload

from app.agents.research_agent import research_agent
from app.api.deps import get_current_admin, require_roles
from app.database import get_db
from app.models.entities import (
    AdminUser,
    DataSource,
    District,
    Hospital,
    HospitalScheme,
    HospitalType,
    Scheme,
    UserFeedback,
    VerificationHistory,
    VerificationStatus,
)
from app.schemas.api import (
    AdminLoginRequest,
    AdminTokenResponse,
    DataSourceUpdateRequest,
    FeedbackOut,
    FeedbackReviewRequest,
    HospitalCreateRequest,
    HospitalSchemeCreateRequest,
    HospitalUpdateRequest,
    SchemeUpdateRequest,
    VerificationUpdateRequest,
)
from app.services.auth import create_access_token, verify_password
from app.services.deduplication import normalize_address, normalize_hospital_name
from app.services.embeddings import embed_text

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.post("/login", response_model=AdminTokenResponse)
def admin_login(payload: AdminLoginRequest, db: Session = Depends(get_db)):
    user = db.query(AdminUser).filter(AdminUser.email == payload.email.strip()).first()
    if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    token = create_access_token(subject=user.email, role=user.role.value, user_id=user.id)
    return AdminTokenResponse(
        access_token=token,
        admin={
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
        },
    )


@router.get("/me")
def get_admin_profile(admin: AdminUser = Depends(get_current_admin)):
    return {
        "id": admin.id,
        "email": admin.email,
        "full_name": admin.full_name,
        "role": admin.role.value,
    }


@router.post("/refresh")
def trigger_autonomous_refresh(
    admin: AdminUser = Depends(require_roles(["super_admin", "data_engineer"])),
    db: Session = Depends(get_db),
):
    summary = research_agent.run_full_refresh(db, compute_embeddings=True)
    return {"triggered_by": admin.email, "summary": summary}


@router.post("/hospitals", status_code=status.HTTP_201_CREATED)
def create_hospital_admin(
    payload: HospitalCreateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier", "data_engineer"])),
    db: Session = Depends(get_db),
):
    district = db.query(District).filter(District.id == payload.district_id).first()
    if not district:
        raise HTTPException(status_code=404, detail="District not found.")

    loc_wkt = (
        WKTElement(f"POINT({payload.longitude} {payload.latitude})", srid=4326)
        if payload.latitude is not None and payload.longitude is not None
        else None
    )
    h = Hospital(
        canonical_name=payload.canonical_name.strip(),
        normalized_name=normalize_hospital_name(payload.canonical_name),
        hospital_type=HospitalType(payload.hospital_type),
        address=payload.address.strip(),
        normalized_address=normalize_address(payload.address),
        city=payload.city or district.headquarters,
        mandal=payload.mandal,
        pincode=payload.pincode,
        district_id=district.id,
        phone=payload.phone,
        email=payload.email,
        latitude=payload.latitude,
        longitude=payload.longitude,
        location=loc_wkt,
        nabh_accredited=payload.nabh_accredited,
        is_demo=payload.is_demo,
        primary_source_url=payload.primary_source_url,
        embedding=embed_text(
            f"{payload.canonical_name}. {payload.hospital_type} hospital in {district.name}, Telangana. {payload.address}",
            allow_model_load=False,
        ),
    )
    db.add(h)
    db.commit()
    db.refresh(h)
    return {"id": h.id, "canonical_name": h.canonical_name, "created_by": admin.email}


@router.patch("/hospitals/{hospital_id}")
def update_hospital_admin(
    hospital_id: int,
    payload: HospitalUpdateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier", "data_engineer"])),
    db: Session = Depends(get_db),
):
    h = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="Hospital not found.")
    if payload.canonical_name is not None:
        h.canonical_name = payload.canonical_name.strip()
        h.normalized_name = normalize_hospital_name(payload.canonical_name)
    if payload.hospital_type is not None:
        h.hospital_type = HospitalType(payload.hospital_type)
    if payload.address is not None:
        h.address = payload.address.strip()
        h.normalized_address = normalize_address(payload.address)
    if payload.city is not None:
        h.city = payload.city.strip()
    if payload.phone is not None:
        h.phone = payload.phone.strip()
    if payload.nabh_accredited is not None:
        h.nabh_accredited = payload.nabh_accredited
    db.commit()
    return {"id": h.id, "canonical_name": h.canonical_name, "updated_by": admin.email}


@router.post("/hospital-schemes", status_code=status.HTTP_201_CREATED)
def link_hospital_scheme_admin(
    payload: HospitalSchemeCreateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier"])),
    db: Session = Depends(get_db),
):
    h = db.query(Hospital).filter(Hospital.id == payload.hospital_id).first()
    s = db.query(Scheme).filter(Scheme.id == payload.scheme_id).first()
    if not h or not s:
        raise HTTPException(status_code=404, detail="Hospital or Scheme not found.")

    existing = (
        db.query(HospitalScheme)
        .filter(HospitalScheme.hospital_id == h.id, HospitalScheme.scheme_id == s.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Hospital-scheme association already exists.")

    now = datetime.now(timezone.utc)
    v_status = VerificationStatus(payload.verification_status)
    hs = HospitalScheme(
        hospital_id=h.id,
        scheme_id=s.id,
        official_source_url=payload.official_source_url.strip(),
        source_document_ref=payload.source_document_ref.strip(),
        retrieved_at=now,
        last_verified_at=now if v_status == VerificationStatus.OFFICIALLY_VERIFIED else None,
        verification_status=v_status,
        evidence=payload.evidence,
    )
    db.add(hs)
    db.flush()
    db.add(
        VerificationHistory(
            hospital_id=h.id,
            scheme_id=s.id,
            hospital_scheme_id=hs.id,
            previous_status=None,
            new_status=v_status.value,
            change_reason=f"Added via Admin Console by {admin.email}",
            source_url=hs.official_source_url,
            source_document_ref=hs.source_document_ref,
            evidence=hs.evidence,
            changed_by=admin.email,
        )
    )
    db.commit()
    return {"id": hs.id, "hospital_id": h.id, "scheme_id": s.id, "verification_status": hs.verification_status.value}


@router.patch("/hospital-schemes/{hospital_scheme_id}/verify")
def update_scheme_verification(
    hospital_scheme_id: int,
    payload: VerificationUpdateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier"])),
    db: Session = Depends(get_db),
):
    hs = db.query(HospitalScheme).filter(HospitalScheme.id == hospital_scheme_id).first()
    if not hs:
        raise HTTPException(status_code=404, detail="Hospital-scheme association not found.")

    prev = hs.verification_status.value
    new_status = VerificationStatus(payload.verification_status)
    hs.verification_status = new_status
    if new_status == VerificationStatus.OFFICIALLY_VERIFIED:
        hs.last_verified_at = datetime.now(timezone.utc)
    if payload.evidence:
        hs.evidence = payload.evidence
    if payload.source_url:
        hs.official_source_url = payload.source_url

    db.add(
        VerificationHistory(
            hospital_id=hs.hospital_id,
            scheme_id=hs.scheme_id,
            hospital_scheme_id=hs.id,
            previous_status=prev,
            new_status=new_status.value,
            change_reason=payload.change_reason,
            source_url=hs.official_source_url,
            source_document_ref=hs.source_document_ref,
            evidence=hs.evidence,
            changed_by=admin.email,
        )
    )
    db.commit()
    return {
        "id": hs.id,
        "previous_status": prev,
        "new_status": hs.verification_status.value,
        "updated_by": admin.email,
    }


@router.patch("/schemes/{scheme_id}")
def update_scheme_admin(
    scheme_id: int,
    payload: SchemeUpdateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier"])),
    db: Session = Depends(get_db),
):
    s = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    if payload.coverage_limit is not None:
        s.coverage_limit = payload.coverage_limit
    if payload.helpline is not None:
        s.helpline = payload.helpline
    if payload.is_active is not None:
        s.is_active = payload.is_active
    db.commit()
    return {"id": s.id, "code": s.code, "is_active": s.is_active, "updated_by": admin.email}


@router.patch("/data-sources/{source_id}")
def update_data_source_admin(
    source_id: int,
    payload: DataSourceUpdateRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "data_engineer"])),
    db: Session = Depends(get_db),
):
    ds = db.query(DataSource).filter(DataSource.id == source_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail="Data source not found.")
    if payload.is_active is not None:
        ds.is_active = payload.is_active
    if payload.notes is not None:
        ds.notes = payload.notes
    db.commit()
    return {"id": ds.id, "name": ds.name, "is_active": ds.is_active, "updated_by": admin.email}


@router.get("/outdated")
def list_flagged_records(
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier", "data_engineer"])),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(HospitalScheme)
        .options(joinedload(HospitalScheme.hospital).joinedload(Hospital.district), joinedload(HospitalScheme.scheme))
        .filter(
            HospitalScheme.verification_status.in_(
                [
                    VerificationStatus.OUTDATED,
                    VerificationStatus.CONFLICTING_INFORMATION,
                    VerificationStatus.VERIFICATION_PENDING,
                ]
            )
        )
        .order_by(HospitalScheme.updated_at.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": r.id,
            "hospital_id": r.hospital_id,
            "hospital_name": r.hospital.canonical_name if r.hospital else "",
            "district": r.hospital.district.name if r.hospital and r.hospital.district else "",
            "scheme_code": r.scheme.code if r.scheme else "",
            "verification_status": r.verification_status.value,
            "official_source_url": r.official_source_url,
            "last_verified_at": r.last_verified_at,
            "evidence": r.evidence,
        }
        for r in rows
    ]


@router.get("/feedback", response_model=List[FeedbackOut])
def list_feedback_admin(
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier"])),
    db: Session = Depends(get_db),
):
    rows = db.query(UserFeedback).order_by(UserFeedback.created_at.desc()).limit(100).all()
    return [
        FeedbackOut(
            id=r.id,
            hospital_id=r.hospital_id,
            scheme_id=r.scheme_id,
            feedback_type=r.feedback_type,
            reporter_name=r.reporter_name,
            reporter_email=r.reporter_email,
            message=r.message,
            suggested_correction=r.suggested_correction,
            status=r.status,
            admin_notes=r.admin_notes,
            created_at=r.created_at,
            reviewed_at=r.reviewed_at,
        )
        for r in rows
    ]


@router.patch("/feedback/{feedback_id}")
def review_feedback(
    feedback_id: int,
    payload: FeedbackReviewRequest,
    admin: AdminUser = Depends(require_roles(["super_admin", "verifier"])),
    db: Session = Depends(get_db),
):
    item = db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Feedback item not found.")
    item.status = payload.status
    if payload.admin_notes is not None:
        item.admin_notes = payload.admin_notes
    item.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    return {"id": item.id, "status": item.status, "reviewed_by": admin.email}

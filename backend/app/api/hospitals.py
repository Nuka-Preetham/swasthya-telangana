import math
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.entities import (
    District,
    Hospital,
    HospitalScheme,
    HospitalSpecialty,
    HospitalType,
    Scheme,
    Specialty,
    TreatmentPackage,
    VerificationHistory,
    VerificationStatus,
)
from app.schemas.api import (
    HospitalDetailOut,
    HospitalSchemeOut,
    HospitalSummaryOut,
    PaginatedHospitalsOut,
    SpecialtyOut,
    TreatmentPackageOut,
    VerificationHistoryOut,
)

router = APIRouter(tags=["Hospitals"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def _serialize_summary(h: Hospital, distance_km: Optional[float] = None) -> HospitalSummaryOut:
    return HospitalSummaryOut(
        id=h.id,
        canonical_name=h.canonical_name,
        hospital_type=h.hospital_type.value,
        address=h.address,
        city=h.city,
        mandal=h.mandal,
        pincode=h.pincode,
        district_id=h.district_id,
        district_name=h.district.name if h.district else "",
        phone=h.phone,
        aarogya_mithra_contact=h.aarogya_mithra_contact,
        latitude=h.latitude,
        longitude=h.longitude,
        nabh_accredited=h.nabh_accredited,
        is_demo=h.is_demo,
        distance_km=distance_km,
        schemes=[
            HospitalSchemeOut(
                id=hs.id,
                scheme_id=hs.scheme_id,
                scheme_code=hs.scheme.code,
                scheme_name=hs.scheme.name,
                scheme_slug=hs.scheme.slug,
                empanelment_code=hs.empanelment_code,
                official_source_url=hs.official_source_url,
                source_document_ref=hs.source_document_ref,
                retrieved_at=hs.retrieved_at,
                last_verified_at=hs.last_verified_at,
                verification_status=hs.verification_status.value,
                evidence=hs.evidence,
                is_delisted=hs.is_delisted,
            )
            for hs in h.hospital_schemes
        ],
        specialties=[
            SpecialtyOut(
                id=hsp.specialty.id,
                code=hsp.specialty.code,
                name=hsp.specialty.name,
                category=hsp.specialty.category,
            )
            for hsp in h.hospital_specialties[:15]
            if hsp.specialty
        ],
    )


@router.get("/specialties", response_model=List[SpecialtyOut])
def list_specialties(db: Session = Depends(get_db)):
    return db.query(Specialty).order_by(Specialty.name.asc()).all()


@router.get("/hospitals/compare", response_model=List[HospitalDetailOut])
def compare_hospitals(
    ids: str = Query(..., description="Comma-separated hospital IDs (2 to 4)"),
    db: Session = Depends(get_db),
):
    try:
        id_list = [int(x.strip()) for x in ids.split(",") if x.strip()]
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Hospital IDs must be integers.") from exc
    if not id_list or len(id_list) > 4:
        raise HTTPException(status_code=400, detail="Provide between 1 and 4 hospital IDs.")

    hospitals = (
        db.query(Hospital)
        .options(
            joinedload(Hospital.district),
            joinedload(Hospital.hospital_schemes).joinedload(HospitalScheme.scheme),
            joinedload(Hospital.hospital_specialties).joinedload(HospitalSpecialty.specialty),
            joinedload(Hospital.verification_history),
        )
        .filter(Hospital.id.in_(id_list))
        .all()
    )
    results: List[HospitalDetailOut] = []
    for h in hospitals:
        summary = _serialize_summary(h)
        results.append(
            HospitalDetailOut(
                **summary.model_dump(),
                email=h.email,
                website=h.website,
                primary_source_url=h.primary_source_url,
                created_at=h.created_at,
                updated_at=h.updated_at,
                verification_history=[
                    VerificationHistoryOut.model_validate(vh)
                    for vh in sorted(h.verification_history, key=lambda x: x.changed_at, reverse=True)[:10]
                ],
                supported_packages=[],
            )
        )
    return results


@router.get("/hospitals", response_model=PaginatedHospitalsOut)
def list_hospitals(
    q: Optional[str] = Query(default=None),
    district: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    scheme: Optional[str] = Query(default=None, description="Scheme code or slug"),
    specialty: Optional[str] = Query(default=None),
    hospital_type: Optional[str] = Query(default=None),
    verification_status: Optional[str] = Query(default=None),
    nabh_only: bool = Query(default=False),
    include_demo: bool = Query(default=False),
    lat: Optional[float] = Query(default=None),
    lng: Optional[float] = Query(default=None),
    radius_km: Optional[float] = Query(default=None, ge=1, le=300),
    sort_by: str = Query(default="relevance", pattern="^(relevance|name|distance|schemes)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Hospital).options(
        joinedload(Hospital.district),
        joinedload(Hospital.hospital_schemes).joinedload(HospitalScheme.scheme),
        joinedload(Hospital.hospital_specialties).joinedload(HospitalSpecialty.specialty),
    )

    if not include_demo:
        query = query.filter(Hospital.is_demo.is_(False))

    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Hospital.canonical_name.ilike(term),
                Hospital.address.ilike(term),
                Hospital.city.ilike(term),
                Hospital.mandal.ilike(term),
            )
        )

    if district:
        query = query.join(District, Hospital.district_id == District.id).filter(
            or_(District.name.ilike(district), District.code.ilike(district))
        )

    if city:
        query = query.filter(or_(Hospital.city.ilike(f"%{city}%"), Hospital.mandal.ilike(f"%{city}%")))

    if hospital_type:
        try:
            query = query.filter(Hospital.hospital_type == HospitalType(hospital_type.lower()))
        except ValueError:
            pass

    if nabh_only:
        query = query.filter(Hospital.nabh_accredited.is_(True))

    if scheme or verification_status:
        query = query.join(HospitalScheme, Hospital.id == HospitalScheme.hospital_id)
        if scheme:
            query = query.join(Scheme, HospitalScheme.scheme_id == Scheme.id).filter(
                or_(Scheme.code.ilike(scheme), Scheme.slug.ilike(scheme))
            )
        if verification_status:
            try:
                query = query.filter(
                    HospitalScheme.verification_status == VerificationStatus(verification_status)
                )
            except ValueError:
                pass

    if specialty:
        query = (
            query.join(HospitalSpecialty, Hospital.id == HospitalSpecialty.hospital_id)
            .join(Specialty, HospitalSpecialty.specialty_id == Specialty.id)
            .filter(Specialty.name.ilike(f"%{specialty}%"))
        )

    if lat is not None and lng is not None and radius_km is not None:
        query = query.filter(Hospital.latitude.isnot(None), Hospital.longitude.isnot(None))

    all_matches = query.distinct().all()

    items_with_dist = []
    for h in all_matches:
        dist_km = None
        if lat is not None and lng is not None and h.latitude is not None and h.longitude is not None:
            dist_km = _haversine_km(lat, lng, h.latitude, h.longitude)
            if radius_km is not None and dist_km > radius_km:
                continue
        items_with_dist.append((h, dist_km))

    if sort_by == "name":
        items_with_dist.sort(key=lambda x: x[0].canonical_name.lower())
    elif sort_by == "distance" and lat is not None and lng is not None:
        items_with_dist.sort(key=lambda x: x[1] if x[1] is not None else 99999.0)
    elif sort_by == "schemes":
        items_with_dist.sort(key=lambda x: len(x[0].hospital_schemes), reverse=True)
    else:
        items_with_dist.sort(
            key=lambda x: (
                sum(1 for hs in x[0].hospital_schemes if hs.verification_status == VerificationStatus.OFFICIALLY_VERIFIED),
                1 if x[0].nabh_accredited else 0,
                1 if x[0].latitude is not None else 0,
            ),
            reverse=True,
        )

    total = len(items_with_dist)
    start = (page - 1) * page_size
    sliced = items_with_dist[start : start + page_size]

    return PaginatedHospitalsOut(
        total=total,
        page=page,
        page_size=page_size,
        items=[_serialize_summary(h, d) for h, d in sliced],
    )


@router.get("/hospitals/{hospital_id}", response_model=HospitalDetailOut)
def get_hospital_detail(hospital_id: int, db: Session = Depends(get_db)):
    h = (
        db.query(Hospital)
        .options(
            joinedload(Hospital.district),
            joinedload(Hospital.hospital_schemes).joinedload(HospitalScheme.scheme),
            joinedload(Hospital.hospital_specialties).joinedload(HospitalSpecialty.specialty),
            joinedload(Hospital.verification_history),
        )
        .filter(Hospital.id == hospital_id)
        .first()
    )
    if not h:
        raise HTTPException(status_code=404, detail="Hospital not found.")

    scheme_ids = [hs.scheme_id for hs in h.hospital_schemes]
    spec_ids = [hsp.specialty_id for hsp in h.hospital_specialties]
    packages: List[TreatmentPackageOut] = []
    if scheme_ids and spec_ids:
        pkg_rows = (
            db.query(TreatmentPackage)
            .options(joinedload(TreatmentPackage.scheme))
            .filter(
                TreatmentPackage.scheme_id.in_(scheme_ids),
                TreatmentPackage.specialty_id.in_(spec_ids),
            )
            .limit(20)
            .all()
        )
        packages = [
            TreatmentPackageOut(
                id=p.id,
                scheme_id=p.scheme_id,
                scheme_code=p.scheme.code if p.scheme else "",
                package_code=p.package_code,
                package_name=p.package_name,
                procedure_details=p.procedure_details,
                max_coverage_inr=p.max_coverage_inr,
                official_source_url=p.official_source_url,
            )
            for p in pkg_rows
        ]

    summary = _serialize_summary(h)
    return HospitalDetailOut(
        **summary.model_dump(),
        email=h.email,
        website=h.website,
        primary_source_url=h.primary_source_url,
        created_at=h.created_at,
        updated_at=h.updated_at,
        verification_history=[
            VerificationHistoryOut.model_validate(vh)
            for vh in sorted(h.verification_history, key=lambda x: x.changed_at, reverse=True)
        ],
        supported_packages=packages,
    )

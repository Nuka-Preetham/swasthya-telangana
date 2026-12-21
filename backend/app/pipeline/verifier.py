import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Set
from geoalchemy2.elements import WKTElement
from sqlalchemy.orm import Session

from app.models.entities import (
    DataSource,
    District,
    Hospital,
    HospitalScheme,
    HospitalSpecialty,
    HospitalType,
    IngestionLog,
    Scheme,
    Specialty,
    VerificationHistory,
    VerificationStatus,
)
from app.pipeline.collectors import CollectionResult, RawHospitalRecord
from app.services.deduplication import (
    canonicalize_district,
    is_duplicate_hospital,
    normalize_address,
    normalize_hospital_name,
    normalize_hospital_type,
    normalize_text,
)
from app.services.embeddings import embed_batch

logger = logging.getLogger(__name__)


def _to_hospital_type(raw: str, name: str) -> HospitalType:
    norm = normalize_hospital_type(raw, name)
    return HospitalType(norm)


def _to_verification_status(raw: str) -> VerificationStatus:
    try:
        return VerificationStatus(raw)
    except ValueError:
        return VerificationStatus.VERIFICATION_PENDING


def ingest_collection_result(
    db: Session,
    result: CollectionResult,
    data_source: Optional[DataSource] = None,
    job_type: str = "scheduled_refresh",
    compute_embeddings: bool = True,
) -> IngestionLog:
    """
    Validate, normalize, deduplicate, and ingest a CollectionResult into PostgreSQL.
    Maintains strict per-scheme verification provenance and VerificationHistory.
    """
    now = datetime.now(timezone.utc)
    if data_source is None:
        data_source = db.query(DataSource).filter(DataSource.name == result.source_name).first()

    log = IngestionLog(
        data_source_id=data_source.id if data_source else 1,
        job_type=job_type,
        status=result.status,
        records_fetched=len(result.records),
        snapshot_hash=result.snapshot_hash,
        error_message=result.error_message,
        started_at=now,
    )

    if data_source:
        data_source.last_checked_at = now
        if result.status == "blocked_captcha":
            data_source.access_status = "captcha_gated"
        elif result.status == "unavailable":
            data_source.access_status = "unavailable"
        elif result.status == "success":
            data_source.access_status = "accessible"
            data_source.last_success_at = now

    if result.status != "success" or not result.records:
        log.finished_at = datetime.now(timezone.utc)
        if data_source:
            db.add(log)
            db.commit()
        return log

    scheme = db.query(Scheme).filter(Scheme.code == result.scheme_code).first()
    if not scheme:
        log.status = "failed"
        log.error_message = f"Scheme code {result.scheme_code} not found in database."
        log.finished_at = datetime.now(timezone.utc)
        if data_source:
            db.add(log)
            db.commit()
        return log

    # Preload caches for fast ingestion across 1200+ hospitals
    districts: Dict[str, District] = {d.name: d for d in db.query(District).all()}
    specialties_by_norm: Dict[str, Specialty] = {s.normalized_name: s for s in db.query(Specialty).all()}
    existing_hospitals: List[Hospital] = db.query(Hospital).filter(Hospital.is_demo.is_(False)).all()
    hospitals_by_district: Dict[int, List[Hospital]] = {}
    for h in existing_hospitals:
        hospitals_by_district.setdefault(h.district_id, []).append(h)

    metro_ids = [
        districts[d].id
        for d in ("Hyderabad", "Ranga Reddy", "Medchal-Malkajgiri")
        if d in districts
    ]

    existing_hs_map: Dict[int, HospitalScheme] = {
        hs.hospital_id: hs
        for hs in db.query(HospitalScheme).filter(HospitalScheme.scheme_id == scheme.id).all()
    }
    existing_hspec_set: Set[tuple] = set(
        db.query(HospitalSpecialty.hospital_id, HospitalSpecialty.specialty_id).all()
    )

    inserted = 0
    updated = 0
    duplicates_merged = 0
    seen_hospital_ids: Set[int] = set()
    hospitals_needing_embedding: List[Hospital] = []

    for rec in result.records:
        canon_dist = canonicalize_district(rec.district_name)
        if not canon_dist or canon_dist not in districts:
            # Default fallback check by city if district wasn't mapped
            canon_dist = canonicalize_district(rec.city or "") or "Hyderabad"
        district = districts.get(canon_dist)
        if not district:
            continue

        norm_name = normalize_hospital_name(rec.hospital_name)
        norm_addr = normalize_address(rec.address)
        if not norm_name:
            continue

        # Candidate search in same district + metro ring for cross-scheme deduplication
        candidate_pool = list(hospitals_by_district.get(district.id, []))
        if district.id in metro_ids:
            for mid in metro_ids:
                if mid != district.id:
                    candidate_pool.extend(hospitals_by_district.get(mid, []))

        matched_hospital: Optional[Hospital] = None
        for cand in candidate_pool:
            if cand.normalized_name == norm_name and cand.district_id == district.id:
                matched_hospital = cand
                break
            dup, _score = is_duplicate_hospital(
                rec.hospital_name,
                rec.address,
                canon_dist,
                cand.canonical_name,
                cand.address,
                districts_name_by_id(districts, cand.district_id),
            )
            if dup:
                matched_hospital = cand
                break

        if matched_hospital is None:
            loc_wkt = (
                WKTElement(f"POINT({rec.longitude} {rec.latitude})", srid=4326)
                if rec.latitude is not None and rec.longitude is not None
                else None
            )
            matched_hospital = Hospital(
                canonical_name=rec.hospital_name.strip(),
                normalized_name=norm_name,
                hospital_type=_to_hospital_type(rec.hospital_type, rec.hospital_name),
                address=rec.address.strip(),
                normalized_address=norm_addr,
                city=rec.city or district.headquarters,
                mandal=rec.mandal,
                district_id=district.id,
                phone=rec.phone,
                aarogya_mithra_contact=rec.aarogya_mithra_contact,
                latitude=rec.latitude,
                longitude=rec.longitude,
                location=loc_wkt,
                nabh_accredited=rec.nabh_accredited,
                is_demo=False,
                primary_source_url=rec.official_source_url,
            )
            db.add(matched_hospital)
            db.flush()
            hospitals_by_district.setdefault(district.id, []).append(matched_hospital)
            hospitals_needing_embedding.append(matched_hospital)
            inserted += 1
        else:
            duplicates_merged += 1
            changed = False
            if matched_hospital.latitude is None and rec.latitude is not None and rec.longitude is not None:
                matched_hospital.latitude = rec.latitude
                matched_hospital.longitude = rec.longitude
                matched_hospital.location = WKTElement(f"POINT({rec.longitude} {rec.latitude})", srid=4326)
                changed = True
            if not matched_hospital.phone and rec.phone:
                matched_hospital.phone = rec.phone
                changed = True
            if not matched_hospital.aarogya_mithra_contact and rec.aarogya_mithra_contact:
                matched_hospital.aarogya_mithra_contact = rec.aarogya_mithra_contact
                changed = True
            if rec.nabh_accredited and not matched_hospital.nabh_accredited:
                matched_hospital.nabh_accredited = True
                changed = True
            if len(rec.address or "") > len(matched_hospital.address or "") + 8:
                matched_hospital.address = rec.address.strip()
                matched_hospital.normalized_address = norm_addr
                changed = True
            if changed:
                hospitals_needing_embedding.append(matched_hospital)
                updated += 1

        seen_hospital_ids.add(matched_hospital.id)

        # Upsert HospitalScheme with strict verification provenance
        v_status = _to_verification_status(rec.verification_status)
        hs = existing_hs_map.get(matched_hospital.id)
        if hs is None:
            hs = HospitalScheme(
                hospital_id=matched_hospital.id,
                scheme_id=scheme.id,
                empanelment_code=rec.empanelment_code,
                official_source_url=rec.official_source_url,
                source_document_ref=rec.source_document_ref,
                retrieved_at=result.retrieved_at,
                last_verified_at=now if v_status == VerificationStatus.OFFICIALLY_VERIFIED else None,
                verification_status=v_status,
                evidence=rec.evidence,
                is_delisted=rec.is_delisted,
            )
            db.add(hs)
            db.flush()
            existing_hs_map[matched_hospital.id] = hs
            db.add(
                VerificationHistory(
                    hospital_id=matched_hospital.id,
                    scheme_id=scheme.id,
                    hospital_scheme_id=hs.id,
                    previous_status=None,
                    new_status=v_status.value,
                    change_reason=f"Initial ingestion from {result.source_name}",
                    source_url=rec.official_source_url,
                    source_document_ref=rec.source_document_ref,
                    evidence=rec.evidence,
                    changed_by="research_agent",
                )
            )
        else:
            prev_status = hs.verification_status.value
            hs.retrieved_at = result.retrieved_at
            hs.official_source_url = rec.official_source_url
            hs.source_document_ref = rec.source_document_ref
            hs.evidence = rec.evidence
            hs.is_delisted = rec.is_delisted
            if v_status == VerificationStatus.OFFICIALLY_VERIFIED:
                hs.last_verified_at = now
            if prev_status != v_status.value:
                hs.verification_status = v_status
                db.add(
                    VerificationHistory(
                        hospital_id=matched_hospital.id,
                        scheme_id=scheme.id,
                        hospital_scheme_id=hs.id,
                        previous_status=prev_status,
                        new_status=v_status.value,
                        change_reason=f"Status updated during refresh from {result.source_name}",
                        source_url=rec.official_source_url,
                        source_document_ref=rec.source_document_ref,
                        evidence=rec.evidence,
                        changed_by="research_agent",
                    )
                )

        # Link Specialties
        for spec_name in rec.specialties:
            s_norm = normalize_text(spec_name)
            if not s_norm:
                continue
            spec = specialties_by_norm.get(s_norm)
            if spec is None:
                spec = Specialty(name=spec_name.strip(), normalized_name=s_norm, category="Clinical")
                db.add(spec)
                db.flush()
                specialties_by_norm[s_norm] = spec
            if (matched_hospital.id, spec.id) not in existing_hspec_set:
                db.add(
                    HospitalSpecialty(
                        hospital_id=matched_hospital.id,
                        specialty_id=spec.id,
                        scheme_id=scheme.id,
                        verification_status=v_status,
                        source_url=rec.official_source_url,
                        last_verified_at=now if v_status == VerificationStatus.OFFICIALLY_VERIFIED else None,
                    )
                )
                existing_hspec_set.add((matched_hospital.id, spec.id))

    # Flag previously verified records absent from full refresh snapshot as outdated
    outdated_flagged = 0
    if len(result.records) >= 50:
        for hosp_id, hs in existing_hs_map.items():
            if hosp_id not in seen_hospital_ids and hs.verification_status == VerificationStatus.OFFICIALLY_VERIFIED:
                prev = hs.verification_status.value
                hs.verification_status = VerificationStatus.OUTDATED
                outdated_flagged += 1
                db.add(
                    VerificationHistory(
                        hospital_id=hosp_id,
                        scheme_id=scheme.id,
                        hospital_scheme_id=hs.id,
                        previous_status=prev,
                        new_status=VerificationStatus.OUTDATED.value,
                        change_reason=f"Hospital absent from latest official {result.source_name} snapshot; flagged as outdated pending review.",
                        source_url=hs.official_source_url,
                        source_document_ref=hs.source_document_ref,
                        changed_by="research_agent",
                    )
                )

    db.flush()

    # Compute local pgvector embeddings for semantic discovery
    if compute_embeddings and hospitals_needing_embedding:
        dist_name_map = {d.id: d.name for d in districts.values()}
        texts = []
        unique_hosps = list({h.id: h for h in hospitals_needing_embedding}.values())
        for h in unique_hosps:
            dname = dist_name_map.get(h.district_id, "")
            texts.append(
                f"{h.canonical_name}. {h.hospital_type.value} hospital in {h.city or ''}, {dname} district, Telangana. Address: {h.address}"
            )
        vectors = embed_batch(texts, allow_model_load=True)
        for h, vec in zip(unique_hosps, vectors):
            h.embedding = vec

    log.records_inserted = inserted
    log.records_updated = updated
    log.duplicates_merged = duplicates_merged
    log.outdated_flagged = outdated_flagged
    log.finished_at = datetime.now(timezone.utc)
    if data_source:
        db.add(log)
    db.commit()
    return log


def districts_name_by_id(districts: Dict[str, District], district_id: int) -> str:
    for name, d in districts.items():
        if d.id == district_id:
            return name
    return ""

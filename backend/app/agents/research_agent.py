import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List
from sqlalchemy.orm import Session

from app.models.entities import (
    DataSource,
    HospitalScheme,
    Scheme,
    TreatmentPackage,
    VerificationHistory,
    VerificationStatus,
)
from app.pipeline.collectors import (
    check_pmjay_portal_status,
    collect_aarogyasri_hospitals,
    collect_cghs_telangana_hospitals,
    collect_ehs_hospitals,
    collect_ehs_package_pdf,
)
from app.pipeline.verifier import ingest_collection_result

logger = logging.getLogger(__name__)


class ResearchAndCollectionAgent:
    """
    Agent 1: Autonomous Research and Data Collection Agent.
    Operates with read-write pipeline privileges. Responsible for collecting official
    government healthcare directories, deduplicating records, validating evidence,
    and monitoring data freshness. Never auto-publishes unsupported claims.
    """

    def run_full_refresh(self, db: Session, compute_embeddings: bool = True) -> List[Dict]:
        results_summary: List[Dict] = []

        collectors = [
            ("Rajiv Aarogyasri Official Network Directory", collect_aarogyasri_hospitals),
            ("Telangana Employees Health Scheme (EHS) Directory", collect_ehs_hospitals),
            ("CGHS Ministry of Health & Family Welfare Portal", collect_cghs_telangana_hospitals),
            ("NHA Ayushman Bharat PM-JAY Hospital Portal", check_pmjay_portal_status),
        ]

        for source_name, collector_fn in collectors:
            data_source = db.query(DataSource).filter(DataSource.name == source_name).first()
            if data_source and not data_source.is_active:
                continue

            logger.info("[Agent 1] Running collector: %s", source_name)
            col_result = collector_fn()
            log = ingest_collection_result(
                db=db,
                result=col_result,
                data_source=data_source,
                job_type="autonomous_agent_refresh",
                compute_embeddings=compute_embeddings,
            )
            results_summary.append(
                {
                    "source": source_name,
                    "scheme": col_result.scheme_code,
                    "status": log.status,
                    "fetched": log.records_fetched,
                    "inserted": log.records_inserted,
                    "updated": log.records_updated,
                    "duplicates_merged": log.duplicates_merged,
                    "outdated_flagged": log.outdated_flagged,
                    "error": log.error_message,
                }
            )

        # Extract official EHS treatment packages from PDF
        pkg_count = self.refresh_ehs_packages(db)
        if pkg_count:
            results_summary.append(
                {
                    "source": "Telangana EHS Package Prices PDF",
                    "scheme": "EHS",
                    "status": "success",
                    "fetched": pkg_count,
                    "inserted": pkg_count,
                    "updated": 0,
                    "duplicates_merged": 0,
                    "outdated_flagged": 0,
                    "error": None,
                }
            )

        stale_count = self.flag_stale_records(db)
        if stale_count:
            logger.info("[Agent 1] Flagged %d stale records older than 90 days.", stale_count)

        return results_summary

    def refresh_ehs_packages(self, db: Session) -> int:
        ehs_scheme = db.query(Scheme).filter(Scheme.code == "EHS").first()
        if not ehs_scheme:
            return 0
        raw_pkgs = collect_ehs_package_pdf()
        if not raw_pkgs:
            return 0
        now = datetime.now(timezone.utc)
        added = 0
        for pkg in raw_pkgs:
            existing = (
                db.query(TreatmentPackage)
                .filter(
                    TreatmentPackage.scheme_id == ehs_scheme.id,
                    TreatmentPackage.package_code == pkg.package_code,
                )
                .first()
            )
            if existing is None:
                db.add(
                    TreatmentPackage(
                        scheme_id=ehs_scheme.id,
                        package_code=pkg.package_code,
                        package_name=pkg.package_name,
                        procedure_details=pkg.procedure_details,
                        max_coverage_inr=pkg.max_coverage_inr,
                        official_source_url=pkg.official_source_url,
                        last_verified_at=now,
                    )
                )
                added += 1
        if added:
            db.commit()
        return added

    def flag_stale_records(self, db: Session, max_age_days: int = 90) -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
        stale_rows = (
            db.query(HospitalScheme)
            .filter(
                HospitalScheme.verification_status == VerificationStatus.OFFICIALLY_VERIFIED,
                HospitalScheme.last_verified_at.isnot(None),
                HospitalScheme.last_verified_at < cutoff,
            )
            .all()
        )
        count = 0
        for hs in stale_rows:
            hs.verification_status = VerificationStatus.OUTDATED
            db.add(
                VerificationHistory(
                    hospital_id=hs.hospital_id,
                    scheme_id=hs.scheme_id,
                    hospital_scheme_id=hs.id,
                    previous_status=VerificationStatus.OFFICIALLY_VERIFIED.value,
                    new_status=VerificationStatus.OUTDATED.value,
                    change_reason=f"Record exceeds {max_age_days}-day freshness threshold without re-verification.",
                    source_url=hs.official_source_url,
                    source_document_ref=hs.source_document_ref,
                    changed_by="research_agent_freshness_monitor",
                )
            )
            count += 1
        if count:
            db.commit()
        return count


research_agent = ResearchAndCollectionAgent()

from datetime import datetime, timezone
from enum import Enum as PyEnum
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from geoalchemy2 import Geography
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class VerificationStatus(str, PyEnum):
    OFFICIALLY_VERIFIED = "officially_verified"
    VERIFICATION_PENDING = "verification_pending"
    OUTDATED = "outdated"
    CONFLICTING_INFORMATION = "conflicting_information"
    INFORMATION_UNAVAILABLE = "information_unavailable"


class HospitalType(str, PyEnum):
    GOVERNMENT = "government"
    PRIVATE = "private"
    TRUST = "trust"
    DIAGNOSTIC = "diagnostic"


class AdminRole(str, PyEnum):
    SUPER_ADMIN = "super_admin"
    VERIFIER = "verifier"
    DATA_ENGINEER = "data_engineer"


class District(Base):
    __tablename__ = "districts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    normalized_name = Column(String(120), unique=True, nullable=False, index=True)
    code = Column(String(20), unique=True, nullable=True)
    headquarters = Column(String(120), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    hospitals = relationship("Hospital", back_populates="district")


class Scheme(Base):
    __tablename__ = "schemes"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    code = Column(String(40), unique=True, nullable=False, index=True)
    name = Column(String(180), nullable=False)
    full_name = Column(String(300), nullable=False)
    administering_body = Column(String(250), nullable=False)
    coverage_limit = Column(String(180), nullable=True)
    description = Column(Text, nullable=False)
    eligibility_summary = Column(Text, nullable=False)
    benefits_summary = Column(Text, nullable=False)
    coverage_details = Column(Text, nullable=False)
    exclusions = Column(Text, nullable=False)
    required_documents = Column(JSONB, default=list, nullable=False)
    application_process = Column(JSONB, default=list, nullable=False)
    official_url = Column(String(500), nullable=False)
    helpline = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    hospital_schemes = relationship("HospitalScheme", back_populates="scheme", cascade="all, delete-orphan")
    treatment_packages = relationship("TreatmentPackage", back_populates="scheme", cascade="all, delete-orphan")
    data_sources = relationship("DataSource", back_populates="scheme")


class Specialty(Base):
    __tablename__ = "specialties"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(40), unique=True, nullable=True, index=True)
    name = Column(String(180), unique=True, nullable=False, index=True)
    normalized_name = Column(String(180), unique=True, nullable=False, index=True)
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    treatments = relationship("Treatment", back_populates="specialty", cascade="all, delete-orphan")
    hospital_specialties = relationship("HospitalSpecialty", back_populates="specialty", cascade="all, delete-orphan")


class Treatment(Base):
    __tablename__ = "treatments"

    id = Column(Integer, primary_key=True, index=True)
    specialty_id = Column(Integer, ForeignKey("specialties.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(60), unique=True, nullable=True)
    name = Column(String(250), nullable=False, index=True)
    description = Column(Text, nullable=True)

    specialty = relationship("Specialty", back_populates="treatments")
    packages = relationship("TreatmentPackage", back_populates="treatment")


class TreatmentPackage(Base):
    __tablename__ = "treatment_packages"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    specialty_id = Column(Integer, ForeignKey("specialties.id", ondelete="SET NULL"), nullable=True, index=True)
    treatment_id = Column(Integer, ForeignKey("treatments.id", ondelete="SET NULL"), nullable=True, index=True)
    package_code = Column(String(80), nullable=False, index=True)
    package_name = Column(String(300), nullable=False)
    procedure_details = Column(Text, nullable=True)
    max_coverage_inr = Column(Integer, nullable=True)
    official_source_url = Column(String(500), nullable=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)

    scheme = relationship("Scheme", back_populates="treatment_packages")
    specialty = relationship("Specialty")
    treatment = relationship("Treatment", back_populates="packages")

    __table_args__ = (
        UniqueConstraint("scheme_id", "package_code", name="uq_scheme_package_code"),
    )


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(220), unique=True, nullable=False)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    source_type = Column(String(40), nullable=False)  # html_directory, pdf, csv, excel, json, api
    source_url = Column(String(600), nullable=False)
    access_status = Column(String(50), default="accessible", nullable=False)  # accessible, captcha_gated, unavailable
    robots_policy = Column(String(120), nullable=True)
    notes = Column(Text, nullable=True)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    last_success_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    scheme = relationship("Scheme", back_populates="data_sources")
    ingestion_logs = relationship("IngestionLog", back_populates="data_source", cascade="all, delete-orphan")


class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(Integer, primary_key=True, index=True)
    canonical_name = Column(String(300), nullable=False, index=True)
    normalized_name = Column(String(300), nullable=False, index=True)
    hospital_type = Column(
        Enum(HospitalType, name="hospital_type_enum", values_callable=lambda x: [e.value for e in x]),
        default=HospitalType.PRIVATE,
        nullable=False,
        index=True,
    )
    address = Column(Text, nullable=False)
    normalized_address = Column(Text, nullable=False)
    city = Column(String(120), nullable=True, index=True)
    mandal = Column(String(120), nullable=True)
    pincode = Column(String(15), nullable=True)
    district_id = Column(Integer, ForeignKey("districts.id", ondelete="RESTRICT"), nullable=False, index=True)
    phone = Column(String(180), nullable=True)
    email = Column(String(180), nullable=True)
    website = Column(String(350), nullable=True)
    aarogya_mithra_contact = Column(String(250), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location = Column(Geography(geometry_type="POINT", srid=4326), nullable=True)
    nabh_accredited = Column(Boolean, default=False, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False, index=True)
    primary_source_url = Column(String(600), nullable=True)
    embedding = Column(Vector(384), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    district = relationship("District", back_populates="hospitals")
    hospital_schemes = relationship("HospitalScheme", back_populates="hospital", cascade="all, delete-orphan")
    hospital_specialties = relationship("HospitalSpecialty", back_populates="hospital", cascade="all, delete-orphan")
    verification_history = relationship("VerificationHistory", back_populates="hospital", cascade="all, delete-orphan")
    feedback_items = relationship("UserFeedback", back_populates="hospital")

    __table_args__ = (
        Index("ix_hospitals_district_type", "district_id", "hospital_type"),
        Index("ix_hospitals_norm_name_district", "normalized_name", "district_id"),
    )


class HospitalScheme(Base):
    __tablename__ = "hospital_schemes"

    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(Integer, ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    empanelment_code = Column(String(120), nullable=True)
    official_source_url = Column(String(600), nullable=False)
    source_document_ref = Column(String(400), nullable=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)
    verification_status = Column(
        Enum(VerificationStatus, name="verification_status_enum", values_callable=lambda x: [e.value for e in x]),
        default=VerificationStatus.VERIFICATION_PENDING,
        nullable=False,
        index=True,
    )
    evidence = Column(Text, nullable=True)
    is_delisted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    hospital = relationship("Hospital", back_populates="hospital_schemes")
    scheme = relationship("Scheme", back_populates="hospital_schemes")

    __table_args__ = (
        UniqueConstraint("hospital_id", "scheme_id", name="uq_hospital_scheme"),
    )


class HospitalSpecialty(Base):
    __tablename__ = "hospital_specialties"

    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(Integer, ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    specialty_id = Column(Integer, ForeignKey("specialties.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    verification_status = Column(
        Enum(VerificationStatus, name="specialty_verification_status_enum", values_callable=lambda x: [e.value for e in x]),
        default=VerificationStatus.VERIFICATION_PENDING,
        nullable=False,
    )
    source_url = Column(String(600), nullable=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)

    hospital = relationship("Hospital", back_populates="hospital_specialties")
    specialty = relationship("Specialty", back_populates="hospital_specialties")

    __table_args__ = (
        UniqueConstraint("hospital_id", "specialty_id", name="uq_hospital_specialty"),
    )


class VerificationHistory(Base):
    __tablename__ = "verification_history"

    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(Integer, ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    hospital_scheme_id = Column(Integer, ForeignKey("hospital_schemes.id", ondelete="SET NULL"), nullable=True)
    previous_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=False)
    change_reason = Column(Text, nullable=False)
    source_url = Column(String(600), nullable=True)
    source_document_ref = Column(String(400), nullable=True)
    evidence = Column(Text, nullable=True)
    changed_by = Column(String(180), default="research_agent", nullable=False)
    changed_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    hospital = relationship("Hospital", back_populates="verification_history")


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    full_name = Column(String(180), nullable=False)
    hashed_password = Column(String(300), nullable=False)
    role = Column(
        Enum(AdminRole, name="admin_role_enum", values_callable=lambda x: [e.value for e in x]),
        default=AdminRole.VERIFIER,
        nullable=False,
    )
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(Integer, ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True)
    feedback_type = Column(String(50), default="correction", nullable=False)
    reporter_name = Column(String(150), nullable=False)
    reporter_email = Column(String(200), nullable=True)
    message = Column(Text, nullable=False)
    suggested_correction = Column(JSONB, nullable=True)
    status = Column(String(40), default="pending", nullable=False, index=True)
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    hospital = relationship("Hospital", back_populates="feedback_items")


class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id = Column(Integer, primary_key=True, index=True)
    data_source_id = Column(Integer, ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    job_type = Column(String(80), nullable=False)
    status = Column(String(40), nullable=False, index=True)
    records_fetched = Column(Integer, default=0, nullable=False)
    records_inserted = Column(Integer, default=0, nullable=False)
    records_updated = Column(Integer, default=0, nullable=False)
    duplicates_merged = Column(Integer, default=0, nullable=False)
    outdated_flagged = Column(Integer, default=0, nullable=False)
    error_message = Column(Text, nullable=True)
    snapshot_hash = Column(String(128), nullable=True)
    started_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    finished_at = Column(DateTime(timezone=True), nullable=True)

    data_source = relationship("DataSource", back_populates="ingestion_logs")

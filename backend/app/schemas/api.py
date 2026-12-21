from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DistrictOut(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    headquarters: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    hospital_count: int = 0

    model_config = {"from_attributes": True}


class SpecialtyOut(BaseModel):
    id: int
    code: Optional[str] = None
    name: str
    category: Optional[str] = None

    model_config = {"from_attributes": True}


class HospitalSchemeOut(BaseModel):
    id: int
    scheme_id: int
    scheme_code: str
    scheme_name: str
    scheme_slug: str
    empanelment_code: Optional[str] = None
    official_source_url: str
    source_document_ref: str
    retrieved_at: datetime
    last_verified_at: Optional[datetime] = None
    verification_status: str
    evidence: Optional[str] = None
    is_delisted: bool = False


class VerificationHistoryOut(BaseModel):
    id: int
    hospital_id: int
    scheme_id: Optional[int] = None
    previous_status: Optional[str] = None
    new_status: str
    change_reason: str
    source_url: Optional[str] = None
    source_document_ref: Optional[str] = None
    evidence: Optional[str] = None
    changed_by: str
    changed_at: datetime

    model_config = {"from_attributes": True}


class HospitalSummaryOut(BaseModel):
    id: int
    canonical_name: str
    hospital_type: str
    address: str
    city: Optional[str] = None
    mandal: Optional[str] = None
    pincode: Optional[str] = None
    district_id: int
    district_name: str
    phone: Optional[str] = None
    aarogya_mithra_contact: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    nabh_accredited: bool = False
    is_demo: bool = False
    distance_km: Optional[float] = None
    schemes: List[HospitalSchemeOut] = []
    specialties: List[SpecialtyOut] = []
    match_reason: Optional[str] = None


class TreatmentPackageOut(BaseModel):
    id: int
    scheme_id: int
    scheme_code: str
    package_code: str
    package_name: str
    procedure_details: Optional[str] = None
    max_coverage_inr: Optional[int] = None
    official_source_url: Optional[str] = None


class HospitalDetailOut(HospitalSummaryOut):
    email: Optional[str] = None
    website: Optional[str] = None
    primary_source_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    verification_history: List[VerificationHistoryOut] = []
    supported_packages: List[TreatmentPackageOut] = []


class PaginatedHospitalsOut(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[HospitalSummaryOut]


class SchemeSummaryOut(BaseModel):
    id: int
    slug: str
    code: str
    name: str
    full_name: str
    administering_body: str
    coverage_limit: Optional[str] = None
    description: str
    official_url: str
    helpline: Optional[str] = None
    is_active: bool
    hospital_count: int = 0
    verified_hospital_count: int = 0


class SchemeDetailOut(SchemeSummaryOut):
    eligibility_summary: str
    benefits_summary: str
    coverage_details: str
    exclusions: str
    required_documents: List[str] = []
    application_process: List[str] = []
    packages: List[TreatmentPackageOut] = []


class AISearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=600)
    language: str = Field(default="en", pattern="^(en|te|hi)$")
    limit: int = Field(default=8, ge=1, le=25)
    include_pending: bool = True


class AIExtractedFilters(BaseModel):
    district: Optional[str] = None
    scheme_code: Optional[str] = None
    specialty: Optional[str] = None
    hospital_type: Optional[str] = None
    intent: str = "hospital_discovery"


class AISearchResponse(BaseModel):
    query: str
    language: str
    answer: str
    ai_mode: str  # "gemini_rag" or "local_rag_fallback"
    quota_notice: Optional[str] = None
    disclaimer: str
    extracted_filters: AIExtractedFilters
    hospitals: List[HospitalSummaryOut]
    follow_up_suggestions: List[str]
    sources: List[str]


class DataSourceOut(BaseModel):
    id: int
    name: str
    scheme_id: Optional[int] = None
    scheme_name: Optional[str] = None
    source_type: str
    source_url: str
    access_status: str
    robots_policy: Optional[str] = None
    notes: Optional[str] = None
    last_checked_at: Optional[datetime] = None
    last_success_at: Optional[datetime] = None
    is_active: bool


class IngestionLogOut(BaseModel):
    id: int
    data_source_id: int
    data_source_name: Optional[str] = None
    job_type: str
    status: str
    records_fetched: int
    records_inserted: int
    records_updated: int
    duplicates_merged: int
    outdated_flagged: int
    error_message: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None


class FeedbackCreate(BaseModel):
    hospital_id: Optional[int] = None
    scheme_id: Optional[int] = None
    feedback_type: str = Field(default="correction", max_length=50)
    reporter_name: str = Field(..., min_length=2, max_length=150)
    reporter_email: Optional[str] = Field(default=None, max_length=200)
    message: str = Field(..., min_length=5, max_length=2500)
    suggested_correction: Optional[Dict[str, Any]] = None


class FeedbackOut(BaseModel):
    id: int
    hospital_id: Optional[int] = None
    scheme_id: Optional[int] = None
    feedback_type: str
    reporter_name: str
    reporter_email: Optional[str] = None
    message: str
    suggested_correction: Optional[Dict[str, Any]] = None
    status: str
    admin_notes: Optional[str] = None
    created_at: datetime
    reviewed_at: Optional[datetime] = None


class AdminLoginRequest(BaseModel):
    email: str
    password: str


class AdminTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    admin: Dict[str, Any]


class VerificationUpdateRequest(BaseModel):
    verification_status: str = Field(
        ...,
        pattern="^(officially_verified|verification_pending|outdated|conflicting_information|information_unavailable)$",
    )
    change_reason: str = Field(..., min_length=3, max_length=1000)
    evidence: Optional[str] = None
    source_url: Optional[str] = None


class FeedbackReviewRequest(BaseModel):
    status: str = Field(..., pattern="^(pending|reviewed|resolved|rejected)$")
    admin_notes: Optional[str] = None


class HospitalCreateRequest(BaseModel):
    canonical_name: str = Field(..., min_length=2, max_length=300)
    hospital_type: str = Field(default="private", pattern="^(government|private|trust|diagnostic)$")
    address: str = Field(..., min_length=4)
    city: Optional[str] = None
    mandal: Optional[str] = None
    pincode: Optional[str] = None
    district_id: int
    phone: Optional[str] = None
    email: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    nabh_accredited: bool = False
    is_demo: bool = False
    primary_source_url: Optional[str] = None


class HospitalUpdateRequest(BaseModel):
    canonical_name: Optional[str] = Field(default=None, min_length=2, max_length=300)
    hospital_type: Optional[str] = Field(default=None, pattern="^(government|private|trust|diagnostic)$")
    address: Optional[str] = None
    city: Optional[str] = None
    phone: Optional[str] = None
    nabh_accredited: Optional[bool] = None


class HospitalSchemeCreateRequest(BaseModel):
    hospital_id: int
    scheme_id: int
    verification_status: str = Field(
        default="verification_pending",
        pattern="^(officially_verified|verification_pending|outdated|conflicting_information|information_unavailable)$",
    )
    official_source_url: str = Field(..., min_length=5, max_length=600)
    source_document_ref: str = Field(..., min_length=3, max_length=400)
    evidence: Optional[str] = None


class SchemeUpdateRequest(BaseModel):
    coverage_limit: Optional[str] = None
    helpline: Optional[str] = None
    is_active: Optional[bool] = None


class DataSourceUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class PlatformStatsOut(BaseModel):
    total_hospitals: int
    real_hospitals: int
    demo_hospitals: int
    verified_associations: int
    pending_associations: int
    outdated_associations: int
    conflicting_associations: int
    total_districts_covered: int
    total_schemes: int
    total_specialties: int
    pending_feedback: int
    last_ingestion_at: Optional[datetime] = None

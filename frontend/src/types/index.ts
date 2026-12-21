export type LanguageCode = "en" | "te" | "hi";

export type VerificationStatusType =
  | "officially_verified"
  | "verification_pending"
  | "outdated"
  | "conflicting_information"
  | "information_unavailable";

export interface District {
  id: number;
  name: string;
  code?: string;
  headquarters: string;
  latitude?: number;
  longitude?: number;
  hospital_count: number;
}

export interface Specialty {
  id: number;
  code?: string;
  name: string;
  category?: string;
}

export interface HospitalScheme {
  id: number;
  scheme_id: number;
  scheme_code: string;
  scheme_name: string;
  scheme_slug: string;
  empanelment_code?: string;
  official_source_url: string;
  source_document_ref: string;
  retrieved_at: string;
  last_verified_at?: string;
  verification_status: VerificationStatusType;
  evidence?: string;
  is_delisted: boolean;
}

export interface HospitalSummary {
  id: number;
  canonical_name: string;
  hospital_type: "government" | "private" | "trust" | "diagnostic";
  address: string;
  city?: string;
  mandal?: string;
  pincode?: string;
  district_id: number;
  district_name: string;
  phone?: string;
  aarogya_mithra_contact?: string;
  latitude?: number;
  longitude?: number;
  nabh_accredited: boolean;
  is_demo: boolean;
  distance_km?: number;
  schemes: HospitalScheme[];
  specialties: Specialty[];
  match_reason?: string;
}

export interface VerificationHistoryItem {
  id: number;
  hospital_id: number;
  scheme_id?: number;
  previous_status?: string;
  new_status: string;
  change_reason: string;
  source_url?: string;
  source_document_ref?: string;
  evidence?: string;
  changed_by: string;
  changed_at: string;
}

export interface TreatmentPackage {
  id: number;
  scheme_id: number;
  scheme_code: string;
  package_code: string;
  package_name: string;
  procedure_details?: string;
  max_coverage_inr?: number;
  official_source_url?: string;
}

export interface HospitalDetail extends HospitalSummary {
  email?: string;
  website?: string;
  primary_source_url?: string;
  created_at: string;
  updated_at: string;
  verification_history: VerificationHistoryItem[];
  supported_packages: TreatmentPackage[];
}

export interface PaginatedHospitals {
  total: number;
  page: number;
  page_size: number;
  items: HospitalSummary[];
}

export interface SchemeSummary {
  id: number;
  slug: string;
  code: string;
  name: string;
  full_name: string;
  administering_body: string;
  coverage_limit?: string;
  description: string;
  official_url: string;
  helpline?: string;
  is_active: boolean;
  hospital_count: number;
  verified_hospital_count: number;
}

export interface SchemeDetail extends SchemeSummary {
  eligibility_summary: string;
  benefits_summary: string;
  coverage_details: string;
  exclusions: string;
  required_documents: string[];
  application_process: string[];
  packages: TreatmentPackage[];
}

export interface AISearchResponse {
  query: string;
  language: LanguageCode;
  answer: string;
  ai_mode: "gemini_rag" | "local_rag_fallback";
  quota_notice?: string;
  disclaimer: string;
  extracted_filters: {
    district?: string;
    scheme_code?: string;
    specialty?: string;
    hospital_type?: string;
    intent: string;
  };
  hospitals: HospitalSummary[];
  follow_up_suggestions: string[];
  sources: string[];
}

export interface DataSourceItem {
  id: number;
  name: string;
  scheme_id?: number;
  scheme_name?: string;
  source_type: string;
  source_url: string;
  access_status: string;
  robots_policy?: string;
  notes?: string;
  last_checked_at?: string;
  last_success_at?: string;
  is_active: boolean;
}

export interface IngestionLogItem {
  id: number;
  data_source_id: number;
  data_source_name?: string;
  job_type: string;
  status: string;
  records_fetched: number;
  records_inserted: number;
  records_updated: number;
  duplicates_merged: number;
  outdated_flagged: number;
  error_message?: string;
  started_at: string;
  finished_at?: string;
}

export interface PlatformStats {
  total_hospitals: number;
  real_hospitals: number;
  demo_hospitals: number;
  verified_associations: number;
  pending_associations: number;
  outdated_associations: number;
  conflicting_associations: number;
  total_districts_covered: number;
  total_schemes: number;
  total_specialties: number;
  pending_feedback: number;
  last_ingestion_at?: string;
}

export interface FeedbackItem {
  id: number;
  hospital_id?: number;
  scheme_id?: number;
  feedback_type: string;
  reporter_name: string;
  reporter_email?: string;
  message: string;
  suggested_correction?: Record<string, unknown>;
  status: string;
  admin_notes?: string;
  created_at: string;
  reviewed_at?: string;
}

import {
  AISearchResponse,
  DataSourceItem,
  District,
  FeedbackItem,
  HospitalDetail,
  IngestionLogItem,
  LanguageCode,
  PaginatedHospitals,
  PlatformStats,
  SchemeDetail,
  SchemeSummary,
  Specialty,
  VerificationHistoryItem,
} from "../types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      msg = data.detail || msg;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  return res.json();
}

export const api = {
  getStats: () => request<PlatformStats>("/stats"),
  getDistricts: () => request<District[]>("/districts"),
  getSpecialties: () => request<Specialty[]>("/specialties"),
  getSchemes: () => request<SchemeSummary[]>("/schemes"),
  getSchemeDetail: (slug: string) => request<SchemeDetail>(`/schemes/${encodeURIComponent(slug)}`),
  getHospitals: (params: Record<string, string | number | boolean | undefined>) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "" && v !== false) {
        qs.set(k, String(v));
      }
    });
    return request<PaginatedHospitals>(`/hospitals?${qs.toString()}`);
  },
  getHospitalDetail: (id: number | string) => request<HospitalDetail>(`/hospitals/${id}`),
  compareHospitals: (ids: number[]) => request<HospitalDetail[]>(`/hospitals/compare?ids=${ids.join(",")}`),
  aiSearch: (query: string, language: LanguageCode, limit = 8) =>
    request<AISearchResponse>("/ai/search", {
      method: "POST",
      body: JSON.stringify({ query, language, limit }),
    }),
  getSources: () => request<DataSourceItem[]>("/verification/sources"),
  getIngestionLogs: () => request<IngestionLogItem[]>("/verification/logs"),
  getVerificationHistory: () => request<VerificationHistoryItem[]>("/verification/history"),
  submitFeedback: (payload: {
    hospital_id?: number;
    scheme_id?: number;
    feedback_type: string;
    reporter_name: string;
    reporter_email?: string;
    message: string;
  }) =>
    request<FeedbackItem>("/feedback", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  adminLogin: (email: string, password: string) =>
    request<{ access_token: string; admin: { id: number; email: string; full_name: string; role: string } }>(
      "/admin/login",
      {
        method: "POST",
        body: JSON.stringify({ email, password }),
      }
    ),
  adminOutdated: (token: string) =>
    request<
      Array<{
        id: number;
        hospital_id: number;
        hospital_name: string;
        district: string;
        scheme_code: string;
        verification_status: string;
        official_source_url: string;
        last_verified_at?: string;
        evidence?: string;
      }>
    >("/admin/outdated", {
      headers: { Authorization: `Bearer ${token}` },
    }),
  adminFeedback: (token: string) =>
    request<FeedbackItem[]>("/admin/feedback", {
      headers: { Authorization: `Bearer ${token}` },
    }),
  adminTriggerRefresh: (token: string) =>
    request<{ triggered_by: string; summary: Array<Record<string, unknown>> }>("/admin/refresh", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    }),
  adminVerifyAssociation: (
    token: string,
    id: number,
    payload: { verification_status: string; change_reason: string; evidence?: string }
  ) =>
    request(`/admin/hospital-schemes/${id}/verify`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  adminReviewFeedback: (token: string, id: number, status: string, admin_notes: string) =>
    request(`/admin/feedback/${id}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify({ status, admin_notes }),
    }),
  adminCreateHospital: (
    token: string,
    payload: {
      canonical_name: string;
      hospital_type: string;
      address: string;
      city?: string;
      district_id: number;
      phone?: string;
      nabh_accredited: boolean;
      primary_source_url?: string;
    }
  ) =>
    request<{ id: number; canonical_name: string }>("/admin/hospitals", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  adminLinkHospitalScheme: (
    token: string,
    payload: {
      hospital_id: number;
      scheme_id: number;
      verification_status: string;
      official_source_url: string;
      source_document_ref: string;
      evidence?: string;
    }
  ) =>
    request("/admin/hospital-schemes", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  adminUpdateScheme: (
    token: string,
    schemeId: number,
    payload: { coverage_limit?: string; helpline?: string; is_active?: boolean }
  ) =>
    request(`/admin/schemes/${schemeId}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  adminUpdateDataSource: (
    token: string,
    sourceId: number,
    payload: { is_active?: boolean; notes?: string }
  ) =>
    request(`/admin/data-sources/${sourceId}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
};

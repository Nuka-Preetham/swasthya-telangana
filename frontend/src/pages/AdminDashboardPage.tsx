import React, { useEffect, useState } from "react";
import { Lock, LogOut, RefreshCw, ShieldCheck } from "lucide-react";
import { api } from "../lib/api";
import {
  DataSourceItem,
  District,
  FeedbackItem,
  IngestionLogItem,
  PlatformStats,
  SchemeSummary,
  VerificationHistoryItem,
} from "../types";

export const AdminDashboardPage: React.FC = () => {
  const [token, setToken] = useState<string>(() => localStorage.getItem("st_admin_token") || "");
  const [adminEmail, setAdminEmail] = useState<string>(() => localStorage.getItem("st_admin_email") || "");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState<string | null>(null);
  const [tab, setTab] = useState<"verification" | "hospitals" | "schemes" | "sources">("verification");

  const [stats, setStats] = useState<PlatformStats | null>(null);
  const [flagged, setFlagged] = useState<
    Array<{
      id: number;
      hospital_id: number;
      hospital_name: string;
      district: string;
      scheme_code: string;
      verification_status: string;
      official_source_url: string;
    }>
  >([]);
  const [feedback, setFeedback] = useState<FeedbackItem[]>([]);
  const [districts, setDistricts] = useState<District[]>([]);
  const [schemes, setSchemes] = useState<SchemeSummary[]>([]);
  const [sources, setSources] = useState<DataSourceItem[]>([]);
  const [logs, setLogs] = useState<IngestionLogItem[]>([]);
  const [history, setHistory] = useState<VerificationHistoryItem[]>([]);

  const [refreshing, setRefreshing] = useState(false);
  const [refreshMsg, setRefreshMsg] = useState<string | null>(null);

  // Add hospital form
  const [newName, setNewName] = useState("");
  const [newType, setNewType] = useState("private");
  const [newDistrictId, setNewDistrictId] = useState<number>(0);
  const [newAddress, setNewAddress] = useState("");
  const [newPhone, setNewPhone] = useState("");
  const [addMsg, setAddMsg] = useState<string | null>(null);

  // Link hospital-scheme form
  const [linkHospId, setLinkHospId] = useState("");
  const [linkSchemeId, setLinkSchemeId] = useState<number>(0);
  const [linkStatus, setLinkStatus] = useState("verification_pending");
  const [linkUrl, setLinkUrl] = useState("");
  const [linkRef, setLinkRef] = useState("");
  const [linkMsg, setLinkMsg] = useState<string | null>(null);

  const loadDashboard = async (jwtToken: string) => {
    try {
      const [s, out, fb, dists, schs, srcs, lgs, hist] = await Promise.all([
        api.getStats(),
        api.adminOutdated(jwtToken),
        api.adminFeedback(jwtToken),
        api.getDistricts(),
        api.getSchemes(),
        api.getSources(),
        api.getIngestionLogs(),
        api.getVerificationHistory(),
      ]);
      setStats(s);
      setFlagged(out);
      setFeedback(fb);
      setDistricts(dists);
      setSchemes(schs);
      setSources(srcs);
      setLogs(lgs);
      setHistory(hist);
      if (dists.length > 0 && newDistrictId === 0) setNewDistrictId(dists[0].id);
      if (schs.length > 0 && linkSchemeId === 0) setLinkSchemeId(schs[0].id);
    } catch {
      handleLogout();
    }
  };

  useEffect(() => {
    if (token) {
      loadDashboard(token);
    }
  }, [token]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    try {
      const res = await api.adminLogin(email, password);
      localStorage.setItem("st_admin_token", res.access_token);
      localStorage.setItem("st_admin_email", res.admin.email);
      setToken(res.access_token);
      setAdminEmail(res.admin.email);
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : "Login failed");
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("st_admin_token");
    localStorage.removeItem("st_admin_email");
    setToken("");
    setAdminEmail("");
  };

  const triggerRefresh = async () => {
    setRefreshing(true);
    setRefreshMsg(null);
    try {
      const res = await api.adminTriggerRefresh(token);
      setRefreshMsg(`Refresh completed (${res.summary.length} official sources checked).`);
      await loadDashboard(token);
    } catch (err) {
      setRefreshMsg(err instanceof Error ? err.message : "Refresh failed.");
    } finally {
      setRefreshing(false);
    }
  };

  const verifyRecord = async (id: number, status: string) => {
    await api.adminVerifyAssociation(token, id, {
      verification_status: status,
      change_reason: `Updated by admin (${adminEmail}) via Admin Console`,
    });
    await loadDashboard(token);
  };

  const resolveFeedback = async (id: number, status: string) => {
    await api.adminReviewFeedback(token, id, status, `Reviewed by ${adminEmail}`);
    await loadDashboard(token);
  };

  const handleCreateHospital = async (e: React.FormEvent) => {
    e.preventDefault();
    setAddMsg(null);
    const created = await api.adminCreateHospital(token, {
      canonical_name: newName,
      hospital_type: newType,
      address: newAddress,
      district_id: newDistrictId,
      phone: newPhone || undefined,
      nabh_accredited: false,
    });
    setNewName("");
    setNewAddress("");
    setNewPhone("");
    setAddMsg(`Hospital #${created.id} (${created.canonical_name}) created. Link a scheme below with official proof.`);
    setLinkHospId(String(created.id));
    await loadDashboard(token);
  };

  const handleLinkScheme = async (e: React.FormEvent) => {
    e.preventDefault();
    setLinkMsg(null);
    try {
      await api.adminLinkHospitalScheme(token, {
        hospital_id: Number(linkHospId),
        scheme_id: linkSchemeId,
        verification_status: linkStatus,
        official_source_url: linkUrl,
        source_document_ref: linkRef,
      });
      setLinkMsg("Hospital-scheme association added with audit log.");
      setLinkUrl("");
      setLinkRef("");
      await loadDashboard(token);
    } catch (err) {
      setLinkMsg(err instanceof Error ? err.message : "Could not link hospital and scheme.");
    }
  };

  const toggleSource = async (src: DataSourceItem) => {
    await api.adminUpdateDataSource(token, src.id, { is_active: !src.is_active });
    await loadDashboard(token);
  };

  const toggleSchemeActive = async (sc: SchemeSummary) => {
    await api.adminUpdateScheme(token, sc.id, { is_active: !sc.is_active });
    await loadDashboard(token);
  };

  if (!token) {
    return (
      <div className="mx-auto max-w-md px-4 py-16">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-teal-600 text-white">
            <Lock className="h-5 w-5" />
          </div>
          <h1 className="mt-4 text-2xl font-extrabold text-slate-900 dark:text-white">
            Admin Verification Console
          </h1>
          <p className="mt-1 text-xs text-slate-500">
            Authorized personnel only (RBAC protected). Sign in to manage official records, Agent 1 collection, and citizen corrections.
          </p>

          <form onSubmit={handleLogin} className="mt-6 space-y-4">
            <div>
              <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="admin@swasthyatelangana.local"
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            {authError && <p className="text-xs font-medium text-rose-600">{authError}</p>}
            <button
              type="submit"
              className="w-full rounded-xl bg-teal-600 py-2.5 text-sm font-semibold text-white hover:bg-teal-700"
            >
              Sign In
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-extrabold text-slate-900 dark:text-white">
            <ShieldCheck className="h-6 w-6 text-teal-600" />
            <span>Admin Dashboard</span>
          </h1>
          <p className="text-xs text-slate-500">Signed in as {adminEmail}</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            type="button"
            disabled={refreshing}
            onClick={triggerRefresh}
            className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-4 py-2 text-xs font-semibold text-white hover:bg-teal-700 disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${refreshing ? "animate-spin" : ""}`} />
            <span>{refreshing ? "Collecting Official Portals..." : "Run Agent 1 Data Refresh"}</span>
          </button>
          <button
            type="button"
            onClick={handleLogout}
            className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 dark:border-slate-700 dark:text-slate-200"
          >
            <LogOut className="h-4 w-4" /> Logout
          </button>
        </div>
      </div>

      {refreshMsg && (
        <div className="mt-4 rounded-xl border border-teal-200 bg-teal-50 p-3 text-xs font-semibold text-teal-800 dark:border-teal-900 dark:bg-teal-950/40 dark:text-teal-300">
          {refreshMsg}
        </div>
      )}

      {stats && (
        <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-5">
          <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="text-xl font-extrabold">{stats.real_hospitals}</div>
            <div className="text-xs text-slate-500">Real Hospitals</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="text-xl font-extrabold text-emerald-600">{stats.verified_associations}</div>
            <div className="text-xs text-slate-500">Verified Links</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="text-xl font-extrabold text-amber-600">{stats.pending_associations}</div>
            <div className="text-xs text-slate-500">Pending Review</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="text-xl font-extrabold text-orange-600">{stats.outdated_associations}</div>
            <div className="text-xs text-slate-500">Outdated</div>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="text-xl font-extrabold text-blue-600">{stats.pending_feedback}</div>
            <div className="text-xs text-slate-500">Open Feedback</div>
          </div>
        </div>
      )}

      {/* Admin Tabs */}
      <div className="mt-6 flex flex-wrap gap-2 border-b border-slate-200 pb-3 dark:border-slate-800">
        {[
          { id: "verification", label: "Verification & Feedback" },
          { id: "hospitals", label: "Hospital & Scheme Links" },
          { id: "schemes", label: "Schemes & Audit History" },
          { id: "sources", label: "Data Sources & Ingestion Logs" },
        ].map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id as typeof tab)}
            className={`rounded-xl px-4 py-2 text-xs font-semibold transition ${
              tab === item.id
                ? "bg-teal-600 text-white"
                : "bg-white text-slate-600 hover:bg-slate-100 dark:bg-slate-900 dark:text-slate-300"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {tab === "verification" && (
        <div className="mt-6 grid gap-8 lg:grid-cols-2">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Flagged / Outdated / Pending Records ({flagged.length})
            </h2>
            <div className="mt-4 max-h-96 space-y-3 overflow-y-auto">
              {flagged.length === 0 ? (
                <p className="text-xs text-slate-500">No outdated or pending hospital-scheme records.</p>
              ) : (
                flagged.map((item) => (
                  <div
                    key={item.id}
                    className="rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                  >
                    <div className="font-bold text-slate-900 dark:text-white">
                      {item.hospital_name} ({item.district})
                    </div>
                    <div className="mt-1 text-slate-500">
                      Scheme: <strong>{item.scheme_code}</strong> · Status: <strong>{item.verification_status}</strong>
                    </div>
                    <div className="mt-2 flex gap-2">
                      <button
                        type="button"
                        onClick={() => verifyRecord(item.id, "officially_verified")}
                        className="rounded-lg bg-emerald-600 px-2.5 py-1 text-[11px] font-semibold text-white"
                      >
                        Mark Verified
                      </button>
                      <button
                        type="button"
                        onClick={() => verifyRecord(item.id, "outdated")}
                        className="rounded-lg bg-orange-600 px-2.5 py-1 text-[11px] font-semibold text-white"
                      >
                        Mark Outdated
                      </button>
                      <button
                        type="button"
                        onClick={() => verifyRecord(item.id, "conflicting_information")}
                        className="rounded-lg bg-rose-600 px-2.5 py-1 text-[11px] font-semibold text-white"
                      >
                        Flag Conflict
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Citizen Feedback & Corrections ({feedback.length})
            </h2>
            <div className="mt-4 max-h-96 space-y-3 overflow-y-auto">
              {feedback.length === 0 ? (
                <p className="text-xs text-slate-500">No citizen feedback submitted yet.</p>
              ) : (
                feedback.map((fb) => (
                  <div
                    key={fb.id}
                    className="rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                  >
                    <div className="flex justify-between font-bold text-slate-900 dark:text-white">
                      <span>{fb.reporter_name} ({fb.feedback_type})</span>
                      <span className="uppercase text-teal-600">{fb.status}</span>
                    </div>
                    <p className="mt-1 text-slate-600 dark:text-slate-300">{fb.message}</p>
                    {fb.status === "pending" && (
                      <div className="mt-2 flex gap-2">
                        <button
                          type="button"
                          onClick={() => resolveFeedback(fb.id, "resolved")}
                          className="rounded-lg bg-teal-600 px-2.5 py-1 text-[11px] font-semibold text-white"
                        >
                          Resolve
                        </button>
                        <button
                          type="button"
                          onClick={() => resolveFeedback(fb.id, "rejected")}
                          className="rounded-lg bg-slate-600 px-2.5 py-1 text-[11px] font-semibold text-white"
                        >
                          Dismiss
                        </button>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </section>
        </div>
      )}

      {tab === "hospitals" && (
        <div className="mt-6 space-y-6">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Add Verified Facility Record</h2>
            <form onSubmit={handleCreateHospital} className="mt-4 grid gap-4 sm:grid-cols-3">
              <input
                type="text"
                required
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
                placeholder="Official Hospital Name"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <select
                value={newDistrictId}
                onChange={(e) => setNewDistrictId(Number(e.target.value))}
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              >
                {districts.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
              <select
                value={newType}
                onChange={(e) => setNewType(e.target.value)}
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="private">Private</option>
                <option value="government">Government</option>
                <option value="trust">Trust</option>
                <option value="diagnostic">Diagnostic</option>
              </select>
              <input
                type="text"
                required
                value={newAddress}
                onChange={(e) => setNewAddress(e.target.value)}
                placeholder="Full Address"
                className="sm:col-span-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <input
                type="text"
                value={newPhone}
                onChange={(e) => setNewPhone(e.target.value)}
                placeholder="Phone (optional)"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <button
                type="submit"
                className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700 dark:bg-teal-600"
              >
                Add Hospital
              </button>
            </form>
            {addMsg && <p className="mt-3 text-xs font-medium text-emerald-600">{addMsg}</p>}
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Link Hospital to Healthcare Scheme</h2>
            <form onSubmit={handleLinkScheme} className="mt-4 grid gap-4 sm:grid-cols-3">
              <input
                type="number"
                required
                value={linkHospId}
                onChange={(e) => setLinkHospId(e.target.value)}
                placeholder="Hospital ID (e.g. 1)"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <select
                value={linkSchemeId}
                onChange={(e) => setLinkSchemeId(Number(e.target.value))}
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              >
                {schemes.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} ({s.code})
                  </option>
                ))}
              </select>
              <select
                value={linkStatus}
                onChange={(e) => setLinkStatus(e.target.value)}
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="verification_pending">Verification Pending</option>
                <option value="officially_verified">Officially Verified</option>
                <option value="conflicting_information">Conflicting Information</option>
              </select>
              <input
                type="url"
                required
                value={linkUrl}
                onChange={(e) => setLinkUrl(e.target.value)}
                placeholder="Official Source URL"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <input
                type="text"
                required
                value={linkRef}
                onChange={(e) => setLinkRef(e.target.value)}
                placeholder="Source Document Reference"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
              <button
                type="submit"
                className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700"
              >
                Link Scheme
              </button>
            </form>
            {linkMsg && <p className="mt-3 text-xs font-medium text-teal-600">{linkMsg}</p>}
          </section>
        </div>
      )}

      {tab === "schemes" && (
        <div className="mt-6 grid gap-8 lg:grid-cols-2">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Scheme Management</h2>
            <div className="mt-4 space-y-3">
              {schemes.map((sc) => (
                <div
                  key={sc.id}
                  className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                >
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">
                      {sc.name} ({sc.code})
                    </div>
                    <div className="text-slate-500">
                      Helpline: {sc.helpline || "N/A"} · Hospitals: {sc.hospital_count}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleSchemeActive(sc)}
                    className={`rounded-lg px-3 py-1.5 font-semibold text-white ${
                      sc.is_active ? "bg-emerald-600" : "bg-slate-500"
                    }`}
                  >
                    {sc.is_active ? "Active" : "Paused"}
                  </button>
                </div>
              ))}
            </div>
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Recent Verification Audit History ({history.length})
            </h2>
            <div className="mt-4 max-h-96 space-y-3 overflow-y-auto">
              {history.map((h) => (
                <div key={h.id} className="border-l-2 border-teal-500 pl-3 text-xs">
                  <div className="font-semibold text-slate-900 dark:text-white">
                    Hospital #{h.hospital_id}: {h.previous_status || "new"} → {h.new_status}
                  </div>
                  <div className="text-slate-600 dark:text-slate-400">{h.change_reason}</div>
                  <div className="text-[11px] text-slate-400">
                    {h.changed_by} · {new Date(h.changed_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {tab === "sources" && (
        <div className="mt-6 space-y-6">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Official Data Sources</h2>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              {sources.map((src) => (
                <div
                  key={src.id}
                  className="flex items-start justify-between gap-3 rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                >
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">{src.name}</div>
                    <div className="mt-0.5 text-slate-500">
                      Status: {src.access_status} · Type: {src.source_type}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleSource(src)}
                    className={`shrink-0 rounded-lg px-2.5 py-1 font-semibold text-white ${
                      src.is_active ? "bg-teal-600" : "bg-slate-500"
                    }`}
                  >
                    {src.is_active ? "Enabled" : "Disabled"}
                  </button>
                </div>
              ))}
            </div>
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Recent Data Ingestion Logs</h2>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-800">
                    <th className="py-2 pr-3">Source</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2 pr-3">Fetched</th>
                    <th className="py-2 pr-3">Inserted</th>
                    <th className="py-2 pr-3">Merged</th>
                    <th className="py-2">Notes / Error</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {logs.map((lg) => (
                    <tr key={lg.id}>
                      <td className="py-2 pr-3 font-semibold">{lg.data_source_name}</td>
                      <td className="py-2 pr-3">{lg.status}</td>
                      <td className="py-2 pr-3">{lg.records_fetched}</td>
                      <td className="py-2 pr-3">{lg.records_inserted}</td>
                      <td className="py-2 pr-3">{lg.duplicates_merged}</td>
                      <td className="py-2 text-slate-500">{lg.error_message || "OK"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}
    </div>
  );
};

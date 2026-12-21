import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Award,
  Building2,
  ExternalLink,
  History,
  MapPin,
  Navigation,
  Phone,
  Scale,
  ShieldAlert,
  Stethoscope,
  UserCheck,
} from "lucide-react";
import { api } from "../lib/api";
import { HospitalDetail } from "../types";
import { VerificationBadge } from "../components/VerificationBadge";
import { TelanganaMap } from "../components/TelanganaMap";

export const HospitalDetailsPage: React.FC<{
  compareList?: HospitalDetail[] | any[];
  onToggleCompare?: (h: any) => void;
}> = ({ compareList = [], onToggleCompare }) => {
  const { id } = useParams();
  const [hospital, setHospital] = useState<HospitalDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [reportName, setReportName] = useState("");
  const [reportMsg, setReportMsg] = useState("");
  const [reportSuccess, setReportSuccess] = useState(false);
  const [reportError, setReportError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    api
      .getHospitalDetail(id)
      .then(setHospital)
      .catch(() => setHospital(null))
      .finally(() => setLoading(false));
  }, [id]);

  const submitCorrection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!hospital || !reportName.trim() || !reportMsg.trim()) return;
    setReportError(null);
    setReportSuccess(false);
    try {
      await api.submitFeedback({
        hospital_id: hospital.id,
        feedback_type: "correction",
        reporter_name: reportName,
        message: reportMsg,
      });
      setReportSuccess(true);
      setReportMsg("");
    } catch (err) {
      setReportError(err instanceof Error ? err.message : "Failed to submit correction.");
    }
  };

  if (loading) {
    return <div className="mx-auto max-w-5xl px-4 py-16 text-center text-sm">Loading hospital profile...</div>;
  }

  if (!hospital) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Hospital not found</h1>
        <Link to="/hospitals" className="mt-4 inline-block text-sm font-semibold text-teal-600">
          ← Back to Explore Hospitals
        </Link>
      </div>
    );
  }

  const directionsUrl =
    hospital.latitude && hospital.longitude
      ? `https://www.google.com/maps/dir/?api=1&destination=${hospital.latitude},${hospital.longitude}`
      : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
          `${hospital.canonical_name}, ${hospital.district_name}, Telangana`
        )}`;

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <Link to="/hospitals" className="inline-flex items-center gap-1.5 text-sm font-semibold text-teal-600 hover:underline">
        <ArrowLeft className="h-4 w-4" /> Back to Directory
      </Link>

      {/* Header Card */}
      <div className="mt-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2.5 py-1 text-xs font-bold uppercase text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                <Building2 className="h-3.5 w-3.5" />
                {hospital.hospital_type}
              </span>
              {hospital.nabh_accredited && (
                <span className="inline-flex items-center gap-1 rounded-md bg-blue-50 px-2.5 py-1 text-xs font-bold text-blue-700 dark:bg-blue-950/60 dark:text-blue-300">
                  <Award className="h-3.5 w-3.5" /> NABH Accredited
                </span>
              )}
              {hospital.is_demo && (
                <span className="rounded-md bg-amber-100 px-2.5 py-1 text-xs font-bold text-amber-800">
                  Demonstration Record
                </span>
              )}
            </div>
            <h1 className="mt-3 text-2xl font-extrabold text-slate-900 sm:text-3xl dark:text-white">
              {hospital.canonical_name}
            </h1>
            <p className="mt-2 flex items-start gap-2 text-sm text-slate-600 dark:text-slate-300">
              <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
              <span>
                {hospital.address} · {hospital.city ? `${hospital.city}, ` : ""}
                <strong>{hospital.district_name} District</strong>, Telangana
              </span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {onToggleCompare && (
              <button
                type="button"
                onClick={() => onToggleCompare(hospital)}
                className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-semibold transition ${
                  compareList.some((c) => c.id === hospital.id)
                    ? "border-teal-600 bg-teal-600 text-white"
                    : "border-slate-200 text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-200"
                }`}
              >
                <Scale className="h-4 w-4" />
                <span>{compareList.some((c) => c.id === hospital.id) ? "Added to Compare" : "Compare"}</span>
              </button>
            )}
            <a
              href={directionsUrl}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-teal-700"
            >
              <Navigation className="h-4 w-4" />
              <span>Get Directions</span>
            </a>
          </div>
        </div>

        <div className="mt-5 grid gap-4 border-t border-slate-100 pt-4 text-sm sm:grid-cols-3 dark:border-slate-800">
          <div className="flex items-center gap-2 text-slate-700 dark:text-slate-300">
            <Phone className="h-4 w-4 text-teal-600" />
            <span>{hospital.phone || "Contact number not listed in official source"}</span>
          </div>
          <div className="flex items-center gap-2 text-slate-700 dark:text-slate-300">
            <UserCheck className="h-4 w-4 text-teal-600" />
            <span>Aarogya Mithra: {hospital.aarogya_mithra_contact || "Verify at hospital helpdesk"}</span>
          </div>
          {hospital.primary_source_url && (
            <a
              href={hospital.primary_source_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 font-semibold text-teal-600 hover:underline"
            >
              <ExternalLink className="h-4 w-4" />
              <span>Primary Official Reference</span>
            </a>
          )}
        </div>
      </div>

      <div className="mt-8 grid gap-8 lg:grid-cols-3">
        {/* Left 2 Cols: Accepted Schemes + Verification Evidence + Specialties + Packages */}
        <div className="space-y-6 lg:col-span-2">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Accepted Government Schemes & Verification Evidence
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Each scheme association is verified independently. Empanelment does not guarantee every procedure is covered.
            </p>

            <div className="mt-4 space-y-4">
              {hospital.schemes.map((hs) => (
                <div
                  key={hs.id}
                  className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 dark:border-slate-800 dark:bg-slate-950/60"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <Link
                      to={`/schemes/${hs.scheme_slug}`}
                      className="text-base font-bold text-slate-900 hover:text-teal-600 dark:text-white"
                    >
                      {hs.scheme_name} ({hs.scheme_code})
                    </Link>
                    <VerificationBadge status={hs.verification_status} size="md" />
                  </div>
                  {hs.evidence && (
                    <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">
                      <strong>Evidence:</strong> {hs.evidence}
                    </p>
                  )}
                  <div className="mt-2 flex flex-wrap items-center gap-4 text-[11px] text-slate-500">
                    <span>Source Doc: {hs.source_document_ref}</span>
                    <span>Retrieved: {new Date(hs.retrieved_at).toLocaleDateString()}</span>
                    {hs.last_verified_at && (
                      <span>Last Verified: {new Date(hs.last_verified_at).toLocaleDateString()}</span>
                    )}
                    <a
                      href={hs.official_source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-semibold text-teal-600 hover:underline"
                    >
                      Official URL <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* Specialties */}
          <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
              <Stethoscope className="h-5 w-5 text-teal-600" />
              <span>Documented Clinical Specialties ({hospital.specialties.length})</span>
            </h2>
            {hospital.specialties.length === 0 ? (
              <p className="mt-2 text-sm text-slate-500">
                Specialty breakdown not published in the official directory snapshot for this facility.
              </p>
            ) : (
              <div className="mt-4 flex flex-wrap gap-2">
                {hospital.specialties.map((sp) => (
                  <span
                    key={sp.id}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                  >
                    {sp.name}
                  </span>
                ))}
              </div>
            )}
          </section>

          {/* Treatment Packages */}
          {hospital.supported_packages.length > 0 && (
            <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
              <h2 className="text-lg font-bold text-slate-900 dark:text-white">
                Officially Documented Scheme Packages (Reference)
              </h2>
              <div className="mt-3 divide-y divide-slate-100 dark:divide-slate-800">
                {hospital.supported_packages.map((pkg) => (
                  <div key={pkg.id} className="py-3 text-sm">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-slate-900 dark:text-white">
                        {pkg.package_name}
                      </span>
                      <span className="rounded bg-teal-50 px-2 py-0.5 text-xs font-bold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
                        {pkg.scheme_code} · {pkg.package_code}
                      </span>
                    </div>
                    {pkg.procedure_details && (
                      <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{pkg.procedure_details}</p>
                    )}
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Verification Audit History */}
          {hospital.verification_history.length > 0 && (
            <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
              <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
                <History className="h-5 w-5 text-teal-600" />
                <span>Verification Audit History</span>
              </h2>
              <div className="mt-4 space-y-3">
                {hospital.verification_history.map((vh) => (
                  <div key={vh.id} className="border-l-2 border-teal-500 pl-3 text-xs">
                    <div className="font-semibold text-slate-900 dark:text-white">
                      {vh.previous_status ? `${vh.previous_status} → ` : ""}
                      {vh.new_status}
                    </div>
                    <div className="text-slate-600 dark:text-slate-400">{vh.change_reason}</div>
                    <div className="text-[11px] text-slate-400">
                      By {vh.changed_by} on {new Date(vh.changed_at).toLocaleString()}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Right Col: Map + Report Correction */}
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <h3 className="mb-3 text-sm font-bold text-slate-900 dark:text-white">Location Map</h3>
            {hospital.latitude && hospital.longitude ? (
              <TelanganaMap
                hospitals={[hospital]}
                center={[hospital.latitude, hospital.longitude]}
                zoom={14}
                heightClass="h-64"
              />
            ) : (
              <div className="flex h-48 items-center justify-center rounded-xl bg-slate-100 p-4 text-center text-xs text-slate-500 dark:bg-slate-800">
                Exact GPS coordinates were not published in the official source. Use "Get Directions" to search by hospital name.
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
            <h3 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
              <ShieldAlert className="h-4 w-4 text-amber-500" />
              <span>Report Outdated or Incorrect Info</span>
            </h3>
            <form onSubmit={submitCorrection} className="mt-3 space-y-3">
              <input
                type="text"
                required
                value={reportName}
                onChange={(e) => setReportName(e.target.value)}
                placeholder="Your name"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
              <textarea
                required
                rows={3}
                value={reportMsg}
                onChange={(e) => setReportMsg(e.target.value)}
                placeholder="Describe any phone number, address, or scheme status change..."
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
              <button
                type="submit"
                className="w-full rounded-xl bg-slate-900 py-2 text-xs font-semibold text-white hover:bg-teal-700 dark:bg-teal-600"
              >
                Submit Correction for Verification
              </button>
              {reportError && <p className="text-xs font-medium text-rose-600">{reportError}</p>}
              {reportSuccess && (
                <p className="text-xs font-medium text-emerald-600">
                  Thank you! Your report has been queued for admin verification.
                </p>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

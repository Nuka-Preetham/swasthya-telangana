import React from "react";
import { Link } from "react-router-dom";
import {
  Award,
  Building2,
  ExternalLink,
  MapPin,
  Navigation,
  Phone,
  Scale,
  Stethoscope,
} from "lucide-react";
import { HospitalSummary } from "../types";
import { VerificationBadge } from "./VerificationBadge";
import { useLanguage } from "../i18n/LanguageContext";

export const HospitalCard: React.FC<{
  hospital: HospitalSummary;
  onToggleCompare?: (hospital: HospitalSummary) => void;
  isCompared?: boolean;
}> = ({ hospital, onToggleCompare, isCompared = false }) => {
  const { t } = useLanguage();
  const directionsUrl =
    hospital.latitude && hospital.longitude
      ? `https://www.google.com/maps/dir/?api=1&destination=${hospital.latitude},${hospital.longitude}`
      : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
          `${hospital.canonical_name}, ${hospital.district_name}, Telangana`
        )}`;

  return (
    <article className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-teal-300 hover:shadow-md dark:border-slate-800 dark:bg-slate-900 dark:hover:border-teal-700">
      <div>
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1 rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-slate-700 dark:bg-slate-800 dark:text-slate-300">
              <Building2 className="h-3 w-3" />
              {hospital.hospital_type}
            </span>
            {hospital.nabh_accredited && (
              <span className="inline-flex items-center gap-1 rounded-md bg-blue-50 px-2 py-0.5 text-[11px] font-semibold text-blue-700 dark:bg-blue-950/60 dark:text-blue-300">
                <Award className="h-3 w-3" />
                NABH
              </span>
            )}
            {hospital.distance_km !== undefined && hospital.distance_km !== null && (
              <span className="rounded-md bg-teal-50 px-2 py-0.5 text-[11px] font-semibold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
                {hospital.distance_km} km away
              </span>
            )}
          </div>
          {onToggleCompare && (
            <button
              type="button"
              onClick={() => onToggleCompare(hospital)}
              className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
                isCompared
                  ? "border-teal-600 bg-teal-600 text-white"
                  : "border-slate-200 text-slate-600 hover:border-teal-400 hover:text-teal-700 dark:border-slate-700 dark:text-slate-300"
              }`}
            >
              <Scale className="h-3.5 w-3.5" />
              <span>{isCompared ? "Added" : t("compareBtn")}</span>
            </button>
          )}
        </div>

        <Link to={`/hospitals/${hospital.id}`} className="mt-3 block group">
          <h3 className="text-lg font-bold text-slate-900 group-hover:text-teal-600 dark:text-white dark:group-hover:text-teal-400">
            {hospital.canonical_name}
          </h3>
        </Link>

        <div className="mt-1.5 flex items-start gap-1.5 text-sm text-slate-600 dark:text-slate-400">
          <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-teal-600 dark:text-teal-400" />
          <span>
            {hospital.address} · <strong className="text-slate-800 dark:text-slate-200">{hospital.district_name}</strong>
          </span>
        </div>

        {hospital.match_reason && (
          <p className="mt-2 rounded-lg bg-teal-50/70 px-2.5 py-1.5 text-xs font-medium text-teal-800 dark:bg-teal-950/40 dark:text-teal-300">
            Match: {hospital.match_reason}
          </p>
        )}

        {/* Accepted Schemes & Verification Badges */}
        <div className="mt-3 flex flex-wrap gap-1.5">
          {hospital.schemes.map((hs) => (
            <VerificationBadge
              key={hs.id}
              status={hs.verification_status}
              prefix={hs.scheme_name}
            />
          ))}
        </div>

        {/* Specialties */}
        {hospital.specialties.length > 0 && (
          <div className="mt-3 flex items-start gap-1.5 text-xs text-slate-600 dark:text-slate-400">
            <Stethoscope className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-400" />
            <span className="line-clamp-2">
              {hospital.specialties.slice(0, 5).map((s) => s.name).join(" · ")}
              {hospital.specialties.length > 5 ? ` +${hospital.specialties.length - 5} more` : ""}
            </span>
          </div>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 dark:border-slate-800">
        <div className="flex items-center gap-3 text-xs text-slate-600 dark:text-slate-400">
          {hospital.phone && (
            <a href={`tel:${hospital.phone.split(",")[0].trim()}`} className="inline-flex items-center gap-1 hover:text-teal-600">
              <Phone className="h-3.5 w-3.5 text-teal-600" />
              <span>{hospital.phone.split(",")[0].trim()}</span>
            </a>
          )}
          {hospital.schemes[0]?.official_source_url && (
            <a
              href={hospital.schemes[0].official_source_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 hover:text-teal-600"
            >
              <ExternalLink className="h-3 w-3" />
              <span>Official Source</span>
            </a>
          )}
        </div>

        <div className="flex items-center gap-2">
          <a
            href={directionsUrl}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <Navigation className="h-3.5 w-3.5" />
            <span>{t("directionsBtn")}</span>
          </a>
          <Link
            to={`/hospitals/${hospital.id}`}
            className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-teal-700 dark:bg-teal-600 dark:hover:bg-teal-500"
          >
            {t("viewProfileBtn")}
          </Link>
        </div>
      </div>
    </article>
  );
};

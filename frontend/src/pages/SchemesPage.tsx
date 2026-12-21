import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, ExternalLink, PhoneCall, ShieldCheck } from "lucide-react";
import { api } from "../lib/api";
import { SchemeSummary } from "../types";

export const SchemesPage: React.FC = () => {
  const [schemes, setSchemes] = useState<SchemeSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getSchemes()
      .then(setSchemes)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="max-w-3xl">
        <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
          Government Healthcare Schemes in Telangana
        </h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Plain-language guide to eligibility, benefits, coverage caps, required documents, and empanelled hospital networks across Telangana.
        </p>
      </div>

      {loading ? (
        <div className="mt-8 grid gap-6 md:grid-cols-2">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-52 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
          ))}
        </div>
      ) : (
        <div className="mt-8 grid gap-6 md:grid-cols-2">
          {schemes.map((s) => (
            <div
              key={s.id}
              className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
            >
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="rounded-lg bg-teal-50 px-3 py-1 text-xs font-bold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
                    {s.code}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 dark:text-emerald-400">
                    <ShieldCheck className="h-4 w-4" />
                    {s.verified_hospital_count > 0
                      ? `${s.verified_hospital_count} verified hospitals`
                      : "Official guidelines"}
                  </span>
                </div>
                <h2 className="mt-3 text-xl font-extrabold text-slate-900 dark:text-white">
                  {s.full_name}
                </h2>
                <p className="mt-1 text-xs font-medium text-slate-500">{s.administering_body}</p>
                <p className="mt-3 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
                  {s.description}
                </p>
                {s.coverage_limit && (
                  <div className="mt-3 rounded-xl bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-800 dark:bg-slate-800 dark:text-slate-200">
                    Coverage Limit: {s.coverage_limit}
                  </div>
                )}
              </div>

              <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4 dark:border-slate-800">
                <div className="flex items-center gap-3 text-xs text-slate-600 dark:text-slate-400">
                  {s.helpline && (
                    <span className="inline-flex items-center gap-1">
                      <PhoneCall className="h-3.5 w-3.5 text-teal-600" />
                      {s.helpline}
                    </span>
                  )}
                  <a
                    href={s.official_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-teal-600 hover:underline"
                  >
                    Portal <ExternalLink className="h-3 w-3" />
                  </a>
                </div>
                <div className="flex items-center gap-2">
                  <Link
                    to={`/hospitals?scheme=${encodeURIComponent(s.code)}`}
                    className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-200"
                  >
                    Hospitals
                  </Link>
                  <Link
                    to={`/schemes/${s.slug}`}
                    className="inline-flex items-center gap-1 rounded-xl bg-teal-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-teal-700"
                  >
                    <span>Full Details</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

import React, { useEffect, useState } from "react";
import { Activity, Database, ExternalLink, ShieldCheck } from "lucide-react";
import { api } from "../lib/api";
import { DataSourceItem, IngestionLogItem } from "../types";
import { VerificationBadge } from "../components/VerificationBadge";

export const VerificationCentrePage: React.FC = () => {
  const [sources, setSources] = useState<DataSourceItem[]>([]);
  const [logs, setLogs] = useState<IngestionLogItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getSources(), api.getIngestionLogs()])
      .then(([s, l]) => {
        setSources(s);
        setLogs(l);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="max-w-3xl">
        <div className="inline-flex items-center gap-2 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
          <ShieldCheck className="h-4 w-4" />
          <span>Data Provenance & Verification Engine</span>
        </div>
        <h1 className="mt-3 text-3xl font-extrabold text-slate-900 dark:text-white">
          Data Source & Verification Centre
        </h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Every hospital-scheme association tracks its official source URL, document reference, retrieval timestamp, and verification state. We never fabricate records or bypass CAPTCHA/access controls.
        </p>
      </div>

      {/* Status Legend */}
      <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-sm font-bold text-slate-900 dark:text-white">Verification Status Definitions</h2>
        <div className="mt-3 flex flex-wrap gap-2">
          <VerificationBadge status="officially_verified" size="md" />
          <VerificationBadge status="verification_pending" size="md" />
          <VerificationBadge status="outdated" size="md" />
          <VerificationBadge status="conflicting_information" size="md" />
          <VerificationBadge status="information_unavailable" size="md" />
        </div>
      </div>

      {/* Official Sources */}
      <section className="mt-8">
        <h2 className="flex items-center gap-2 text-xl font-bold text-slate-900 dark:text-white">
          <Database className="h-5 w-5 text-teal-600" />
          <span>Official Government Data Sources</span>
        </h2>

        {loading ? (
          <div className="mt-4 h-32 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
        ) : (
          <div className="mt-4 grid gap-4 md:grid-cols-2">
            {sources.map((src) => (
              <div
                key={src.id}
                className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="font-bold text-slate-900 dark:text-white">{src.name}</h3>
                    <div className="mt-0.5 text-xs text-slate-500">
                      {src.scheme_name || "General"} · Format: {src.source_type}
                    </div>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold uppercase ${
                      src.access_status === "accessible"
                        ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300"
                        : src.access_status === "captcha_gated"
                        ? "bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300"
                        : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                    }`}
                  >
                    {src.access_status.replace("_", " ")}
                  </span>
                </div>
                {src.notes && (
                  <p className="mt-2.5 text-xs leading-relaxed text-slate-600 dark:text-slate-300">{src.notes}</p>
                )}
                <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-[11px] text-slate-500 dark:border-slate-800">
                  <span>
                    Last Success:{" "}
                    {src.last_success_at ? new Date(src.last_success_at).toLocaleString() : "Not yet ingested"}
                  </span>
                  <a
                    href={src.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-semibold text-teal-600 hover:underline"
                  >
                    Official Endpoint <ExternalLink className="h-3 w-3" />
                  </a>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Ingestion Logs */}
      <section className="mt-10">
        <h2 className="flex items-center gap-2 text-xl font-bold text-slate-900 dark:text-white">
          <Activity className="h-5 w-5 text-teal-600" />
          <span>Autonomous Collection & Refresh Logs (Agent 1)</span>
        </h2>

        <div className="mt-4 overflow-x-auto rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
          <table className="w-full min-w-[680px] text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-500 dark:border-slate-800 dark:bg-slate-950/60">
                <th className="p-3">Source</th>
                <th className="p-3">Status</th>
                <th className="p-3">Fetched</th>
                <th className="p-3">Inserted</th>
                <th className="p-3">Merged</th>
                <th className="p-3">Outdated Flagged</th>
                <th className="p-3">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {logs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="p-6 text-center text-slate-500">
                    No ingestion runs recorded yet.
                  </td>
                </tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.id}>
                    <td className="p-3 font-semibold text-slate-900 dark:text-white">
                      {log.data_source_name || `Source #${log.data_source_id}`}
                    </td>
                    <td className="p-3">
                      <span
                        className={`rounded px-2 py-0.5 font-semibold ${
                          log.status === "success"
                            ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300"
                            : "bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300"
                        }`}
                      >
                        {log.status}
                      </span>
                    </td>
                    <td className="p-3">{log.records_fetched}</td>
                    <td className="p-3">{log.records_inserted}</td>
                    <td className="p-3">{log.duplicates_merged}</td>
                    <td className="p-3">{log.outdated_flagged}</td>
                    <td className="p-3 text-slate-500">{new Date(log.started_at).toLocaleString()}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};

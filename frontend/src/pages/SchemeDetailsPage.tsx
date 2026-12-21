import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ExternalLink,
  FileText,
  ListChecks,
  PhoneCall,
} from "lucide-react";
import { api } from "../lib/api";
import { SchemeDetail } from "../types";

export const SchemeDetailsPage: React.FC = () => {
  const { slug } = useParams();
  const [scheme, setScheme] = useState<SchemeDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    api
      .getSchemeDetail(slug)
      .then(setScheme)
      .catch(() => setScheme(null))
      .finally(() => setLoading(false));
  }, [slug]);

  if (loading) {
    return <div className="mx-auto max-w-5xl px-4 py-16 text-center text-sm">Loading scheme guide...</div>;
  }

  if (!scheme) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Scheme not found</h1>
        <Link to="/schemes" className="mt-4 inline-block text-sm font-semibold text-teal-600">
          ← Back to Government Schemes
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link to="/schemes" className="inline-flex items-center gap-1.5 text-sm font-semibold text-teal-600 hover:underline">
        <ArrowLeft className="h-4 w-4" /> All Schemes
      </Link>

      <div className="mt-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="rounded-lg bg-teal-50 px-3 py-1 text-xs font-bold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
              {scheme.code}
            </span>
            <h1 className="mt-3 text-2xl font-extrabold text-slate-900 sm:text-3xl dark:text-white">
              {scheme.full_name}
            </h1>
            <p className="mt-1 text-sm font-medium text-slate-500">{scheme.administering_body}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Link
              to={`/hospitals?scheme=${encodeURIComponent(scheme.code)}`}
              className="rounded-xl bg-teal-600 px-4 py-2.5 text-xs font-semibold text-white hover:bg-teal-700"
            >
              Find Empanelled Hospitals ({scheme.hospital_count})
            </Link>
            <a
              href={scheme.official_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-200"
            >
              Official Portal <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        </div>

        <p className="mt-4 text-sm leading-relaxed text-slate-700 dark:text-slate-300">
          {scheme.description}
        </p>

        <div className="mt-5 grid gap-4 sm:grid-cols-2">
          <div className="rounded-xl bg-teal-50/70 p-4 dark:bg-teal-950/30">
            <div className="text-xs font-bold uppercase tracking-wider text-teal-800 dark:text-teal-300">
              Coverage Limit
            </div>
            <div className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">
              {scheme.coverage_limit || "As per approved scheme package rates"}
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800/60">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
              Official Helpline
            </div>
            <div className="mt-1 flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
              <PhoneCall className="h-4 w-4 text-teal-600" />
              <span>{scheme.helpline || "104"}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Important Policy Distinction */}
      <div className="mt-6 flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-xs leading-relaxed text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
        <div>
          <strong>Eligibility vs. Procedure Coverage:</strong> Holding an eligible card or visiting an empanelled hospital does not automatically guarantee cashless coverage for every medical procedure. Pre-authorization approval for the specific clinical package is mandatory except in documented life-saving emergencies.
        </div>
      </div>

      <div className="mt-6 grid gap-6 md:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
            <CheckCircle2 className="h-5 w-5 text-emerald-600" />
            <span>Eligibility & Benefits</span>
          </h2>
          <div className="mt-3 space-y-3 text-sm text-slate-600 dark:text-slate-300">
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white">Who is Eligible?</h3>
              <p className="mt-1">{scheme.eligibility_summary}</p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white">Key Benefits</h3>
              <p className="mt-1">{scheme.benefits_summary}</p>
            </div>
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-lg font-bold text-slate-900 dark:text-white">
            Coverage Scope & Exclusions
          </h2>
          <div className="mt-3 space-y-3 text-sm text-slate-600 dark:text-slate-300">
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white">What is Covered</h3>
              <p className="mt-1">{scheme.coverage_details}</p>
            </div>
            <div>
              <h3 className="font-semibold text-rose-700 dark:text-rose-400">Common Exclusions</h3>
              <p className="mt-1">{scheme.exclusions}</p>
            </div>
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
            <FileText className="h-5 w-5 text-teal-600" />
            <span>Required Documents</span>
          </h2>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-600 dark:text-slate-300">
            {scheme.required_documents.map((doc) => (
              <li key={doc}>{doc}</li>
            ))}
          </ul>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
            <ListChecks className="h-5 w-5 text-teal-600" />
            <span>How to Avail Treatment</span>
          </h2>
          <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-600 dark:text-slate-300">
            {scheme.application_process.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </section>
      </div>

      {scheme.packages.length > 0 && (
        <section className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-lg font-bold text-slate-900 dark:text-white">
            Sample Documented Treatment Packages
          </h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800">
                  <th className="py-2 pr-4">Code</th>
                  <th className="py-2 pr-4">Package Name</th>
                  <th className="py-2 pr-4">Details</th>
                  <th className="py-2">Indicative Cap (INR)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {scheme.packages.map((p) => (
                  <tr key={p.id}>
                    <td className="py-3 pr-4 font-mono text-xs font-semibold text-teal-700 dark:text-teal-400">
                      {p.package_code}
                    </td>
                    <td className="py-3 pr-4 font-semibold text-slate-900 dark:text-white">{p.package_name}</td>
                    <td className="py-3 pr-4 text-xs text-slate-600 dark:text-slate-400">{p.procedure_details}</td>
                    <td className="py-3 font-semibold">
                      {p.max_coverage_inr ? `₹${p.max_coverage_inr.toLocaleString("en-IN")}` : "Per tariff"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
};

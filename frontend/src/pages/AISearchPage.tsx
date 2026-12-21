import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { AlertCircle, Bot, ExternalLink, Info, Sparkles } from "lucide-react";
import { api } from "../lib/api";
import { AISearchResponse, HospitalSummary } from "../types";
import { SearchBar } from "../components/SearchBar";
import { HospitalCard } from "../components/HospitalCard";
import { useLanguage } from "../i18n/LanguageContext";

export const AISearchPage: React.FC<{
  compareList: HospitalSummary[];
  onToggleCompare: (h: HospitalSummary) => void;
}> = ({ compareList, onToggleCompare }) => {
  const { language } = useLanguage();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQuery = searchParams.get("q") || "";

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AISearchResponse | null>(null);

  const runSearch = async (query: string) => {
    setLoading(true);
    setError(null);
    setSearchParams({ q: query });
    try {
      const res = await api.aiSearch(query, language, 9);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run AI search.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialQuery) {
      runSearch(initialQuery);
    }
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mx-auto max-w-3xl text-center">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
          <Sparkles className="h-3.5 w-3.5" />
          <span>Agent 2 · Grounded RAG Healthcare Discovery (EN / తెలుగు / हिन्दी)</span>
        </div>
        <h1 className="mt-3 text-3xl font-extrabold text-slate-900 dark:text-white">
          AI Hospital Discovery Assistant
        </h1>
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Ask in plain language about districts, schemes, or specialties. Every result is retrieved strictly from verified PostgreSQL records.
        </p>

        <div className="mt-6">
          <SearchBar initialValue={initialQuery} onSearch={runSearch} loading={loading} />
        </div>
      </div>

      {error && (
        <div className="mx-auto mt-8 max-w-3xl rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">
          <AlertCircle className="mr-2 inline h-4 w-4" />
          {error}
        </div>
      )}

      {result && (
        <div className="mt-10 space-y-8">
          {/* AI Answer Panel */}
          <div className="rounded-2xl border border-teal-200 bg-white p-6 shadow-sm dark:border-teal-900 dark:bg-slate-900">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
              <div className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
                <Bot className="h-5 w-5 text-teal-600" />
                <span>Assistant Response</span>
              </div>
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                Mode: {result.ai_mode === "gemini_rag" ? "Gemini Flash RAG" : "Local Verified RAG"}
              </span>
            </div>

            {result.quota_notice && (
              <div className="mt-3 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-300">
                <Info className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{result.quota_notice}</span>
              </div>
            )}

            <p className="mt-4 whitespace-pre-line text-sm leading-relaxed text-slate-800 sm:text-base dark:text-slate-200">
              {result.answer}
            </p>

            {/* Extracted Filters */}
            <div className="mt-4 flex flex-wrap gap-2 text-xs">
              {result.extracted_filters.district && (
                <span className="rounded-md bg-teal-50 px-2.5 py-1 font-semibold text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
                  District: {result.extracted_filters.district}
                </span>
              )}
              {result.extracted_filters.scheme_code && (
                <span className="rounded-md bg-blue-50 px-2.5 py-1 font-semibold text-blue-800 dark:bg-blue-950/60 dark:text-blue-300">
                  Scheme: {result.extracted_filters.scheme_code}
                </span>
              )}
              {result.extracted_filters.specialty && (
                <span className="rounded-md bg-purple-50 px-2.5 py-1 font-semibold text-purple-800 dark:bg-purple-950/60 dark:text-purple-300">
                  Specialty: {result.extracted_filters.specialty}
                </span>
              )}
              {result.extracted_filters.hospital_type && (
                <span className="rounded-md bg-slate-100 px-2.5 py-1 font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                  Type: {result.extracted_filters.hospital_type}
                </span>
              )}
            </div>

            {/* Disclaimer */}
            <p className="mt-4 rounded-xl bg-slate-50 p-3 text-xs text-slate-600 dark:bg-slate-800/60 dark:text-slate-400">
              {result.disclaimer}
            </p>

            {/* Official Sources Cited */}
            {result.sources.length > 0 && (
              <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                <span className="font-semibold">Official Sources:</span>
                {result.sources.map((src) => (
                  <a
                    key={src}
                    href={src}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-teal-600 hover:underline dark:text-teal-400"
                  >
                    <ExternalLink className="h-3 w-3" />
                    <span className="max-w-xs truncate">{src}</span>
                  </a>
                ))}
              </div>
            )}
          </div>

          {/* Matching Hospital Cards */}
          <div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">
              Matching Hospitals ({result.hospitals.length})
            </h2>
            {result.hospitals.length === 0 ? (
              <div className="mt-4 rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
                No verified records matched those exact criteria. Try broadening your district or scheme query.
              </div>
            ) : (
              <div className="mt-4 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
                {result.hospitals.map((h) => (
                  <HospitalCard
                    key={h.id}
                    hospital={h}
                    onToggleCompare={onToggleCompare}
                    isCompared={compareList.some((c) => c.id === h.id)}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Follow-up Suggestions */}
          {result.follow_up_suggestions.length > 0 && (
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-semibold text-slate-500">Try asking:</span>
              {result.follow_up_suggestions.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => runSearch(s)}
                  className="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:border-teal-400 hover:text-teal-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
                >
                  {s}
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

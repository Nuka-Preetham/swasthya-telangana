import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Building2,
  CheckCircle2,
  Database,
  MapPin,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { api } from "../lib/api";
import { District, HospitalSummary, PlatformStats, SchemeSummary } from "../types";
import { SearchBar } from "../components/SearchBar";
import { HospitalCard } from "../components/HospitalCard";
import { useLanguage } from "../i18n/LanguageContext";

export const HomePage: React.FC<{
  compareList: HospitalSummary[];
  onToggleCompare: (h: HospitalSummary) => void;
}> = ({ compareList, onToggleCompare }) => {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [schemes, setSchemes] = useState<SchemeSummary[]>([]);
  const [districts, setDistricts] = useState<District[]>([]);
  const [featured, setFeatured] = useState<HospitalSummary[]>([]);
  const [stats, setStats] = useState<PlatformStats | null>(null);

  useEffect(() => {
    api.getSchemes().then(setSchemes).catch(() => {});
    api.getDistricts().then(setDistricts).catch(() => {});
    api.getHospitals({ page_size: 6, sort_by: "schemes" }).then((r) => setFeatured(r?.items || [])).catch(() => {});
    api.getStats().then(setStats).catch(() => {});
  }, []);

  const popularDistricts = [...districts]
    .sort((a, b) => b.hospital_count - a.hospital_count)
    .slice(0, 8);

  return (
    <div>
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-200/80 bg-gradient-to-b from-teal-50/70 via-white to-slate-50 py-16 sm:py-24 dark:border-slate-800 dark:from-teal-950/30 dark:via-slate-950 dark:to-slate-950">
        <div className="mx-auto max-w-5xl px-4 text-center sm:px-6">
          <div className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50/90 px-3.5 py-1 text-xs font-semibold text-teal-800 dark:border-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Telangana Official Scheme & Hospital Discovery · EN / తెలుగు / हिन्दी</span>
          </div>

          <h1 className="mt-5 text-3xl font-extrabold tracking-tight text-slate-900 sm:text-5xl dark:text-white">
            {t("heroHeading")}
          </h1>

          <p className="mx-auto mt-4 max-w-2xl text-base text-slate-600 sm:text-lg dark:text-slate-300">
            {t("heroSubtitle")}
          </p>

          <div className="mx-auto mt-8 max-w-3xl">
            <SearchBar
              onSearch={(query) => navigate(`/ai-search?q=${encodeURIComponent(query)}`)}
            />
          </div>

          {/* Quick Scheme Shortcuts */}
          <div className="mt-7 flex flex-wrap items-center justify-center gap-2.5">
            {schemes.map((sc) => (
              <Link
                key={sc.id}
                to={`/hospitals?scheme=${encodeURIComponent(sc.code)}`}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-800 shadow-sm transition hover:border-teal-400 hover:text-teal-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:border-teal-600"
              >
                <span className="h-2 w-2 rounded-full bg-teal-500" />
                <span>{sc.name}</span>
                {sc.hospital_count > 0 && (
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    {sc.hospital_count}
                  </span>
                )}
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Real Database Statistics (only displayed when backed by live DB) */}
      {stats && stats.real_hospitals > 0 && (
        <section className="border-b border-slate-200 bg-white py-8 dark:border-slate-800 dark:bg-slate-900/50">
          <div className="mx-auto grid max-w-7xl grid-cols-2 gap-4 px-4 sm:grid-cols-4 sm:px-6">
            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="text-2xl font-extrabold text-teal-600 dark:text-teal-400">
                {stats.real_hospitals.toLocaleString()}
              </div>
              <div className="text-xs font-medium text-slate-600 dark:text-slate-400">
                Documented Telangana Hospitals
              </div>
            </div>
            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="text-2xl font-extrabold text-emerald-600 dark:text-emerald-400">
                {stats.verified_associations.toLocaleString()}
              </div>
              <div className="text-xs font-medium text-slate-600 dark:text-slate-400">
                Officially Verified Scheme Links
              </div>
            </div>
            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="text-2xl font-extrabold text-blue-600 dark:text-blue-400">
                {stats.total_districts_covered} / 33
              </div>
              <div className="text-xs font-medium text-slate-600 dark:text-slate-400">
                Telangana Districts Covered
              </div>
            </div>
            <div className="rounded-xl border border-slate-100 bg-slate-50/60 p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="text-2xl font-extrabold text-slate-900 dark:text-white">
                {stats.total_specialties}
              </div>
              <div className="text-xs font-medium text-slate-600 dark:text-slate-400">
                Medical Specialties Tracked
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Government Scheme Cards */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
        <div className="flex items-end justify-between gap-4">
          <div>
            <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">
              {t("schemesHeading")}
            </h2>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              Understand eligibility, coverage limits, required documents, and empanelled hospital networks.
            </p>
          </div>
          <Link to="/schemes" className="hidden sm:inline-flex items-center gap-1 text-sm font-semibold text-teal-600 hover:text-teal-700">
            View all schemes <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {schemes.map((s) => (
            <Link
              key={s.id}
              to={`/schemes/${s.slug}`}
              className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-teal-400 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
            >
              <div>
                <div className="flex items-center justify-between">
                  <span className="rounded-lg bg-teal-50 px-2.5 py-1 text-xs font-bold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
                    {s.code}
                  </span>
                  <span className="text-xs font-medium text-slate-500">
                    {s.verified_hospital_count > 0
                      ? `${s.verified_hospital_count} verified hospitals`
                      : "Official guide"}
                  </span>
                </div>
                <h3 className="mt-3 text-lg font-bold text-slate-900 group-hover:text-teal-600 dark:text-white">
                  {s.name}
                </h3>
                <p className="mt-1.5 line-clamp-2 text-sm text-slate-600 dark:text-slate-400">
                  {s.description}
                </p>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs font-semibold text-teal-600 dark:border-slate-800 dark:text-teal-400">
                <span>{s.coverage_limit || "Official tariff coverage"}</span>
                <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Popular Districts */}
      <section className="border-y border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/40">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="flex items-end justify-between gap-4">
            <div>
              <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">
                {t("popularDistrictsHeading")}
              </h2>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
                Filter verified network hospitals across all 33 districts of Telangana.
              </p>
            </div>
            <Link to="/districts" className="text-sm font-semibold text-teal-600 hover:text-teal-700">
              All 33 districts →
            </Link>
          </div>

          <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {popularDistricts.map((d) => (
              <Link
                key={d.id}
                to={`/hospitals?district=${encodeURIComponent(d.name)}`}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50/70 p-4 transition hover:border-teal-400 hover:bg-teal-50/40 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-teal-700"
              >
                <div>
                  <div className="flex items-center gap-1.5 font-bold text-slate-900 dark:text-white">
                    <MapPin className="h-4 w-4 text-teal-600" />
                    <span>{d.name}</span>
                  </div>
                  <div className="mt-0.5 text-xs text-slate-500">HQ: {d.headquarters}</div>
                </div>
                <span className="rounded-lg bg-white px-2.5 py-1 text-xs font-bold text-teal-700 shadow-sm dark:bg-slate-800 dark:text-teal-300">
                  {d.hospital_count}
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Featured Verified Hospitals */}
      {featured.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6">
          <div className="flex items-end justify-between gap-4">
            <div>
              <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">
                {t("featuredHospitalsHeading")}
              </h2>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
                Real Telangana hospitals cross-matched across Aarogyasri, EHS, and CGHS official sources.
              </p>
            </div>
            <Link to="/hospitals" className="text-sm font-semibold text-teal-600 hover:text-teal-700">
              {t("exploreAllBtn")} →
            </Link>
          </div>

          <div className="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {featured.map((h) => (
              <HospitalCard
                key={h.id}
                hospital={h}
                onToggleCompare={onToggleCompare}
                isCompared={compareList.some((c) => c.id === h.id)}
              />
            ))}
          </div>
        </section>
      )}

      {/* How It Works & Data Verification Explanation */}
      <section className="border-t border-slate-200 bg-white py-14 dark:border-slate-800 dark:bg-slate-900/50">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-2xl font-extrabold text-slate-900 dark:text-white">
            {t("howItWorksHeading")}
          </h2>
          <div className="mt-8 grid gap-6 md:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-6 dark:border-slate-800 dark:bg-slate-900">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-teal-600 text-white">
                <Database className="h-5 w-5" />
              </div>
              <h3 className="mt-4 font-bold text-slate-900 dark:text-white">
                1. Official Source Collection (Agent 1)
              </h3>
              <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">
                Automated Python pipelines gather hospital directories from Rajiv Aarogyasri, Telangana EHS, and CGHS MoHFW with timestamps and source URLs.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-6 dark:border-slate-800 dark:bg-slate-900">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-600 text-white">
                <CheckCircle2 className="h-5 w-5" />
              </div>
              <h3 className="mt-4 font-bold text-slate-900 dark:text-white">
                2. Strict Per-Scheme Verification
              </h3>
              <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">
                Each hospital-scheme link maintains its own verification status and evidence. Accepting one scheme never auto-marks another.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-6 dark:border-slate-800 dark:bg-slate-900">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white">
                <Sparkles className="h-5 w-5" />
              </div>
              <h3 className="mt-4 font-bold text-slate-900 dark:text-white">
                3. Multilingual AI Discovery (Agent 2)
              </h3>
              <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">
                Ask in English, Telugu, or Hindi. Our read-only Discovery Agent retrieves grounded PostgreSQL + pgvector matches with zero hallucination.
              </p>
            </div>
          </div>

          <div className="mt-8 flex flex-col items-center justify-between gap-4 rounded-2xl border border-teal-200 bg-teal-50/60 p-6 sm:flex-row dark:border-teal-900 dark:bg-teal-950/30">
            <div>
              <h3 className="font-bold text-slate-900 dark:text-white">{t("verificationHeading")}</h3>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">
                Inspect every official data source, CAPTCHA limitations (such as PM-JAY), ingestion logs, and audit history.
              </p>
            </div>
            <Link
              to="/verification-centre"
              className="shrink-0 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-teal-700"
            >
              Open Verification Centre
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

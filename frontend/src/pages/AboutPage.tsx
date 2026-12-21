import React from "react";
import { Bot, Database, ShieldCheck } from "lucide-react";

export const AboutPage: React.FC = () => {
  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6">
      <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
        About Swasthya Telangana
      </h1>
      <p className="mt-3 text-base leading-relaxed text-slate-600 dark:text-slate-300">
        Swasthya Telangana is an open-source, AI-powered healthcare discovery platform built exclusively for the citizens of Telangana. Its mission is to bridge the information gap around government-sponsored cashless and subsidized healthcare schemes including Rajiv Aarogyasri, Ayushman Bharat PM-JAY, CGHS, Telangana EHS, and Aarogya Bhadratha.
      </p>

      <div className="mt-8 grid gap-6 sm:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <Database className="h-6 w-6 text-teal-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900 dark:text-white">
            Agent 1 · Research & Data Collection
          </h2>
          <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
            Periodically collects published government hospital directories, normalizes district and facility names across all 33 districts, deduplicates multi-scheme hospitals, and logs provenance without bypassing access controls or CAPTCHAs.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <Bot className="h-6 w-6 text-blue-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900 dark:text-white">
            Agent 2 · Citizen Healthcare Discovery
          </h2>
          <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
            Operates strictly with read-only PostgreSQL + pgvector permissions. Understands English, Telugu, and Hindi queries and grounds every response in verified database records with zero fabricated hospital claims.
          </p>
        </div>
      </div>

      <div className="mt-8 rounded-2xl border border-emerald-200 bg-emerald-50/70 p-6 dark:border-emerald-900 dark:bg-emerald-950/30">
        <div className="flex items-center gap-2 font-bold text-emerald-900 dark:text-emerald-300">
          <ShieldCheck className="h-5 w-5" />
          <span>Accuracy & Medical Safety Pledge</span>
        </div>
        <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-emerald-900/90 dark:text-emerald-200/90">
          <li>Accepting one government scheme never automatically implies acceptance of another.</li>
          <li>Hospital empanelment does not guarantee coverage for every procedure or room category.</li>
          <li>This platform never provides medical diagnoses or clinical recommendations.</li>
        </ul>
      </div>
    </div>
  );
};

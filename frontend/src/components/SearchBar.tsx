import React, { useState } from "react";
import { Search, Sparkles } from "lucide-react";
import { useLanguage } from "../i18n/LanguageContext";

const SUGGESTED_QUERIES = [
  "Find hospitals in Hyderabad accepting Aarogyasri",
  "Show government hospitals accepting EHS",
  "Find hospitals near Karimnagar accepting CGHS",
  "Which hospitals in Telangana accept multiple government schemes?",
  "I need a hospital for cardiac treatment under Aarogyasri",
  "Show hospitals in Warangal accepting Aarogyasri",
];

export const SearchBar: React.FC<{
  initialValue?: string;
  onSearch: (query: string) => void;
  loading?: boolean;
}> = ({ initialValue = "", onSearch, loading = false }) => {
  const { t } = useLanguage();
  const [value, setValue] = useState(initialValue);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (value.trim().length >= 2) {
      onSearch(value.trim());
    }
  };

  return (
    <div className="w-full">
      <form
        onSubmit={handleSubmit}
        className="group relative flex flex-col gap-2 rounded-2xl border border-slate-200 bg-white p-2 shadow-lg shadow-teal-950/5 transition-all focus-within:border-teal-500 focus-within:ring-4 focus-within:ring-teal-500/10 sm:flex-row sm:items-center dark:border-slate-700 dark:bg-slate-900"
      >
        <div className="flex flex-1 items-center gap-3 px-3 py-1.5">
          <Search className="h-5 w-5 shrink-0 text-teal-600 dark:text-teal-400" />
          <input
            type="text"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder={t("searchPlaceholder")}
            aria-label="AI Hospital Search"
            className="w-full bg-transparent text-sm text-slate-900 placeholder-slate-400 focus:outline-none sm:text-base dark:text-white dark:placeholder-slate-500"
          />
        </div>
        <button
          type="submit"
          disabled={loading || value.trim().length < 2}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-teal-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-700 disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4" />
          <span>{loading ? "Searching..." : t("aiSearchBtn")}</span>
        </button>
      </form>

      <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
        {SUGGESTED_QUERIES.slice(0, 4).map((q) => (
          <button
            key={q}
            type="button"
            onClick={() => {
              setValue(q);
              onSearch(q);
            }}
            className="rounded-full border border-slate-200 bg-white/80 px-3 py-1 text-xs font-medium text-slate-600 transition hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800 dark:border-slate-700 dark:bg-slate-900/70 dark:text-slate-300 dark:hover:border-teal-700 dark:hover:text-teal-300"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
};

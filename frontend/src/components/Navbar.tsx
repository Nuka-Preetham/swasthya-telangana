import React, { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { Globe, Menu, Moon, Sun, X, Sparkles, Scale, ShieldCheck } from "lucide-react";
import { Logo } from "./Logo";
import { useTheme } from "../context/ThemeContext";
import { useLanguage } from "../i18n/LanguageContext";
import { LanguageCode } from "../types";

export const Navbar: React.FC<{ compareCount?: number }> = ({ compareCount = 0 }) => {
  const { theme, toggleTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();
  const [open, setOpen] = useState(false);

  const links = [
    { to: "/", label: t("navHome") },
    { to: "/hospitals", label: t("navFindHospitals") },
    { to: "/schemes", label: t("navSchemes") },
    { to: "/districts", label: t("navDistricts") },
    { to: "/about", label: t("navAbout") },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur-md dark:border-slate-800 dark:bg-slate-950/90">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">
        <Link to="/" onClick={() => setOpen(false)}>
          <Logo />
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden lg:flex items-center gap-1">
          {links.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800/70 dark:hover:text-white"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
          <NavLink
            to="/ai-search"
            className={({ isActive }) =>
              `ml-1 inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-semibold transition-colors ${
                isActive
                  ? "bg-teal-600 text-white"
                  : "bg-teal-50 text-teal-700 hover:bg-teal-100 dark:bg-teal-900/40 dark:text-teal-300 dark:hover:bg-teal-900/70"
              }`
            }
          >
            <Sparkles className="h-4 w-4" />
            {t("navAISearch")}
          </NavLink>
        </nav>

        {/* Right Controls */}
        <div className="flex items-center gap-2">
          <Link
            to="/compare"
            title={t("navCompare")}
            className="hidden sm:inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <Scale className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" />
            <span>{t("navCompare")}</span>
            {compareCount > 0 && (
              <span className="rounded-full bg-teal-600 px-1.5 py-0.2 text-[10px] font-bold text-white">
                {compareCount}
              </span>
            )}
          </Link>

          <Link
            to="/verification-centre"
            title={t("navVerification")}
            className="hidden xl:inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <ShieldCheck className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
            <span>{t("navVerification")}</span>
          </Link>

          {/* Language Selector */}
          <div className="relative flex items-center rounded-lg border border-slate-200 bg-slate-50 px-2 py-1 dark:border-slate-700 dark:bg-slate-900">
            <Globe className="mr-1.5 h-3.5 w-3.5 text-slate-500" />
            <select
              aria-label="Language Selector"
              value={language}
              onChange={(e) => setLanguage(e.target.value as LanguageCode)}
              className="bg-transparent text-xs font-semibold text-slate-700 focus:outline-none dark:text-slate-200"
            >
              <option value="en" className="dark:bg-slate-900">English</option>
              <option value="te" className="dark:bg-slate-900">తెలుగు</option>
              <option value="hi" className="dark:bg-slate-900">हिन्दी</option>
            </select>
          </div>

          {/* Theme Toggle */}
          <button
            type="button"
            onClick={toggleTheme}
            aria-label="Toggle dark or light theme"
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {theme === "dark" ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4" />}
          </button>

          {/* Mobile Menu Button */}
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            aria-label="Toggle navigation menu"
            className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-700 lg:hidden dark:border-slate-700 dark:text-slate-200"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-3 lg:hidden dark:border-slate-800 dark:bg-slate-950">
          <div className="flex flex-col gap-1">
            {[
              ...links,
              { to: "/ai-search", label: t("navAISearch") },
              { to: "/compare", label: `${t("navCompare")} (${compareCount})` },
              { to: "/verification-centre", label: t("navVerification") },
              { to: "/contact", label: t("navContact") },
              { to: "/admin", label: t("navAdmin") },
            ].map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setOpen(false)}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-2.5 text-sm font-medium ${
                    isActive
                      ? "bg-teal-50 text-teal-700 dark:bg-teal-950/60 dark:text-teal-300"
                      : "text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </div>
        </div>
      )}
    </header>
  );
};

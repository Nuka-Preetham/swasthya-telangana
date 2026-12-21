import React from "react";
import { Link } from "react-router-dom";
import { PhoneCall, ShieldCheck } from "lucide-react";
import { Logo } from "./Logo";
import { useLanguage } from "../i18n/LanguageContext";

export const Footer: React.FC = () => {
  const { t } = useLanguage();
  return (
    <footer className="border-t border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-950">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
        <div className="grid gap-8 md:grid-cols-4">
          <div className="md:col-span-1">
            <Logo />
            <p className="mt-3 text-xs leading-relaxed text-slate-600 dark:text-slate-400">
              {t("disclaimerShort")}
            </p>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
              Discovery
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-600 dark:text-slate-400">
              <li><Link to="/ai-search" className="hover:text-teal-600">AI Hospital Assistant</Link></li>
              <li><Link to="/hospitals" className="hover:text-teal-600">Explore Hospitals & Map</Link></li>
              <li><Link to="/districts" className="hover:text-teal-600">33 Telangana Districts</Link></li>
              <li><Link to="/compare" className="hover:text-teal-600">Compare Hospitals</Link></li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
              Schemes & Transparency
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-600 dark:text-slate-400">
              <li><Link to="/schemes" className="hover:text-teal-600">All Government Schemes</Link></li>
              <li><Link to="/verification-centre" className="hover:text-teal-600">Verification Centre</Link></li>
              <li><Link to="/about" className="hover:text-teal-600">About & Architecture</Link></li>
              <li><Link to="/contact" className="hover:text-teal-600">Report Correction / Contact</Link></li>
              <li><Link to="/admin" className="hover:text-teal-600">Admin Console</Link></li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
              Official Helplines
            </h3>
            <div className="mt-3 space-y-2.5 text-sm text-slate-600 dark:text-slate-400">
              <div className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>Telangana Health & Aarogyasri: <strong className="text-slate-900 dark:text-white">104</strong></span>
              </div>
              <div className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>Ayushman Bharat PM-JAY: <strong className="text-slate-900 dark:text-white">14555</strong></span>
              </div>
              <div className="flex items-center gap-2">
                <PhoneCall className="h-4 w-4 text-teal-600" />
                <span>CGHS Helpline: <strong className="text-slate-900 dark:text-white">1800-208-8900</strong></span>
              </div>
              <div className="flex items-center gap-2 pt-1 text-xs text-emerald-700 dark:text-emerald-400">
                <ShieldCheck className="h-4 w-4 shrink-0" />
                <span>Source-backed public health discovery</span>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-center justify-between gap-3 border-t border-slate-200 pt-6 text-xs text-slate-500 sm:flex-row dark:border-slate-800 dark:text-slate-400">
          <p>© {new Date().getFullYear()} Swasthya Telangana. Open-source citizen healthcare discovery platform.</p>
          <p>Not a medical diagnosis tool · Always verify eligibility with official government portals.</p>
        </div>
      </div>
    </footer>
  );
};

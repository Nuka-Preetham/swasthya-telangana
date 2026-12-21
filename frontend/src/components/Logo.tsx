import React from "react";

export const Logo: React.FC<{ compact?: boolean }> = ({ compact = false }) => {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <div className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-teal-600 to-emerald-700 text-white shadow-sm ring-1 ring-teal-500/30">
        <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2.2">
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16M4 12h16" />
          <circle cx="12" cy="12" r="9.5" strokeOpacity="0.35" />
        </svg>
      </div>
      {!compact && (
        <div className="leading-tight">
          <div className="text-base font-extrabold tracking-tight text-slate-900 dark:text-white">
            Swasthya <span className="text-teal-600 dark:text-teal-400">Telangana</span>
          </div>
          <div className="text-[10px] font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">
            Right Hospital · Right Scheme
          </div>
        </div>
      )}
    </div>
  );
};

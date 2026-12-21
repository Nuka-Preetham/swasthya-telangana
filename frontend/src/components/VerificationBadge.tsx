import React from "react";
import { AlertTriangle, CheckCircle2, Clock, HelpCircle, ShieldAlert } from "lucide-react";
import { VerificationStatusType } from "../types";
import { useLanguage } from "../i18n/LanguageContext";

const STATUS_STYLE: Record<
  VerificationStatusType,
  { cls: string; icon: React.FC<{ className?: string }>; labelKey: string }
> = {
  officially_verified: {
    cls: "bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800",
    icon: CheckCircle2,
    labelKey: "verifiedBadge",
  },
  verification_pending: {
    cls: "bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800",
    icon: Clock,
    labelKey: "pendingBadge",
  },
  outdated: {
    cls: "bg-orange-50 text-orange-800 border-orange-200 dark:bg-orange-950/60 dark:text-orange-300 dark:border-orange-800",
    icon: AlertTriangle,
    labelKey: "outdatedBadge",
  },
  conflicting_information: {
    cls: "bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800",
    icon: ShieldAlert,
    labelKey: "conflictingBadge",
  },
  information_unavailable: {
    cls: "bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700",
    icon: HelpCircle,
    labelKey: "unavailableBadge",
  },
};

export const VerificationBadge: React.FC<{
  status: VerificationStatusType;
  prefix?: string;
  size?: "sm" | "md";
}> = ({ status, prefix, size = "sm" }) => {
  const { t } = useLanguage();
  const cfg = STATUS_STYLE[status] || STATUS_STYLE.information_unavailable;
  const Icon = cfg.icon;
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border font-medium ${
        size === "sm" ? "px-2 py-0.5 text-xs" : "px-3 py-1 text-xs"
      } ${cfg.cls}`}
    >
      <Icon className="h-3.5 w-3.5 shrink-0" />
      <span>{prefix ? `${prefix} · ${t(cfg.labelKey)}` : t(cfg.labelKey)}</span>
    </span>
  );
};

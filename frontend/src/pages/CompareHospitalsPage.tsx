import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Scale, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import { HospitalDetail, HospitalSummary } from "../types";
import { VerificationBadge } from "../components/VerificationBadge";

export const CompareHospitalsPage: React.FC<{
  compareList: HospitalSummary[];
  onRemoveCompare: (id: number) => void;
  onClearCompare: () => void;
}> = ({ compareList, onRemoveCompare, onClearCompare }) => {
  const [details, setDetails] = useState<HospitalDetail[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (compareList.length === 0) {
      setDetails([]);
      return;
    }
    setLoading(true);
    api
      .compareHospitals(compareList.map((h) => h.id))
      .then(setDetails)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [compareList]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-3xl font-extrabold text-slate-900 dark:text-white">
            <Scale className="h-7 w-7 text-teal-600" />
            <span>Compare Hospitals</span>
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Side-by-side comparison strictly backed by database records (up to 4 hospitals).
          </p>
        </div>

        {compareList.length > 0 && (
          <button
            type="button"
            onClick={onClearCompare}
            className="rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200"
          >
            Clear All
          </button>
        )}
      </div>

      {compareList.length === 0 ? (
        <div className="mt-8 rounded-2xl border border-slate-200 bg-white p-12 text-center dark:border-slate-800 dark:bg-slate-900">
          <p className="text-base font-semibold text-slate-800 dark:text-slate-200">
            No hospitals selected for comparison yet.
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Click "Compare" on any hospital card in Explore Hospitals or AI Search.
          </p>
          <Link
            to="/hospitals"
            className="mt-4 inline-block rounded-xl bg-teal-600 px-4 py-2 text-xs font-semibold text-white"
          >
            Browse Hospitals
          </Link>
        </div>
      ) : loading ? (
        <div className="mt-8 text-sm">Loading comparison...</div>
      ) : (
        <div className="mt-8 overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <table className="w-full min-w-[700px] text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/70 dark:border-slate-800 dark:bg-slate-950/60">
                <th className="w-44 p-4 text-xs font-bold uppercase text-slate-500">Attribute</th>
                {details.map((h) => (
                  <th key={h.id} className="p-4 align-top">
                    <div className="flex items-start justify-between gap-2">
                      <Link to={`/hospitals/${h.id}`} className="font-bold text-slate-900 hover:text-teal-600 dark:text-white">
                        {h.canonical_name}
                      </Link>
                      <button
                        type="button"
                        onClick={() => onRemoveCompare(h.id)}
                        title="Remove"
                        className="text-slate-400 hover:text-rose-500"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              <tr>
                <td className="p-4 font-semibold text-slate-600 dark:text-slate-400">Hospital Type</td>
                {details.map((h) => (
                  <td key={h.id} className="p-4 uppercase text-xs font-bold">
                    {h.hospital_type} {h.nabh_accredited ? "· NABH" : ""}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold text-slate-600 dark:text-slate-400">District & Address</td>
                {details.map((h) => (
                  <td key={h.id} className="p-4 text-xs text-slate-700 dark:text-slate-300">
                    <strong>{h.district_name}</strong> — {h.address}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold text-slate-600 dark:text-slate-400">Accepted Schemes & Status</td>
                {details.map((h) => (
                  <td key={h.id} className="p-4">
                    <div className="flex flex-col gap-1.5">
                      {h.schemes.map((s) => (
                        <VerificationBadge key={s.id} status={s.verification_status} prefix={s.scheme_name} />
                      ))}
                    </div>
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold text-slate-600 dark:text-slate-400">Specialties</td>
                {details.map((h) => (
                  <td key={h.id} className="p-4 text-xs text-slate-600 dark:text-slate-300">
                    {h.specialties.length > 0
                      ? h.specialties.map((s) => s.name).join(", ")
                      : "Not documented in snapshot"}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold text-slate-600 dark:text-slate-400">Contact & Mithra</td>
                {details.map((h) => (
                  <td key={h.id} className="p-4 text-xs">
                    <div>{h.phone || "Not listed"}</div>
                    {h.aarogya_mithra_contact && (
                      <div className="mt-1 text-slate-500">Mithra: {h.aarogya_mithra_contact}</div>
                    )}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

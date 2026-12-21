import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { LocateFixed, Map as MapIcon, List as ListIcon, Search, SlidersHorizontal } from "lucide-react";
import { api } from "../lib/api";
import { District, HospitalSummary, SchemeSummary, Specialty } from "../types";
import { HospitalCard } from "../components/HospitalCard";
import { TelanganaMap } from "../components/TelanganaMap";

export const ExploreHospitalsPage: React.FC<{
  compareList: HospitalSummary[];
  onToggleCompare: (h: HospitalSummary) => void;
}> = ({ compareList, onToggleCompare }) => {
  const [searchParams, setSearchParams] = useSearchParams();

  const [q, setQ] = useState(searchParams.get("q") || "");
  const [district, setDistrict] = useState(searchParams.get("district") || "");
  const [scheme, setScheme] = useState(searchParams.get("scheme") || "");
  const [specialty, setSpecialty] = useState(searchParams.get("specialty") || "");
  const [hospitalType, setHospitalType] = useState(searchParams.get("hospital_type") || "");
  const [verificationStatus, setVerificationStatus] = useState(searchParams.get("verification_status") || "");
  const [nabhOnly, setNabhOnly] = useState(false);
  const [sortBy, setSortBy] = useState("relevance");
  const [page, setPage] = useState(1);
  const [viewMode, setViewMode] = useState<"list" | "map">("list");

  const [coords, setCoords] = useState<{ lat: number; lng: number } | null>(null);
  const [geoStatus, setGeoStatus] = useState<string | null>(null);

  const [districts, setDistricts] = useState<District[]>([]);
  const [schemes, setSchemes] = useState<SchemeSummary[]>([]);
  const [specialties, setSpecialties] = useState<Specialty[]>([]);
  const [hospitals, setHospitals] = useState<HospitalSummary[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setQ(searchParams.get("q") || "");
    setDistrict(searchParams.get("district") || "");
    setScheme(searchParams.get("scheme") || "");
    setSpecialty(searchParams.get("specialty") || "");
    setHospitalType(searchParams.get("hospital_type") || "");
    setVerificationStatus(searchParams.get("verification_status") || "");
    setPage(1);
  }, [searchParams]);

  useEffect(() => {
    api.getDistricts().then(setDistricts).catch(() => {});
    api.getSchemes().then(setSchemes).catch(() => {});
    api.getSpecialties().then(setSpecialties).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .getHospitals({
        q,
        district,
        scheme,
        specialty,
        hospital_type: hospitalType,
        verification_status: verificationStatus,
        nabh_only: nabhOnly,
        sort_by: coords ? "distance" : sortBy,
        lat: coords?.lat,
        lng: coords?.lng,
        radius_km: coords ? 50 : undefined,
        page,
        page_size: viewMode === "map" ? 80 : 18,
      })
      .then((res) => {
        setHospitals(res.items);
        setTotal(res.total);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [q, district, scheme, specialty, hospitalType, verificationStatus, nabhOnly, sortBy, page, viewMode, coords]);

  const handleFindNearMe = () => {
    if (!navigator.geolocation) {
      setGeoStatus("Geolocation is not supported by your browser.");
      return;
    }
    setGeoStatus("Requesting location permission...");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lng: pos.coords.longitude });
        setGeoStatus("Showing hospitals within 50 km sorted by distance.");
        setPage(1);
      },
      () => {
        setGeoStatus("Location access denied or unavailable.");
      }
    );
  };

  const resetFilters = () => {
    setQ("");
    setDistrict("");
    setScheme("");
    setSpecialty("");
    setHospitalType("");
    setVerificationStatus("");
    setNabhOnly(false);
    setCoords(null);
    setGeoStatus(null);
    setPage(1);
    setSearchParams({});
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            Explore Telangana Hospitals
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Search verified network hospitals by district, government scheme, specialty, ownership, or distance.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleFindNearMe}
            className="inline-flex items-center gap-1.5 rounded-xl border border-teal-200 bg-teal-50 px-3.5 py-2 text-xs font-semibold text-teal-800 hover:bg-teal-100 dark:border-teal-800 dark:bg-teal-950/60 dark:text-teal-300"
          >
            <LocateFixed className="h-4 w-4" />
            <span>Near Me (50 km)</span>
          </button>

          <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 dark:border-slate-700 dark:bg-slate-900">
            <button
              type="button"
              onClick={() => setViewMode("list")}
              className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                viewMode === "list"
                  ? "bg-teal-600 text-white"
                  : "text-slate-600 dark:text-slate-300"
              }`}
            >
              <ListIcon className="h-3.5 w-3.5" />
              <span>List</span>
            </button>
            <button
              type="button"
              onClick={() => setViewMode("map")}
              className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                viewMode === "map"
                  ? "bg-teal-600 text-white"
                  : "text-slate-600 dark:text-slate-300"
              }`}
            >
              <MapIcon className="h-3.5 w-3.5" />
              <span>Map</span>
            </button>
          </div>
        </div>
      </div>

      {geoStatus && (
        <div className="mt-3 text-xs font-medium text-teal-700 dark:text-teal-400">{geoStatus}</div>
      )}

      {/* Filter Bar */}
      <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <div className="relative lg:col-span-2">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={q}
              onChange={(e) => {
                setQ(e.target.value);
                setPage(1);
              }}
              placeholder="Hospital name, city, or address..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2 pl-9 pr-3 text-sm text-slate-900 focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            />
          </div>

          <select
            aria-label="Filter by District"
            value={district}
            onChange={(e) => {
              setDistrict(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          >
            <option value="">All 33 Districts</option>
            {districts.map((d) => (
              <option key={d.id} value={d.name}>
                {d.name} ({d.hospital_count})
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Scheme"
            value={scheme}
            onChange={(e) => {
              setScheme(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          >
            <option value="">All Schemes</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.code}>
                {s.name}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Specialty"
            value={specialty}
            onChange={(e) => {
              setSpecialty(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          >
            <option value="">All Specialties</option>
            {specialties.slice(0, 40).map((sp) => (
              <option key={sp.id} value={sp.name}>
                {sp.name}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Hospital Type"
            value={hospitalType}
            onChange={(e) => {
              setHospitalType(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          >
            <option value="">Govt & Private</option>
            <option value="government">Government</option>
            <option value="private">Private / Corporate</option>
            <option value="trust">Trust / Charitable</option>
            <option value="diagnostic">Diagnostic</option>
          </select>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3 text-xs dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-3">
            <select
              aria-label="Filter by Verification Status"
              value={verificationStatus}
              onChange={(e) => {
                setVerificationStatus(e.target.value);
                setPage(1);
              }}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            >
              <option value="">Any Verification Status</option>
              <option value="officially_verified">Officially Verified Only</option>
              <option value="verification_pending">Verification Pending</option>
              <option value="outdated">Outdated</option>
            </select>

            <label className="inline-flex items-center gap-1.5 font-medium text-slate-700 dark:text-slate-300">
              <input
                type="checkbox"
                checked={nabhOnly}
                onChange={(e) => {
                  setNabhOnly(e.target.checked);
                  setPage(1);
                }}
                className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
              />
              <span>NABH Accredited Only</span>
            </label>

            <select
              aria-label="Sort Results"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            >
              <option value="relevance">Sort: Relevance</option>
              <option value="schemes">Sort: Most Schemes</option>
              <option value="name">Sort: Name (A-Z)</option>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <span className="font-semibold text-slate-600 dark:text-slate-300">
              {total.toLocaleString()} hospital(s) found
            </span>
            <button
              type="button"
              onClick={resetFilters}
              className="inline-flex items-center gap-1 font-semibold text-teal-600 hover:underline dark:text-teal-400"
            >
              <SlidersHorizontal className="h-3.5 w-3.5" />
              <span>Reset</span>
            </button>
          </div>
        </div>
      </div>

      {/* Results View */}
      <div className="mt-6">
        {viewMode === "map" ? (
          <div>
            <TelanganaMap hospitals={hospitals} heightClass="h-[540px]" />
            <p className="mt-2 text-xs text-slate-500">
              Showing hospitals with verified official GPS coordinates on OpenStreetMap. Blue markers indicate Government hospitals; teal markers indicate Private/Corporate facilities.
            </p>
          </div>
        ) : loading ? (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div key={i} className="h-56 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
            ))}
          </div>
        ) : hospitals.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center dark:border-slate-800 dark:bg-slate-900">
            <p className="text-base font-semibold text-slate-800 dark:text-slate-200">
              No hospitals matched the selected filters.
            </p>
            <button
              type="button"
              onClick={resetFilters}
              className="mt-3 rounded-xl bg-teal-600 px-4 py-2 text-xs font-semibold text-white"
            >
              Clear All Filters
            </button>
          </div>
        ) : (
          <>
            <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              {hospitals.map((h) => (
                <HospitalCard
                  key={h.id}
                  hospital={h}
                  onToggleCompare={onToggleCompare}
                  isCompared={compareList.some((c) => c.id === h.id)}
                />
              ))}
            </div>

            {/* Pagination */}
            {total > 18 && (
              <div className="mt-8 flex items-center justify-center gap-3">
                <button
                  type="button"
                  disabled={page === 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold disabled:opacity-40 dark:border-slate-700 dark:bg-slate-900"
                >
                  Previous
                </button>
                <span className="text-sm font-medium text-slate-600 dark:text-slate-400">
                  Page {page} of {Math.ceil(total / 18)}
                </span>
                <button
                  type="button"
                  disabled={page >= Math.ceil(total / 18)}
                  onClick={() => setPage((p) => p + 1)}
                  className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold disabled:opacity-40 dark:border-slate-700 dark:bg-slate-900"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

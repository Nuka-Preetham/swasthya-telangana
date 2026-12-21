import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import L from "leaflet";
import { Map as MapIcon, MapPin, Search } from "lucide-react";
import { api } from "../lib/api";
import { District } from "../types";

export const DistrictExplorerPage: React.FC = () => {
  const [districts, setDistricts] = useState<District[]>([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [showMap, setShowMap] = useState(true);

  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const groupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    api
      .getDistricts()
      .then(setDistricts)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const filtered = districts.filter(
    (d) =>
      d.name.toLowerCase().includes(filter.toLowerCase()) ||
      d.headquarters.toLowerCase().includes(filter.toLowerCase())
  );

  useEffect(() => {
    if (!showMap || !mapContainerRef.current) return;
    if (!mapRef.current) {
      const map = L.map(mapContainerRef.current).setView([17.95, 79.15], 7);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 16,
      }).addTo(map);
      mapRef.current = map;
      groupRef.current = L.layerGroup().addTo(map);
    }
    const group = groupRef.current;
    if (!group) return;
    group.clearLayers();
    filtered.forEach((d) => {
      if (d.latitude == null || d.longitude == null) return;
      const radius = Math.max(6, Math.min(18, 5 + Math.sqrt(d.hospital_count || 0) * 0.6));
      const marker = L.circleMarker([d.latitude, d.longitude], {
        radius,
        color: "#0f766e",
        weight: 2,
        fillColor: "#14b8a6",
        fillOpacity: 0.78,
      });
      marker.bindPopup(
        `<div style="font-family:sans-serif;min-width:170px;">
          <div style="font-weight:700;font-size:14px;color:#0f172a;">${d.name}</div>
          <div style="font-size:12px;color:#475569;">HQ: ${d.headquarters}</div>
          <div style="margin:6px 0;font-weight:700;color:#0d9488;">${d.hospital_count} Hospitals</div>
          <a href="/hospitals?district=${encodeURIComponent(d.name)}" style="font-size:12px;font-weight:600;color:#0f766e;text-decoration:none;">Explore District Hospitals →</a>
        </div>`
      );
      marker.addTo(group);
    });
  }, [filtered, showMap]);

  useEffect(() => {
    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
        groupRef.current = null;
      }
    };
  }, [showMap]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900 dark:text-white">
            Telangana District Explorer (33 Districts)
          </h1>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Browse every official district in Telangana to discover verified network hospitals near its headquarters and mandals.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowMap((v) => !v)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
          >
            <MapIcon className="h-4 w-4 text-teal-600" />
            <span>{showMap ? "Hide District Map" : "Show District Map"}</span>
          </button>

          <div className="relative w-full sm:w-64">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              placeholder="Filter district or HQ..."
              className="w-full rounded-xl border border-slate-200 bg-white py-2 pl-9 pr-3 text-sm dark:border-slate-700 dark:bg-slate-900 dark:text-white"
            />
          </div>
        </div>
      </div>

      {showMap && !loading && (
        <div className="mt-6">
          <div
            ref={mapContainerRef}
            className="h-80 w-full rounded-2xl border border-slate-200 dark:border-slate-800"
          />
          <p className="mt-2 text-xs text-slate-500">
            Interactive Telangana District Map — click any district circle to view hospital count and open its directory.
          </p>
        </div>
      )}

      {loading ? (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="h-24 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
          ))}
        </div>
      ) : (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((d) => (
            <Link
              key={d.id}
              to={`/hospitals?district=${encodeURIComponent(d.name)}`}
              className="group flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-teal-400 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
            >
              <div>
                <div className="flex items-center gap-2">
                  <MapPin className="h-4 w-4 text-teal-600" />
                  <h2 className="text-base font-bold text-slate-900 group-hover:text-teal-600 dark:text-white">
                    {d.name}
                  </h2>
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Headquarters: {d.headquarters} {d.code ? `· ${d.code}` : ""}
                </p>
              </div>
              <div className="text-right">
                <div className="text-xl font-extrabold text-teal-600 dark:text-teal-400">
                  {d.hospital_count}
                </div>
                <div className="text-[11px] font-medium text-slate-500">hospitals</div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

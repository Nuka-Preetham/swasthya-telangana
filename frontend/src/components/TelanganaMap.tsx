import React, { useEffect, useRef } from "react";
import L from "leaflet";
import { HospitalSummary } from "../types";

export const TelanganaMap: React.FC<{
  hospitals: HospitalSummary[];
  heightClass?: string;
  center?: [number, number];
  zoom?: number;
}> = ({ hospitals, heightClass = "h-[480px]", center = [17.85, 79.1], zoom = 7 }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current).setView(center, zoom);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(map);
    const group = L.layerGroup().addTo(map);
    mapRef.current = map;
    layerGroupRef.current = group;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const group = layerGroupRef.current;
    if (!map || !group) return;

    group.clearLayers();
    const coords: [number, number][] = [];

    hospitals.forEach((h) => {
      if (h.latitude == null || h.longitude == null) return;
      coords.push([h.latitude, h.longitude]);

      const schemesHtml = h.schemes
        .map((s) => `<span style="display:inline-block;margin:2px 4px 2px 0;padding:1px 6px;border-radius:999px;background:#ccfbf1;color:#0f766e;font-size:11px;font-weight:600;">${s.scheme_code}</span>`)
        .join("");

      const popupHtml = `
        <div style="min-width:210px;font-family:sans-serif;">
          <div style="font-weight:700;font-size:14px;color:#0f172a;margin-bottom:4px;">${h.canonical_name}</div>
          <div style="font-size:12px;color:#475569;margin-bottom:6px;">${h.address} (${h.district_name})</div>
          <div style="margin-bottom:8px;">${schemesHtml}</div>
          <div style="display:flex;gap:8px;">
            <a href="/hospitals/${h.id}" style="color:#0d9488;font-weight:600;font-size:12px;text-decoration:none;">View Profile →</a>
            <a href="https://www.google.com/maps/dir/?api=1&destination=${h.latitude},${h.longitude}" target="_blank" rel="noreferrer" style="color:#2563eb;font-weight:600;font-size:12px;text-decoration:none;">Directions</a>
          </div>
        </div>
      `;

      const marker = L.circleMarker([h.latitude, h.longitude], {
        radius: 7,
        color: "#0f766e",
        weight: 2,
        fillColor: h.hospital_type === "government" ? "#2563eb" : "#14b8a6",
        fillOpacity: 0.85,
      });
      marker.bindPopup(popupHtml);
      marker.addTo(group);
    });

    if (coords.length > 0 && coords.length <= 40) {
      map.fitBounds(L.latLngBounds(coords), { padding: [30, 30], maxZoom: 13 });
    } else if (coords.length > 40) {
      map.setView(center, zoom);
    }
  }, [hospitals, center, zoom]);

  return (
    <div
      ref={containerRef}
      className={`w-full rounded-2xl border border-slate-200 dark:border-slate-800 ${heightClass}`}
    />
  );
};

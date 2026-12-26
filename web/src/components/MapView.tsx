"use client";

import { useEffect, useRef } from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { PublicIncidentPin } from "@/lib/api";

interface MapViewProps {
  incidents: PublicIncidentPin[];
  center?: [number, number];
  zoom?: number;
}

const SATELLITE_HYBRID_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {
    "esri-satellite": {
      type: "raster",
      tiles: [
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
      ],
      tileSize: 256,
      attribution: "Tiles © Esri",
    },
    "esri-labels": {
      type: "raster",
      tiles: [
        "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
      ],
      tileSize: 256,
      attribution: "© Esri",
    },
  },
  layers: [
    {
      id: "satellite-layer",
      type: "raster",
      source: "esri-satellite",
      minzoom: 0,
      maxzoom: 19,
    },
    {
      id: "labels-layer",
      type: "raster",
      source: "esri-labels",
      minzoom: 0,
      maxzoom: 19,
    },
  ],
};

export function MapView({
  incidents,
  center = [80.7, 7.87],
  zoom = 7.2,
}: MapViewProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: SATELLITE_HYBRID_STYLE,
      center,
      zoom,
    });

    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");

    incidents.forEach((inc) => {
      const markerColor =
        inc.status === "RESOLVED"
          ? "#15803d"
          : inc.status === "VERIFIED" || inc.status === "TRIAGED"
            ? "#d97706"
            : "#dc2626";
      const statusBg =
        inc.status === "RESOLVED"
          ? "#dcfce7"
          : inc.status === "VERIFIED" || inc.status === "TRIAGED"
            ? "#fef3c7"
            : "#fee2e2";
      const statusFg =
        inc.status === "RESOLVED"
          ? "#166534"
          : inc.status === "VERIFIED" || inc.status === "TRIAGED"
            ? "#92400e"
            : "#b91c1c";
      const reliablePct =
        inc.reliability_score <= 1
          ? Math.round(inc.reliability_score * 100)
          : Math.round(inc.reliability_score);
      const categoryLabel = inc.category_code
        .replaceAll("_", " ")
        .toLowerCase()
        .replace(/\b\w/g, (c) => c.toUpperCase());
      const dateStr = new Date(inc.created_at).toLocaleDateString();

      const esc = (v: string) =>
        v.replace(/[&<>"']/g, (ch) =>
          ch === "&" ? "&amp;" : ch === "<" ? "&lt;" : ch === ">" ? "&gt;" : ch === '"' ? "&quot;" : "&#39;"
        );

      const popupEl = document.createElement("div");
      popupEl.className = "map-card-body";
      popupEl.innerHTML = `
        <div class="map-card-head">
          <span class="map-card-ref">${esc(inc.reference_code)}</span>
          <span class="map-card-status" style="background:${statusBg};color:${statusFg};">${esc(inc.status)}</span>
        </div>
        <div class="map-card-chips">
          <span class="map-card-chip">${esc(inc.severity)}</span>
          <span class="map-card-chip">${reliablePct}%</span>
          <span class="map-card-chip">${esc(dateStr)}</span>
        </div>
        <div class="map-card-sub">
          <span class="map-card-cat">${esc(categoryLabel)}</span>
          <span class="map-card-coords">${inc.lat.toFixed(4)}, ${inc.lng.toFixed(4)}</span>
        </div>
        <a href="/incidents/${encodeURIComponent(inc.id)}" class="map-card-link">
          View Details &amp; Photos →
        </a>
      `;

      new maplibregl.Marker({ color: markerColor })
        .setLngLat([inc.lng, inc.lat])
        .setPopup(
          new maplibregl.Popup({
            offset: 22,
            className: "apepura-popup",
            maxWidth: "280px",
          }).setDOMContent(popupEl)
        )
        .addTo(map);
    });

    return () => map.remove();
  }, [incidents, center, zoom]);

  return (
    <div
      ref={containerRef}
      style={{ width: "100%", height: "520px", borderRadius: "12px", overflow: "hidden" }}
    />
  );
}

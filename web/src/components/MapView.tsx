"use client";

import { useEffect, useRef } from "react";
import maplibregl from "maplibre-gl";
import type { PublicIncidentPin } from "@/lib/api";

interface MapViewProps {
  incidents: PublicIncidentPin[];
  center?: [number, number];
  zoom?: number;
}

export function MapView({
  incidents,
  center = [79.8612, 6.9271],
  zoom = 12,
}: MapViewProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: "https://demotiles.maplibre.org/style.json",
      center,
      zoom,
    });

    incidents.forEach((inc) => {
      new maplibregl.Marker()
        .setLngLat([inc.lng, inc.lat])
        .setPopup(
          new maplibregl.Popup().setText(
            `${inc.reference_code} • ${inc.severity} • ${inc.status}`
          )
        )
        .addTo(map);
    });

    return () => map.remove();
  }, [incidents, center, zoom]);

  return (
    <div
      ref={containerRef}
      style={{ width: "100%", height: "480px", borderRadius: "12px", overflow: "hidden" }}
    />
  );
}

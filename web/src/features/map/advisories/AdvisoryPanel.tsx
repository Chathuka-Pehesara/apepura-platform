"use client";

import { AlertTriangle, Info, Link2 } from "lucide-react";

export interface RiskAdvisoryItem {
  id: string;
  roadCode: string;
  corridorName: string;
  relatedCount: number;
  summary: string;
  isConfirmedIncident: false;
}

export const SAMPLE_ADVISORIES: RiskAdvisoryItem[] = [
  {
    id: "adv-a1",
    roadCode: "A1",
    corridorName: "Kelaniya to Kiribathgoda Corridor",
    relatedCount: 4,
    summary: "Repeated blocked-drain and surface-flooding reports along this stretch after heavy rain.",
    isConfirmedIncident: false,
  },
  {
    id: "adv-a2",
    roadCode: "A2",
    corridorName: "Bambalapitiya to Wellawatte Stretch",
    relatedCount: 3,
    summary: "Multiple road-surface damage reports clustered within 500m of bus stops.",
    isConfirmedIncident: false,
  },
];

export function AdvisoryPanel({ items = SAMPLE_ADVISORIES }: { items?: RiskAdvisoryItem[] }) {
  return (
    <section
      className="card"
      style={{
        padding: "20px 22px",
        borderStyle: "dashed",
        borderColor: "#f59e0b",
        background: "#fffbeb",
        display: "grid",
        gap: "12px",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "8px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <AlertTriangle size={18} color="#b45309" />
          <strong style={{ fontSize: "0.98rem", color: "#78350f" }}>
            Corridor Risk Advisories
          </strong>
        </div>
        <span className="preview-chip">Unconfirmed Pattern — Not a Verified Incident</span>
      </div>

      <div style={{ display: "grid", gap: "10px" }}>
        {items.map((adv) => (
          <div
            key={adv.id}
            style={{
              background: "#ffffff",
              border: "1px solid #fde68a",
              borderRadius: "12px",
              padding: "12px 14px",
              display: "grid",
              gap: "4px",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "8px", flexWrap: "wrap" }}>
              <strong style={{ fontSize: "0.9rem" }}>
                Road {adv.roadCode} — {adv.corridorName}
              </strong>
              <span style={{ display: "inline-flex", alignItems: "center", gap: "5px", fontSize: "0.78rem", color: "#92400e", fontWeight: 600 }}>
                <Link2 size={13} /> {adv.relatedCount} linked reports
              </span>
            </div>
            <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>{adv.summary}</span>
          </div>
        ))}
      </div>

      <div style={{ display: "flex", alignItems: "flex-start", gap: "6px", fontSize: "0.76rem", color: "#92400e" }}>
        <Info size={14} style={{ flexShrink: 0, marginTop: "1px" }} />
        <span>
          Advisories highlight recurring patterns for field inspection and are visually separated from confirmed road hazards.
        </span>
      </div>
    </section>
  );
}

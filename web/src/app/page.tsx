"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  Droplets,
  HeartHandshake,
  Megaphone,
  MoreHorizontal,
  Search,
  TrendingUp,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { MapView } from "@/components/MapView";
import { MESSAGES, type Locale } from "@/i18n/messages";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";

export default function HomePage() {
  const [locale, setLocale] = useState<Locale>("en");
  const [incidents, setIncidents] = useState<PublicIncidentPin[]>([]);
  const [filter, setFilter] = useState<string>("All");
  const t = MESSAGES[locale];

  useEffect(() => {
    void fetchPublicIncidents().then(setIncidents);
  }, []);

  const resolvedCount = incidents.filter((i) => i.status === "RESOLVED").length;
  const openCount = incidents.length - resolvedCount;

  return (
    <AppShell locale={locale} onLocaleChange={setLocale}>
      <section className="hero-banner">
        <div className="hero-inner">
          <div>
            <h1 className="hero-title">Together for Safer Journeys</h1>
            <p className="hero-sub">
              Report road hazards, help your community, and build a safer Sri Lanka.
            </p>
          </div>
          <Link href="/report" className="btn-primary">
            {t.reportIssue} &rarr;
          </Link>
        </div>
      </section>

      <section className="bento-grid">
        <div className="card map-shell">
          <div className="map-overlay-top">
            <div className="map-search-wrap">
              <Search size={15} color="#64748b" />
              <input
                type="search"
                className="map-search"
                placeholder="Search location..."
                aria-label="Search location"
              />
            </div>
            {[
              { label: "All", icon: null },
              { label: "Road Damage", icon: <AlertTriangle size={13} color="#d97706" /> },
              { label: "Flooding", icon: <Droplets size={13} color="#2563eb" /> },
              { label: "Other", icon: <MoreHorizontal size={13} /> },
            ].map((pill) => (
              <button
                key={pill.label}
                type="button"
                onClick={() => setFilter(pill.label)}
                className={filter === pill.label ? "filter-pill filter-pill-active" : "filter-pill"}
              >
                {pill.icon}
                {pill.label}
              </button>
            ))}
          </div>
          <MapView incidents={incidents} />
        </div>

        <aside style={{ display: "grid", gap: "16px" }}>
          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#fee2e2", color: "#dc2626" }}>
                <AlertTriangle size={18} />
              </div>
              <div className="kpi-value">{incidents.length}</div>
              <div className="kpi-label">Total Reports</div>
              <div className="kpi-trend" style={{ color: "#dc2626" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+12%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dcfce7", color: "#15803d" }}>
                <CheckCircle2 size={18} />
              </div>
              <div className="kpi-value">{resolvedCount}</div>
              <div className="kpi-label">Resolved</div>
              <div className="kpi-trend" style={{ color: "#15803d" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+8%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dbeafe", color: "#2563eb" }}>
                <Clock size={18} />
              </div>
              <div className="kpi-value">{openCount}</div>
              <div className="kpi-label">Open</div>
              <div className="kpi-trend" style={{ color: "#2563eb" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+4%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#ede9fe", color: "#6d28d9" }}>
                <Users size={18} />
              </div>
              <div className="kpi-value">1.2K+</div>
              <div className="kpi-label">Community Contributors</div>
            </div>
          </div>

          <div className="card">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: "14px",
              }}
            >
              <h2 style={{ margin: 0, fontSize: "1.05rem", display: "flex", alignItems: "center", gap: "8px" }}>
                <Megaphone size={18} color="#14532d" /> {t.nearbyTitle}
              </h2>
              <Link
                href="/my-reports"
                style={{ fontSize: "0.85rem", color: "var(--primary)", textDecoration: "none", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: "4px" }}
              >
                View All <ArrowRight size={14} />
              </Link>
            </div>
            {incidents.length === 0 ? (
              <div style={{ padding: "14px 12px", borderRadius: "12px", background: "#f8fafc", border: "1px dashed var(--border)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
                <span style={{ color: "var(--muted)", fontSize: "0.88rem" }}>{t.noIncidents}</span>
                <Link href="/report" style={{ fontSize: "0.82rem", fontWeight: 600, color: "var(--primary)", textDecoration: "none", whiteSpace: "nowrap" }}>
                  Report first &rarr;
                </Link>
              </div>
            ) : (
              <div style={{ display: "grid", gap: "10px" }}>
                {incidents.slice(0, 4).map((inc) => (
                  <Link
                    key={inc.id}
                    href={`/incidents/${inc.id}`}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      padding: "10px 12px",
                      borderRadius: "12px",
                      border: "1px solid var(--border)",
                      textDecoration: "none",
                      color: "inherit",
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                      <span
                        className="kpi-icon-circle"
                        style={{ width: "32px", height: "32px", background: "#fee2e2", color: "#dc2626", fontSize: "0.85rem" }}
                      >
                        ▲
                      </span>
                      <div>
                        <strong style={{ fontSize: "0.9rem" }}>{inc.reference_code}</strong>
                        <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
                          {inc.road_name ?? "Road Segment"} • {inc.severity}
                        </div>
                      </div>
                    </div>
                    <span className="badge" style={{ background: "#fee2e2", color: "#b91c1c" }}>
                      {inc.status}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="community-banner">
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <div style={{ width: "44px", height: "44px", borderRadius: "12px", background: "rgba(20, 83, 45, 0.12)", display: "grid", placeItems: "center", flexShrink: 0 }}>
                <HeartHandshake size={24} color="#14532d" />
              </div>
              <div>
                <strong style={{ display: "block", fontSize: "0.95rem" }}>
                  Let&apos;s build a safer Sri Lanka together
                </strong>
                <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                  Your report can make a difference.
                </span>
              </div>
            </div>
            <Link href="/report" className="btn-primary">
              Get Started <ArrowRight size={15} />
            </Link>
          </div>
        </aside>
      </section>
    </AppShell>
  );
}

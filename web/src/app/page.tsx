"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock,
  Droplets,
  HeartHandshake,
  Megaphone,
  Search,
  Tag,
  TrendingUp,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { MapView } from "@/components/MapView";
import { useLocale } from "@/i18n/LocaleProvider";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";
import { SAMPLE_INCIDENTS, getStoredPreviewReports } from "@/lib/previewData";

export default function HomePage() {
  const { t } = useLocale();
  const [incidents, setIncidents] = useState<PublicIncidentPin[]>([]);
  const [usingPreview, setUsingPreview] = useState(false);
  const [filter, setFilter] = useState<string>("All");
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    let active = true;
    const load = () => {
      void fetchPublicIncidents().then((live) => {
        if (!active) return;
        const local = getStoredPreviewReports();
        if (live.length > 0) {
          setIncidents([...local, ...live]);
          setUsingPreview(false);
        } else {
          setIncidents([...local, ...SAMPLE_INCIDENTS]);
          setUsingPreview(true);
        }
      });
    };
    load();
    window.addEventListener("apepura-reports-change", load);
    return () => {
      active = false;
      window.removeEventListener("apepura-reports-change", load);
    };
  }, []);

  const filteredIncidents = useMemo(() => {
    return incidents.filter((inc) => {
      const cat = inc.category_code.toLowerCase();
      if (filter === "Road Damage" && !cat.includes("road")) return false;
      if (filter === "Flooding" && !cat.includes("flood") && !cat.includes("drain")) return false;
      if (
        filter === "Other" &&
        (cat.includes("road") || cat.includes("flood") || cat.includes("drain"))
      ) {
        return false;
      }
      if (searchQuery.trim()) {
        const q = searchQuery.trim().toLowerCase();
        const hay = `${inc.reference_code} ${inc.road_name ?? ""} ${inc.adm3_pcode ?? ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [incidents, filter, searchQuery]);

  const resolvedCount = incidents.filter((i) => i.status === "RESOLVED").length;
  const openCount = incidents.length - resolvedCount;

  const statusStyle = (status: string) => {
    if (status === "RESOLVED") return { bg: "#dcfce7", fg: "#166534" };
    if (status === "VERIFIED" || status === "TRIAGED") return { bg: "#fef3c7", fg: "#92400e" };
    return { bg: "#fee2e2", fg: "#b91c1c" };
  };

  return (
    <AppShell>
      <section className="hero-banner">
        <div className="hero-inner">
          <div>
            <h1 className="hero-title">{t.home.heroTitle}</h1>
            <p className="hero-sub">{t.home.heroSub}</p>
          </div>
          <Link href="/report" className="btn-primary">
            {t.nav.reportIssue} &rarr;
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
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t.home.searchPlaceholder}
                aria-label={t.home.searchPlaceholder}
              />
            </div>
            {[
              { key: "All", label: t.home.filterAll, icon: null },
              { key: "Road Damage", label: t.home.filterRoad, icon: <AlertTriangle size={13} color="#d97706" /> },
              { key: "Flooding", label: t.home.filterFlood, icon: <Droplets size={13} color="#2563eb" /> },
              { key: "Other", label: t.home.filterOther, icon: <Tag size={13} /> },
            ].map((pill) => (
              <button
                key={pill.key}
                type="button"
                onClick={() => setFilter(pill.key)}
                className={filter === pill.key ? "filter-pill filter-pill-active" : "filter-pill"}
              >
                {pill.icon}
                {pill.label}
              </button>
            ))}
          </div>
          <MapView incidents={filteredIncidents} />
        </div>

        <aside style={{ display: "grid", gap: "16px" }}>
          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#fee2e2", color: "#dc2626" }}>
                <AlertTriangle size={18} />
              </div>
              <div className="kpi-value">{incidents.length}</div>
              <div className="kpi-label">{t.home.totalReports}</div>
              <div className="kpi-trend" style={{ color: "#dc2626" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+12%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dcfce7", color: "#15803d" }}>
                <CheckCircle2 size={18} />
              </div>
              <div className="kpi-value">{resolvedCount}</div>
              <div className="kpi-label">{t.home.resolved}</div>
              <div className="kpi-trend" style={{ color: "#15803d" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+8%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dbeafe", color: "#2563eb" }}>
                <Clock size={18} />
              </div>
              <div className="kpi-value">{openCount}</div>
              <div className="kpi-label">{t.home.open}</div>
              <div className="kpi-trend" style={{ color: "#2563eb" }}>
                <TrendingUp size={12} style={{ display: "inline", marginRight: 3 }} />+4%
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#ede9fe", color: "#6d28d9" }}>
                <Users size={18} />
              </div>
              <div className="kpi-value">1.2K+</div>
              <div className="kpi-label">{t.home.contributors}</div>
            </div>
          </div>

          <div className="card">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: "14px",
                gap: "8px",
              }}
            >
              <h2 style={{ margin: 0, fontSize: "1.05rem", display: "flex", alignItems: "center", gap: "8px" }}>
                <Megaphone size={18} color="#14532d" /> {t.home.nearbyTitle}
                {usingPreview && <span className="preview-chip">{t.home.previewData}</span>}
              </h2>
              <Link
                href="/my-reports"
                style={{ fontSize: "0.85rem", color: "var(--primary)", textDecoration: "none", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: "4px" }}
              >
                {t.home.viewAll} <ArrowRight size={14} />
              </Link>
            </div>
            {filteredIncidents.length === 0 ? (
              <div style={{ padding: "14px 12px", borderRadius: "12px", background: "#f8fafc", border: "1px dashed var(--border)", display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
                <span style={{ color: "var(--muted)", fontSize: "0.88rem" }}>{t.home.noMatch}</span>
                <button
                  type="button"
                  onClick={() => {
                    setFilter("All");
                    setSearchQuery("");
                  }}
                  style={{ border: "none", background: "none", fontSize: "0.82rem", fontWeight: 600, color: "var(--primary)", cursor: "pointer" }}
                >
                  {t.home.clearFilter}
                </button>
              </div>
            ) : (
              <div style={{ display: "grid", gap: "10px" }}>
                {filteredIncidents.slice(0, 4).map((inc) => {
                  const s = statusStyle(inc.status);
                  return (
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
                          style={{ width: "32px", height: "32px", margin: 0, background: s.bg, color: s.fg }}
                        >
                          {inc.category_code.toLowerCase().includes("flood") || inc.category_code.toLowerCase().includes("drain") ? <Droplets size={15} /> : <AlertTriangle size={15} />}
                        </span>
                        <div>
                          <strong style={{ fontSize: "0.9rem" }}>{inc.road_name ?? inc.reference_code}</strong>
                          <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap", marginTop: "3px", fontSize: "0.76rem", color: "var(--muted)" }}>
                            <span>{inc.reference_code}</span>
                            <span style={{ padding: "1px 7px", borderRadius: "6px", background: "#f1f5f9", color: "#334155", fontWeight: 600 }}>
                              {inc.severity}
                            </span>
                            <span>{Math.round(inc.reliability_score * 100)}% reliable</span>
                          </div>
                        </div>
                      </div>
                      <span className="badge" style={{ background: s.bg, color: s.fg }}>
                        {inc.status}
                      </span>
                    </Link>
                  );
                })}
              </div>
            )}
          </div>

          <div className="community-banner">
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <div style={{ width: "44px", height: "44px", borderRadius: "12px", background: "rgba(20, 83, 45, 0.12)", display: "grid", placeItems: "center", flexShrink: 0 }}>
                <HeartHandshake size={24} color="#14532d" />
              </div>
              <div>
                <strong style={{ display: "block", fontSize: "0.95rem" }}>{t.home.ctaTitle}</strong>
                <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>{t.home.ctaSub}</span>
              </div>
            </div>
            <Link href="/report" className="btn-primary">
              {t.home.getStarted} <ArrowRight size={15} />
            </Link>
          </div>
        </aside>
      </section>
    </AppShell>
  );
}

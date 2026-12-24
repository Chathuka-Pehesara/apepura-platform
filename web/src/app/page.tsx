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
        <div className="bento-left-col">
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

          <div className="cta-card-modern">
            <div style={{ display: "flex", alignItems: "center", gap: "14px", minWidth: 0 }}>
              <span className="cta-icon-glass">
                <HeartHandshake size={23} strokeWidth={2.2} />
              </span>
              <div style={{ minWidth: 0 }}>
                <strong style={{ display: "block", fontSize: "1.05rem", fontWeight: 800, letterSpacing: "-0.01em" }}>
                  {t.home.ctaTitle}
                </strong>
                <span style={{ fontSize: "0.86rem", color: "#64748b" }}>
                  {t.home.ctaSub}
                </span>
              </div>
            </div>
            <Link href="/report" className="cta-btn-white">
              {t.home.getStarted} <ArrowRight size={15} />
            </Link>
          </div>
        </div>

        <aside style={{ display: "grid", gap: "16px", alignContent: "start" }}>
          <div className="kpi-grid-modern">
            <div className="kpi-tile">
              <div className="kpi-tile-top">
                <span className="icon-squircle icon-red">
                  <AlertTriangle size={18} strokeWidth={2.2} />
                </span>
                <span className="kpi-tile-trend" style={{ background: "#fef2f2", color: "#dc2626" }}>
                  <TrendingUp size={11} /> +12%
                </span>
              </div>
              <div>
                <div className="kpi-tile-value">{incidents.length}</div>
                <div className="kpi-tile-label">{t.home.totalReports}</div>
              </div>
            </div>

            <div className="kpi-tile">
              <div className="kpi-tile-top">
                <span className="icon-squircle icon-green">
                  <CheckCircle2 size={18} strokeWidth={2.2} />
                </span>
                <span className="kpi-tile-trend" style={{ background: "#f0fdf4", color: "#15803d" }}>
                  <TrendingUp size={11} /> +8%
                </span>
              </div>
              <div>
                <div className="kpi-tile-value">{resolvedCount}</div>
                <div className="kpi-tile-label">{t.home.resolved}</div>
              </div>
            </div>

            <div className="kpi-tile">
              <div className="kpi-tile-top">
                <span className="icon-squircle icon-blue">
                  <Clock size={18} strokeWidth={2.2} />
                </span>
                <span className="kpi-tile-trend" style={{ background: "#eff6ff", color: "#2563eb" }}>
                  <TrendingUp size={11} /> +4%
                </span>
              </div>
              <div>
                <div className="kpi-tile-value">{openCount}</div>
                <div className="kpi-tile-label">{t.home.open}</div>
              </div>
            </div>

            <div className="kpi-tile">
              <div className="kpi-tile-top">
                <span className="icon-squircle icon-violet">
                  <Users size={18} strokeWidth={2.2} />
                </span>
              </div>
              <div>
                <div className="kpi-tile-value">1.2K+</div>
                <div className="kpi-tile-label">{t.home.contributors}</div>
              </div>
            </div>
          </div>

          <div className="incidents-panel">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: "14px",
                gap: "8px",
                flexWrap: "wrap",
              }}
            >
              <h2 style={{ margin: 0, fontSize: "1.02rem", display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
                <span className="icon-squircle icon-squircle-sm icon-green">
                  <Megaphone size={16} strokeWidth={2.2} />
                </span>
                <span>{t.home.nearbyTitle}</span>
                {usingPreview && <span className="preview-chip">{t.home.previewData}</span>}
              </h2>
              <Link
                href="/my-reports"
                style={{ fontSize: "0.84rem", color: "var(--primary)", textDecoration: "none", fontWeight: 700, display: "inline-flex", alignItems: "center", gap: "4px" }}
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
                  const isFlood =
                    inc.category_code.toLowerCase().includes("flood") ||
                    inc.category_code.toLowerCase().includes("drain");
                  const iconClass =
                    inc.status === "RESOLVED"
                      ? "icon-green"
                      : isFlood
                        ? "icon-blue"
                        : inc.status === "VERIFIED" || inc.status === "TRIAGED"
                          ? "icon-amber"
                          : "icon-red";
                  return (
                    <Link
                      key={inc.id}
                      href={`/incidents/${inc.id}`}
                      className="incident-row-card"
                      style={{ ["--stripe-color" as string]: s.fg }}
                    >
                      <div style={{ display: "flex", alignItems: "center", gap: "12px", minWidth: 0 }}>
                        <span className={`icon-squircle icon-squircle-sm ${iconClass}`}>
                          {isFlood ? (
                            <Droplets size={16} strokeWidth={2.2} />
                          ) : inc.status === "RESOLVED" ? (
                            <CheckCircle2 size={16} strokeWidth={2.2} />
                          ) : (
                            <AlertTriangle size={16} strokeWidth={2.2} />
                          )}
                        </span>
                        <div style={{ minWidth: 0 }}>
                          <strong style={{ fontSize: "0.9rem", display: "block", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                            {inc.road_name ?? inc.reference_code}
                          </strong>
                          <div style={{ display: "flex", alignItems: "center", gap: "6px", flexWrap: "wrap", marginTop: "3px", fontSize: "0.75rem", color: "var(--muted)" }}>
                            <span>{inc.reference_code}</span>
                            <span style={{ padding: "1px 6px", borderRadius: "6px", background: "#f1f5f9", color: "#334155", fontWeight: 700 }}>
                              {inc.severity}
                            </span>
                            <span>{Math.round(inc.reliability_score * 100)}% reliable</span>
                          </div>
                        </div>
                      </div>
                      <span className="badge" style={{ background: s.bg, color: s.fg, flexShrink: 0 }}>
                        {inc.status}
                      </span>
                    </Link>
                  );
                })}
              </div>
            )}
          </div>

        </aside>
      </section>
    </AppShell>
  );
}

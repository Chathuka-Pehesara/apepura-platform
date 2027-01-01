"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  Clock,
  Download,
  Lock,
  PenSquare,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { HoldToConfirmButton } from "@/components/MotionControls";
import { useLocale } from "@/i18n/LocaleProvider";
import { saveSession, useAuthSession } from "@/lib/auth";
import { getStoredPreviewReports } from "@/lib/previewData";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";
const PAGE_SIZE = 5;

interface MyReportRow {
  id: string;
  incident_id: string;
  reference_code: string;
  label: string;
  status: string;
  created_at: string;
  severity?: string;
}

interface BackendMyReport {
  report_id: string;
  incident_id: string;
  reference_code: string;
  category_code: string;
  status: string;
  created_at: string;
}

export default function MyReportsAndPrivacyPage() {
  const { user, isAuthenticated } = useAuthSession();
  const { t } = useLocale();
  const [rows, setRows] = useState<MyReportRow[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionMsg, setActionMsg] = useState<string | null>(null);
  const [removingId, setRemovingId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [pdpaStatus, setPdpaStatus] = useState<string | null>(null);
  const userId = user?.id;
  const accessToken = user?.accessToken;
  const isPreview = user?.isPreview ?? false;

  useEffect(() => {
    if (!isAuthenticated || !user) {
      setRows([]);
      return;
    }

    if (user.isPreview || !user.accessToken) {
      const local = getStoredPreviewReports().map((r) => ({
        id: r.id,
        incident_id: r.id,
        reference_code: r.reference_code,
        label: r.road_name ?? r.category_code,
        status: r.status,
        severity: r.severity,
        created_at: r.created_at,
      }));
      setRows(local);
      setLoadError(null);
      setPage(1);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setLoadError(null);
    fetch(`${API_BASE}/reports/mine`, {
      headers: { Authorization: `Bearer ${user.accessToken}` },
      cache: "no-store",
    })
      .then(async (res) => {
        if (cancelled) return;
        if (res.status === 401) {
          saveSession(null);
          setLoadError("Your session expired. Please sign in again.");
          return;
        }
        if (!res.ok) {
          setLoadError("Could not load your reports right now.");
          return;
        }
        const data = (await res.json()) as BackendMyReport[];
        const mapped: MyReportRow[] = data
          .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
          .map((item) => ({
            id: item.report_id,
            incident_id: item.incident_id,
            reference_code: item.reference_code,
            label: item.category_code.replaceAll("_", " "),
            status: item.status,
            created_at: item.created_at,
          }));
        setRows(mapped);
        setPage(1);
      })
      .catch(() => {
        if (!cancelled) setLoadError("Could not connect to the backend service.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [isAuthenticated, userId, accessToken, isPreview]);

  const totalPages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  const safePage = Math.min(page, totalPages);
  const startIdx = (safePage - 1) * PAGE_SIZE;
  const pagedRows = rows.slice(startIdx, startIdx + PAGE_SIZE);

  const verifiedCount = rows.filter((i) => i.status === "VERIFIED" || i.status === "RESOLVED").length;
  const openCount = rows.length - verifiedCount;

  async function triggerPdpa(endpoint: "pdpa-export" | "pdpa-erasure") {
    if (!isAuthenticated) {
      setPdpaStatus("Please sign in to manage your privacy rights.");
      return;
    }
    if (user?.isPreview) {
      setPdpaStatus(`Preview request recorded for ${user.identifier} (${endpoint}).`);
      return;
    }
    try {
      const headers: Record<string, string> = {};
      if (user?.accessToken) headers.Authorization = `Bearer ${user.accessToken}`;
      const res = await fetch(`${API_BASE}/users/me/${endpoint}`, { method: "POST", headers });
      setPdpaStatus(
        res.ok ? `Request submitted (${endpoint}).` : "Please sign in to manage your privacy rights."
      );
    } catch {
      setPdpaStatus("Could not reach the service right now.");
    }
  }

  async function handleDeleteResolved(reportId: string, refCode: string) {
    if (!user?.accessToken) return;
    setLoadError(null);
    setActionMsg(null);
    const snapshot = rows;
    // Animate row out immediately for instant feedback
    setRemovingId(reportId);
    window.setTimeout(() => {
      setRows((prev) => prev.filter((r) => r.id !== reportId));
      setRemovingId(null);
    }, 220);

    try {
      const res = await fetch(`${API_BASE}/reports/${reportId}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${user.accessToken}` },
      });
      if (res.status === 204 || res.ok) {
        setActionMsg(`${refCode} — ${t.motion.deletedMsg}`);
      } else if (res.status === 401) {
        setRows(snapshot);
        setRemovingId(null);
        saveSession(null);
      } else {
        setRows(snapshot);
        setRemovingId(null);
        const err = (await res.json().catch(() => ({}))) as { detail?: string };
        setLoadError(err.detail ?? t.motion.deleteErrorMsg);
      }
    } catch {
      setRows(snapshot);
      setRemovingId(null);
      setLoadError(t.motion.deleteErrorMsg);
    }
  }

  return (
    <AppShell>
      {!isAuthenticated ? (
        <div style={{ maxWidth: "560px", margin: "40px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#f1f5f9", color: "var(--primary)" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>{t.myReports.signInTitle}</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              {t.myReports.signInSub}
            </p>
            <Link href="/login?tab=login" className="btn-primary">
              {t.nav.signIn} / {t.login.tabRegister}
            </Link>
          </div>
        </div>
      ) : (
        <div style={{ display: "grid", gap: "20px", width: "100%" }}>
          {/* Top Header */}
          <div
            className="card"
            style={{
              padding: "22px 26px",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              flexWrap: "wrap",
              gap: "14px",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "14px" }}>
              <span
                className="icon-squircle icon-green"
                style={{ width: "44px", height: "44px" }}
              >
                <ClipboardList size={20} />
              </span>
              <div>
                <h1 style={{ margin: 0, fontSize: "1.5rem" }}>{t.myReports.title}</h1>
                <p style={{ margin: "2px 0 0", fontSize: "0.88rem", color: "var(--muted)" }}>
                  Signed in as <strong>{user?.name}</strong> ({user?.identifier})
                </p>
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
              {user?.isPreview && <span className="preview-chip">Preview Activity</span>}
              <Link href="/report" className="btn-primary">
                <PenSquare size={15} /> {t.nav.reportIssue}
              </Link>
            </div>
          </div>

          {/* Stats Strip */}
          <div className="metric-grid-4">
            <div className="metric-card">
              <span className="icon-squircle icon-blue">
                <ClipboardList size={18} />
              </span>
              <div>
                <div className="metric-value">{rows.length}</div>
                <div className="metric-label">{t.myReports.statSubmitted}</div>
              </div>
            </div>
            <div className="metric-card">
              <span className="icon-squircle icon-green">
                <CheckCircle2 size={18} />
              </span>
              <div>
                <div className="metric-value">{verifiedCount}</div>
                <div className="metric-label">{t.myReports.statVerified}</div>
              </div>
            </div>
            <div className="metric-card">
              <span className="icon-squircle icon-amber">
                <Clock size={18} />
              </span>
              <div>
                <div className="metric-value">{openCount}</div>
                <div className="metric-label">{t.myReports.statInProgress}</div>
              </div>
            </div>
            <div className="metric-card">
              <span className="icon-squircle icon-violet">
                <ShieldCheck size={18} />
              </span>
              <div>
                <div className="metric-value">{t.myReports.privateValue}</div>
                <div className="metric-label">{t.myReports.statVisibility}</div>
              </div>
            </div>
          </div>

          {/* Main 2-Column Content */}
          <div className="myreports-layout">
            <div className="card" style={{ padding: "24px", overflowX: "auto", display: "grid", gap: "16px" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "8px" }}>
                <h2 style={{ margin: 0, fontSize: "1.1rem" }}>{t.myReports.tableTitle}</h2>
                <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                  {t.myReports.showing} {rows.length === 0 ? 0 : startIdx + 1}–{Math.min(startIdx + PAGE_SIZE, rows.length)} {t.myReports.of} {rows.length}
                </span>
              </div>

              {actionMsg && (
                <div
                  style={{
                    padding: "10px 14px",
                    borderRadius: "10px",
                    background: "#f0fdf4",
                    border: "1px solid #bbf7d0",
                    color: "#166534",
                    fontSize: "0.86rem",
                    fontWeight: 500,
                    display: "flex",
                    alignItems: "center",
                    gap: "8px",
                  }}
                >
                  <CheckCircle2 size={15} />
                  <span>{actionMsg}</span>
                </div>
              )}

              {loading ? (
                <div style={{ padding: "24px", textAlign: "center", color: "var(--muted)", fontSize: "0.9rem" }}>
                  {t.myReports.loading}
                </div>
              ) : loadError ? (
                <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#fef2f2", color: "#991b1b", fontSize: "0.88rem" }}>
                  {loadError}
                </div>
              ) : rows.length === 0 ? (
                <div style={{ padding: "28px 18px", textAlign: "center", borderRadius: "14px", background: "#f8fafc", border: "1px dashed #cbd5e1", display: "grid", gap: "10px", justifyItems: "center" }}>
                  <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>
                    {t.myReports.empty}
                  </p>
                  <Link href="/report" className="btn-primary">
                    <PenSquare size={14} /> {t.nav.reportIssue}
                  </Link>
                </div>
              ) : (
                <>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>{t.myReports.colRef}</th>
                        <th>{t.myReports.colCategory}</th>
                        <th>{t.myReports.colStatus}</th>
                        <th>{t.myReports.colSubmitted}</th>
                        <th>{t.myReports.colAction}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {pagedRows.map((inc) => {
                        const catKey = inc.label.replaceAll(" ", "_").toUpperCase() as keyof typeof t.common.category;
                        const statusKey = inc.status as keyof typeof t.common.status;
                        const isRemoving = removingId === inc.id;
                        return (
                          <tr
                            key={inc.id}
                            style={{
                              opacity: isRemoving ? 0 : 1,
                              transform: isRemoving ? "translateX(12px)" : "translateX(0)",
                              transition: "opacity 220ms ease, transform 220ms ease",
                            }}
                          >
                            <td style={{ whiteSpace: "nowrap" }}><strong>{inc.reference_code}</strong></td>
                            <td>{t.common.category[catKey] ?? inc.label}</td>
                            <td><span className="badge">{t.common.status[statusKey] ?? inc.status}</span></td>
                            <td style={{ color: "var(--muted)", fontSize: "0.82rem", whiteSpace: "nowrap" }}>
                              {new Date(inc.created_at).toLocaleDateString()}
                            </td>
                            <td>
                              <div className="table-action-row">
                                <Link
                                  href={`/incidents/${inc.incident_id}`}
                                  className="btn-outline"
                                  style={{ padding: "5px 10px", fontSize: "0.78rem", whiteSpace: "nowrap" }}
                                >
                                  {t.myReports.viewPhotos}
                                </Link>
                                {inc.status.toUpperCase() === "RESOLVED" && (
                                  <HoldToConfirmButton
                                    label={t.motion.holdToDelete}
                                    holdingLabel={t.motion.keepHolding}
                                    tone="danger"
                                    durationMs={750}
                                    icon={<Trash2 size={13} />}
                                    onConfirm={() => handleDeleteResolved(inc.id, inc.reference_code)}
                                  />
                                )}
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>

                  <div className="pagination-bar">
                    <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                      {t.myReports.pageLabel} {safePage} {t.myReports.of} {totalPages} ({PAGE_SIZE} {t.myReports.maxPerPage})
                    </span>
                    <div style={{ display: "flex", gap: "8px" }}>
                      <button
                        type="button"
                        className="btn-outline"
                        disabled={safePage <= 1}
                        onClick={() => setPage((p) => Math.max(1, p - 1))}
                      >
                        <ChevronLeft size={14} /> {t.myReports.prev}
                      </button>
                      <button
                        type="button"
                        className="btn-outline"
                        disabled={safePage >= totalPages}
                        onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                      >
                        {t.myReports.next} <ChevronRight size={14} />
                      </button>
                    </div>
                  </div>
                </>
              )}
            </div>

            <aside className="myreports-side">
              <div className="card" style={{ padding: "24px", display: "grid", gap: "12px" }}>
                <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                  <span className="icon-squircle icon-squircle-sm icon-green">
                    <Lock size={16} />
                  </span>
                  <h2 style={{ margin: 0, fontSize: "1.05rem" }}>{t.myReports.pdpaTitle}</h2>
                </div>
                <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.84rem", lineHeight: 1.55 }}>
                  {t.myReports.pdpaSub}
                </p>
                <div style={{ display: "grid", gap: "10px", marginTop: "4px" }}>
                  <button type="button" className="btn-outline" style={{ justifyContent: "center" }} onClick={() => triggerPdpa("pdpa-export")}>
                    <Download size={14} /> {t.myReports.exportData}
                  </button>
                  <button type="button" className="btn-danger-outline" style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", gap: "6px" }} onClick={() => triggerPdpa("pdpa-erasure")}>
                    <Trash2 size={14} /> {t.myReports.eraseAccount}
                  </button>
                </div>
                {pdpaStatus && (
                  <p style={{ margin: 0, padding: "10px 12px", borderRadius: "10px", background: "#f1f5f9", fontSize: "0.84rem" }}>
                    {pdpaStatus}
                  </p>
                )}
              </div>
            </aside>
          </div>
        </div>
      )}
    </AppShell>
  );
}

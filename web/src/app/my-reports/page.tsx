"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  CheckCircle2,
  ClipboardList,
  Clock,
  Download,
  Lock,
  PenSquare,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useLocale } from "@/i18n/LocaleProvider";
import { useAuthSession } from "@/lib/auth";
import { SAMPLE_INCIDENTS, getStoredPreviewReports } from "@/lib/previewData";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function MyReportsAndPrivacyPage() {
  const { user, isAuthenticated } = useAuthSession();
  const { t } = useLocale();
  const [pdpaStatus, setPdpaStatus] = useState<string | null>(null);
  const [savedReports, setSavedReports] = useState(() => getStoredPreviewReports());

  useEffect(() => {
    const sync = () => setSavedReports(getStoredPreviewReports());
    sync();
    window.addEventListener("apepura-reports-change", sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("apepura-reports-change", sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  const myItems = [...savedReports, ...SAMPLE_INCIDENTS.slice(0, 3)];
  const verifiedCount = myItems.filter((i) => i.status === "VERIFIED" || i.status === "RESOLVED").length;
  const openCount = myItems.length - verifiedCount;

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
                className="kpi-icon-circle"
                style={{ width: "44px", height: "44px", margin: 0, background: "#dcfce7", color: "#14532d" }}
              >
                <ClipboardList size={22} />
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
          <div className="myreports-stats">
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#e0f2fe", color: "#0369a1" }}>
                <ClipboardList size={18} />
              </div>
              <div className="kpi-value">{myItems.length}</div>
              <div className="kpi-label">Submitted Reports</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dcfce7", color: "#15803d" }}>
                <CheckCircle2 size={18} />
              </div>
              <div className="kpi-value">{verifiedCount}</div>
              <div className="kpi-label">Verified</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#fef3c7", color: "#92400e" }}>
                <Clock size={18} />
              </div>
              <div className="kpi-value">{openCount}</div>
              <div className="kpi-label">In Progress</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#ede9fe", color: "#6d28d9" }}>
                <ShieldCheck size={18} />
              </div>
              <div className="kpi-value">Private</div>
              <div className="kpi-label">Account Visibility</div>
            </div>
          </div>

          {/* Main 2-Column Content */}
          <div className="myreports-layout">
            <div className="card" style={{ padding: "24px", overflowX: "auto" }}>
              <h2 style={{ margin: "0 0 14px", fontSize: "1.1rem" }}>Recent Reports</h2>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Reference</th>
                    <th>Location</th>
                    <th>Severity</th>
                    <th>Status</th>
                    <th>Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {myItems.map((inc) => (
                    <tr key={inc.id}>
                      <td><strong>{inc.reference_code}</strong></td>
                      <td>{inc.road_name}</td>
                      <td>
                        <span style={{ padding: "2px 8px", borderRadius: "6px", background: "#f1f5f9", fontSize: "0.78rem", fontWeight: 600 }}>
                          {inc.severity}
                        </span>
                      </td>
                      <td><span className="badge">{inc.status}</span></td>
                      <td>{Math.round(inc.reliability_score * 100)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <aside className="myreports-side">
              <div className="card" style={{ padding: "24px", display: "grid", gap: "12px" }}>
                <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                  <span className="kpi-icon-circle" style={{ margin: 0, width: "36px", height: "36px", background: "#dcfce7", color: "#14532d" }}>
                    <Lock size={17} />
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

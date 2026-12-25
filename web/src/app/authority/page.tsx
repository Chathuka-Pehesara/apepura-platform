"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Building2, CheckCircle2, Clock, Lock, MapPin, ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";
import { useAuthSession } from "@/lib/auth";

interface AuthorityQueueRow extends PublicIncidentPin {
  orgCode: string;
  officialNote: string;
}

export default function AuthorityDashboardPage() {
  const { user, isStaff, ready } = useAuthSession();
  const [orgFilter, setOrgFilter] = useState("ALL");
  const [items, setItems] = useState<AuthorityQueueRow[]>([]);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    void fetchPublicIncidents().then((live) => {
      setItems(
        live.map((inc, idx) => ({
          ...inc,
          orgCode: idx % 2 === 0 ? "RDA-HQ" : "PRDA-WP",
          officialNote: "",
        }))
      );
    });
  }, []);

  const visible = items.filter((item) => orgFilter === "ALL" || item.orgCode === orgFilter);
  const resolvedCount = visible.filter((i) => i.status === "RESOLVED").length;
  const openCount = visible.length - resolvedCount;

  function updateItemStatus(id: string, nextStatus: string) {
    setItems((prev) =>
      prev.map((item) =>
        item.id === id
          ? {
              ...item,
              status: nextStatus,
              officialNote:
                nextStatus === "RESOLVED"
                  ? "Repair completed by field crew."
                  : "Assigned to maintenance team.",
            }
          : item
      )
    );
    setNotice(`Updated status to ${nextStatus}.`);
  }

  return (
    <AppShell>
      {!ready ? null : !isStaff ? (
        <div style={{ maxWidth: "560px", margin: "40px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#fee2e2", color: "#b91c1c" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>Authority Access Required</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              Sign in with an authorized Authority Representative or Administrator account to view your assigned queue.
            </p>
            <Link href="/login?tab=login" className="btn-primary">
              Sign In
            </Link>
          </div>
        </div>
      ) : (
        <div style={{ display: "grid", gap: "20px", width: "100%" }}>
          <div className="card" style={{ padding: "22px 26px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "14px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <span className="kpi-icon-circle" style={{ margin: 0, width: "44px", height: "44px", background: "#dcfce7", color: "#14532d" }}>
                <Building2 size={22} />
              </span>
              <div>
                <h1 style={{ margin: 0, fontSize: "1.45rem" }}>Authority Operations Dashboard</h1>
                <p style={{ margin: "2px 0 0", fontSize: "0.86rem", color: "var(--muted)" }}>
                  Signed in as <strong>{user?.name}</strong> — Jurisdiction-scoped work queue (no citizen PII exposed)
                </p>
              </div>
            </div>
            <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
              <select
                value={orgFilter}
                onChange={(e) => setOrgFilter(e.target.value)}
                aria-label="Filter by authority organization"
                style={{ padding: "8px 12px", borderRadius: "10px", border: "1px solid var(--border)", background: "#fff" }}
              >
                <option value="ALL">All Jurisdictions</option>
                <option value="RDA-HQ">RDA-HQ (National)</option>
                <option value="PRDA-WP">PRDA-WP (Western Province)</option>
              </select>
              <Link href="/authority/analytics" className="btn-outline">
                View SLA Analytics
              </Link>
            </div>
          </div>

          <div className="myreports-stats">
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#e0f2fe", color: "#0369a1" }}><MapPin size={18} /></div>
              <div className="kpi-value">{visible.length}</div>
              <div className="kpi-label">Assigned Issues</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#fef3c7", color: "#92400e" }}><Clock size={18} /></div>
              <div className="kpi-value">{openCount}</div>
              <div className="kpi-label">Open Queue</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dcfce7", color: "#15803d" }}><CheckCircle2 size={18} /></div>
              <div className="kpi-value">{resolvedCount}</div>
              <div className="kpi-label">Resolved</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#ede9fe", color: "#6d28d9" }}><ShieldCheck size={18} /></div>
              <div className="kpi-value">18.5h</div>
              <div className="kpi-label">Avg Resolution Time</div>
            </div>
          </div>

          {notice && (
            <div style={{ padding: "11px 14px", borderRadius: "10px", background: "#f0fdf4", color: "#166534", fontSize: "0.86rem", fontWeight: 500 }}>
              {notice}
            </div>
          )}

          <div className="card" style={{ padding: "24px", overflowX: "auto" }}>
            <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Assigned Priority Queue</h2>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Reference</th>
                  <th>Organization</th>
                  <th>Road Segment</th>
                  <th>Severity</th>
                  <th>Status</th>
                  <th>Update</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((inc) => (
                  <tr key={inc.id}>
                    <td><strong>{inc.reference_code}</strong></td>
                    <td><code>{inc.orgCode}</code></td>
                    <td>{inc.road_name}</td>
                    <td>{inc.severity}</td>
                    <td><span className="badge">{inc.status}</span></td>
                    <td style={{ display: "flex", gap: "8px" }}>
                      <button type="button" className="btn-outline" onClick={() => updateItemStatus(inc.id, "IN_PROGRESS")}>
                        Start Work
                      </button>
                      <button type="button" className="btn-outline" onClick={() => updateItemStatus(inc.id, "RESOLVED")}>
                        Mark Resolved
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </AppShell>
  );
}

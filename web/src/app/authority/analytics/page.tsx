"use client";

import Link from "next/link";
import { BarChart3, Clock, Lock, MapPin, TrendingUp } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { AdvisoryPanel } from "@/features/map/advisories/AdvisoryPanel";
import { useAuthSession } from "@/lib/auth";

const CORRIDOR_STATS = [
  { road: "A1 (Colombo to Kandy)", total: 18, resolved: 11, avgAckHours: 4.2, avgResolveHours: 19.5 },
  { road: "A2 (Colombo to Galle)", total: 14, resolved: 10, avgAckHours: 3.1, avgResolveHours: 16.0 },
  { road: "A9 (Kandy to Jaffna)", total: 9, resolved: 5, avgAckHours: 5.8, avgResolveHours: 24.0 },
  { road: "C-Class (Western Prov.)", total: 7, resolved: 4, avgAckHours: 6.4, avgResolveHours: 28.2 },
];

export default function AuthorityAnalyticsPage() {
  const { isStaff, ready } = useAuthSession();

  return (
    <AppShell>
      {!ready ? null : !isStaff ? (
        <div style={{ maxWidth: "560px", margin: "40px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#fee2e2", color: "#b91c1c" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>Authorized Access Only</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              Institutional SLA analytics are scoped to authorized authority teams and administrators.
            </p>
            <Link href="/login?tab=login" className="btn-primary">Sign In</Link>
          </div>
        </div>
      ) : (
        <div style={{ display: "grid", gap: "20px", width: "100%" }}>
          <div className="card" style={{ padding: "22px 26px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <span className="kpi-icon-circle" style={{ margin: 0, width: "44px", height: "44px", background: "#dcfce7", color: "#14532d" }}>
                <BarChart3 size={22} />
              </span>
              <div>
                <h1 style={{ margin: 0, fontSize: "1.45rem" }}>SLA &amp; Corridor Analytics</h1>
                <p style={{ margin: "2px 0 0", fontSize: "0.86rem", color: "var(--muted)" }}>
                  Aggregated performance trends (k-anonymity enforced for privacy protection)
                </p>
              </div>
            </div>
            <Link href="/authority" className="btn-outline">Back to Queue</Link>
          </div>

          <div className="myreports-stats">
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#e0f2fe", color: "#0369a1" }}><Clock size={18} /></div>
              <div className="kpi-value">4.9h</div>
              <div className="kpi-label">Avg Acknowledgement (MTTA)</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#dcfce7", color: "#15803d" }}><TrendingUp size={18} /></div>
              <div className="kpi-value">21.9h</div>
              <div className="kpi-label">Avg Resolution (MTTR)</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#fef3c7", color: "#92400e" }}><MapPin size={18} /></div>
              <div className="kpi-value">48</div>
              <div className="kpi-label">Tracked Incidents</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon-circle" style={{ background: "#ede9fe", color: "#6d28d9" }}><BarChart3 size={18} /></div>
              <div className="kpi-value">62.5%</div>
              <div className="kpi-label">Resolution Rate</div>
            </div>
          </div>

          <div className="card" style={{ padding: "24px", overflowX: "auto" }}>
            <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Recurring Corridor Breakdown</h2>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Road Corridor</th>
                  <th>Total Reports</th>
                  <th>Resolved</th>
                  <th>Avg Ack (MTTA)</th>
                  <th>Avg Resolve (MTTR)</th>
                  <th>Completion</th>
                </tr>
              </thead>
              <tbody>
                {CORRIDOR_STATS.map((row) => {
                  const pct = Math.round((row.resolved / row.total) * 100);
                  return (
                    <tr key={row.road}>
                      <td><strong>{row.road}</strong></td>
                      <td>{row.total}</td>
                      <td>{row.resolved}</td>
                      <td>{row.avgAckHours}h</td>
                      <td>{row.avgResolveHours}h</td>
                      <td>
                        <div style={{ display: "flex", alignItems: "center", gap: "8px", minWidth: "130px" }}>
                          <div style={{ flex: 1, height: "8px", background: "#e2e8f0", borderRadius: "999px", overflow: "hidden" }}>
                            <div style={{ width: `${pct}%`, height: "100%", background: "#15803d", borderRadius: "999px" }} />
                          </div>
                          <span style={{ fontSize: "0.8rem", fontWeight: 600 }}>{pct}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <AdvisoryPanel />
        </div>
      )}
    </AppShell>
  );
}

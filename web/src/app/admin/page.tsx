"use client";

import { useEffect, useState } from "react";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function AdminConsolePage() {
  const [incidents, setIncidents] = useState<PublicIncidentPin[]>([]);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  useEffect(() => {
    void fetchPublicIncidents().then(setIncidents);
  }, []);

  async function transitionStatus(incidentId: string, targetStatus: string) {
    const res = await fetch(`${API_BASE}/incidents/${incidentId}/status`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target_status: targetStatus, reason: "Manual moderator triage" }),
    });
    setActionMsg(res.ok ? `Updated ${incidentId} -> ${targetStatus}` : "Moderator auth required.");
  }

  return (
    <main className="animate-in" style={{ maxWidth: "1000px", margin: "0 auto", padding: "24px" }}>
      <div className="card">
      <h1 style={{ marginTop: 0 }}>Admin &amp; Moderation Console (MVP)</h1>
      <p style={{ color: "#555" }}>
        Manual triage, duplicate management, and moderation queue (operates 100% with AI disabled).
      </p>
      {actionMsg && <p style={{ padding: "8px", background: "#eef2ff" }}>{actionMsg}</p>}

      <table style={{ width: "100%", borderCollapse: "collapse", marginTop: "16px" }}>
        <thead>
          <tr style={{ textAlign: "left", borderBottom: "1px solid #ddd" }}>
            <th>Reference</th>
            <th>Status</th>
            <th>Severity</th>
            <th>DSD</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {incidents.map((inc) => (
            <tr key={inc.id} style={{ borderBottom: "1px solid #eee" }}>
              <td>{inc.reference_code}</td>
              <td>{inc.status}</td>
              <td>{inc.severity}</td>
              <td>{inc.adm3_pcode ?? "-"}</td>
              <td style={{ display: "flex", gap: "8px", padding: "6px 0" }}>
                <button type="button" onClick={() => transitionStatus(inc.id, "TRIAGED")}>
                  Mark Triaged
                </button>
                <button type="button" onClick={() => transitionStatus(inc.id, "VERIFIED")}>
                  Verify
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </main>
  );
}

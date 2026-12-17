"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function MyReportsAndPrivacyPage() {
  const [pdpaStatus, setPdpaStatus] = useState<string | null>(null);

  async function triggerPdpa(endpoint: "pdpa-export" | "pdpa-erasure") {
    const res = await fetch(`${API_BASE}/users/me/${endpoint}`, { method: "POST" });
    setPdpaStatus(
      res.ok ? `Request submitted (${endpoint}).` : "Please sign in to manage PDPA rights."
    );
  }

  return (
    <main className="animate-in" style={{ maxWidth: "760px", margin: "0 auto", padding: "24px" }}>
      <div className="card">
      <h1 style={{ marginTop: 0 }}>My Reports &amp; Privacy Settings</h1>
      <p style={{ color: "#555" }}>
        Track your submitted road hazard reports and exercise your rights under Sri Lanka&apos;s
        Personal Data Protection Act (PDPA No. 9 of 2022).
      </p>

      <section style={{ marginTop: "24px", padding: "16px", border: "1px solid #e2e8f0", borderRadius: "8px" }}>
        <h2>PDPA Data Rights</h2>
        <div style={{ display: "flex", gap: "12px", marginTop: "12px" }}>
          <button type="button" className="btn-primary" onClick={() => triggerPdpa("pdpa-export")}>
            Export My Data
          </button>
          <button type="button" className="btn-primary" onClick={() => triggerPdpa("pdpa-erasure")}>
            Request Account Erasure
          </button>
        </div>
        {pdpaStatus && <p style={{ marginTop: "12px" }}>{pdpaStatus}</p>}
      </section>
      </div>
    </main>
  );
}

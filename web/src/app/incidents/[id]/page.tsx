"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import type { PublicIncidentPin } from "@/lib/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

interface IncidentDetail extends PublicIncidentPin {
  evidence_count: number;
  confirmation_count: number;
  is_ai_triaged: boolean;
}

export default function IncidentDetailPage() {
  const params = useParams<{ id: string }>();
  const [detail, setDetail] = useState<IncidentDetail | null>(null);
  const [confirmMsg, setConfirmMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!params?.id) return;
    void fetch(`${API_BASE}/incidents/${params.id}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => setDetail(data as IncidentDetail | null));
  }, [params?.id]);

  async function confirmStillPresent() {
    if (!params?.id) return;
    const res = await fetch(`${API_BASE}/incidents/${params.id}/confirm`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ confirmation_type: "STILL_PRESENT" }),
    });
    setConfirmMsg(res.ok ? "Confirmed!" : "Sign in required or already confirmed.");
  }

  if (!detail) {
    return <main style={{ padding: "24px" }}>Loading incident...</main>;
  }

  return (
    <main className="animate-in" style={{ maxWidth: "760px", margin: "0 auto", padding: "24px" }}>
      <div className="card">
      <h1 style={{ marginTop: 0 }}>{detail.reference_code}</h1>
      <p>
        Status: <span className="badge">{detail.status}</span> | Severity:{" "}
        <span className="badge">{detail.severity}</span> | Reliability Score:{" "}
        <strong>{detail.reliability_score}/100</strong>
      </p>
      <p>
        Road: {detail.road_name ?? "Unmapped"} | DSD: {detail.adm3_pcode ?? "Pending"}
      </p>
      <button type="button" className="btn-primary" onClick={confirmStillPresent}>
        Confirm Still Present
      </button>
      {confirmMsg && <p style={{ marginTop: "10px" }}>{confirmMsg}</p>}
      </div>
    </main>
  );
}

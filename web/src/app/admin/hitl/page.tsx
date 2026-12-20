"use client";

import { useState } from "react";
import Link from "next/link";
import { CheckCircle2, FileCheck2, Lock, XCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuthSession } from "@/lib/auth";

interface DossierItem {
  id: string;
  reference: string;
  authority: string;
  subject: string;
  status: "DRAFT_PENDING_APPROVAL" | "APPROVED_READY_TO_SEND" | "REJECTED";
  evidenceCount: number;
  confirmations: number;
}

const INITIAL_DOSSIERS: DossierItem[] = [
  {
    id: "dos-1",
    reference: "AP-2026-0101",
    authority: "Road Development Authority (RDA)",
    subject: "Deep pothole near Bambalapitiya junction on A2",
    status: "DRAFT_PENDING_APPROVAL",
    evidenceCount: 4,
    confirmations: 7,
  },
  {
    id: "dos-2",
    reference: "AP-2026-0102",
    authority: "Provincial Road Development Authority (Western)",
    subject: "Blocked roadside drain causing flooding on A1 corridor",
    status: "DRAFT_PENDING_APPROVAL",
    evidenceCount: 3,
    confirmations: 11,
  },
];

export default function AdminHitlPage() {
  const { isStaff, ready } = useAuthSession();
  const [dossiers, setDossiers] = useState(INITIAL_DOSSIERS);
  const [feedback, setFeedback] = useState<string | null>(null);

  function decide(id: string, nextStatus: DossierItem["status"]) {
    setDossiers((prev) => prev.map((d) => (d.id === id ? { ...d, status: nextStatus } : d)));
    setFeedback(
      nextStatus === "APPROVED_READY_TO_SEND"
        ? "Dossier approved and queued for dispatch."
        : "Dossier rejected and returned for editing."
    );
  }

  return (
    <AppShell>
      {!ready ? null : !isStaff ? (
        <div style={{ maxWidth: "560px", margin: "40px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#fee2e2", color: "#b91c1c" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>Restricted Access</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              Moderator or Administrator sign-in is required to approve authority dossiers.
            </p>
            <Link href="/login?tab=login" className="btn-primary">Sign In</Link>
          </div>
        </div>
      ) : (
        <div style={{ display: "grid", gap: "18px", width: "100%" }}>
          <div className="card" style={{ padding: "22px 26px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <span className="kpi-icon-circle" style={{ margin: 0, background: "#dcfce7", color: "#14532d" }}>
                <FileCheck2 size={20} />
              </span>
              <div>
                <h1 style={{ margin: 0, fontSize: "1.4rem" }}>Human Approval Queue</h1>
                <p style={{ margin: "2px 0 0", fontSize: "0.86rem", color: "var(--muted)" }}>
                  Review every drafted report before any message is sent to an authority.
                </p>
              </div>
            </div>
            <Link href="/admin" className="btn-outline">Back to Admin Console</Link>
          </div>

          {feedback && (
            <div style={{ padding: "11px 14px", borderRadius: "10px", background: "#f0fdf4", color: "#166534", fontSize: "0.86rem", fontWeight: 500 }}>
              {feedback}
            </div>
          )}

          <div style={{ display: "grid", gap: "14px" }}>
            {dossiers.map((d) => (
              <div key={d.id} className="card" style={{ padding: "22px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "16px" }}>
                <div style={{ display: "grid", gap: "5px" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
                    <strong style={{ fontSize: "1rem" }}>{d.reference}</strong>
                    <span className="preview-chip">Suggested Draft</span>
                    <span className="badge">{d.status}</span>
                  </div>
                  <div style={{ fontSize: "0.92rem", fontWeight: 600 }}>{d.subject}</div>
                  <div style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                    Proposed recipient: <strong>{d.authority}</strong> — {d.evidenceCount} photos, {d.confirmations} community confirmations
                  </div>
                </div>
                {d.status === "DRAFT_PENDING_APPROVAL" && (
                  <div style={{ display: "flex", gap: "10px" }}>
                    <button type="button" className="btn-primary" onClick={() => decide(d.id, "APPROVED_READY_TO_SEND")}>
                      <CheckCircle2 size={15} /> Approve
                    </button>
                    <button type="button" className="btn-danger-outline" style={{ display: "inline-flex", alignItems: "center", gap: "6px" }} onClick={() => decide(d.id, "REJECTED")}>
                      <XCircle size={15} /> Reject
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </AppShell>
  );
}

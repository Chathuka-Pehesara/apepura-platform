"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { CheckCircle2, FileCheck2, Lock, RefreshCw, XCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { HoldToConfirmButton, ProgressActionButton } from "@/components/MotionControls";
import { useLocale } from "@/i18n/LocaleProvider";
import { useAuthSession } from "@/lib/auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

interface DossierDraftApi {
  id: string;
  incident_id: string;
  reference_code: string;
  recipient_authority: string;
  subject: string;
  body_markdown: string;
  status: "DRAFT_PENDING_APPROVAL" | "APPROVED_READY_TO_SEND" | "REJECTED";
  created_at: string;
}

export default function AdminHitlPage() {
  const { user, isStaff, ready } = useAuthSession();
  const { t } = useLocale();
  const [dossiers, setDossiers] = useState<DossierDraftApi[]>([]);
  const [loading, setLoading] = useState(false);
  const [actingId, setActingId] = useState<string | null>(null);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [feedbackKind, setFeedbackKind] = useState<"success" | "error">("success");

  const accessToken = user?.accessToken ?? null;

  const loadPending = useCallback(async () => {
    if (!accessToken || !isStaff) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/dossiers/pending`, {
        headers: { Authorization: `Bearer ${accessToken}` },
        cache: "no-store",
      });
      if (res.ok) {
        setDossiers((await res.json()) as DossierDraftApi[]);
      } else {
        setFeedbackKind("error");
        setFeedback("Could not load pending dossiers right now.");
      }
    } catch {
      setFeedbackKind("error");
      setFeedback("Could not reach the server to load pending dossiers.");
    } finally {
      setLoading(false);
    }
  }, [accessToken, isStaff]);

  useEffect(() => {
    if (ready && isStaff && accessToken) {
      void loadPending();
    }
  }, [ready, isStaff, accessToken, loadPending]);

  async function decide(incidentId: string, action: "approve" | "reject") {
    if (!accessToken) return;
    setActingId(incidentId);
    setFeedback(null);
    try {
      const res = await fetch(`${API_BASE}/dossiers/${incidentId}/${action}`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
        body: action === "reject" ? JSON.stringify({ reason: "Returned for review by moderator." }) : undefined,
      });
      if (res.ok) {
        const updated = (await res.json()) as DossierDraftApi;
        setDossiers((prev) => prev.map((d) => (d.incident_id === incidentId ? updated : d)));
        setFeedbackKind("success");
        setFeedback(
          action === "approve"
            ? `${updated.reference_code} approved and queued for dispatch.`
            : `${updated.reference_code} rejected and returned for editing.`
        );
      } else {
        const err = (await res.json().catch(() => ({}))) as { detail?: string };
        setFeedbackKind("error");
        setFeedback(err.detail ?? "Could not update dossier status.");
      }
    } catch {
      setFeedbackKind("error");
      setFeedback("Network error while updating dossier status.");
    } finally {
      setActingId(null);
    }
  }

  async function redraft(incidentId: string) {
    if (!accessToken) return;
    setActingId(incidentId);
    setFeedback(null);
    try {
      const res = await fetch(`${API_BASE}/dossiers/${incidentId}/redraft`, {
        method: "POST",
        headers: { Authorization: `Bearer ${accessToken}` },
      });
      if (res.ok) {
        const updated = (await res.json()) as DossierDraftApi;
        setDossiers((prev) => prev.map((d) => (d.incident_id === incidentId ? updated : d)));
        setExpandedId(incidentId);
        setFeedbackKind("success");
        setFeedback(`${updated.reference_code} letter has been re-drafted for review.`);
      } else {
        const err = (await res.json().catch(() => ({}))) as { detail?: string };
        setFeedbackKind("error");
        setFeedback(err.detail ?? "Could not re-draft letter.");
      }
    } catch {
      setFeedbackKind("error");
      setFeedback("Network error while re-drafting letter.");
    } finally {
      setActingId(null);
    }
  }

  return (
    <AppShell>
      {!ready ? null : !isStaff ? (
        <div style={{ maxWidth: "560px", margin: "40px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#fee2e2", color: "#b91c1c" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>{t.hitl.restrictedTitle}</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              {t.hitl.restrictedSub}
            </p>
            <Link href="/login?tab=login" className="btn-primary">{t.hitl.signIn}</Link>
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
                <h1 style={{ margin: 0, fontSize: "1.4rem" }}>{t.hitl.title}</h1>
                <p style={{ margin: "2px 0 0", fontSize: "0.86rem", color: "var(--muted)" }}>
                  {t.hitl.subtitle}
                </p>
              </div>
            </div>
            <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
              <button type="button" className="btn-outline" onClick={() => void loadPending()} disabled={loading}>
                <RefreshCw size={14} /> {t.hitl.refresh}
              </button>
              <Link href="/admin" className="btn-outline">{t.hitl.backToAdmin}</Link>
            </div>
          </div>

          {feedback && (
            <div
              style={{
                padding: "11px 14px",
                borderRadius: "10px",
                background: feedbackKind === "success" ? "#f0fdf4" : "#fef2f2",
                color: feedbackKind === "success" ? "#166534" : "#991b1b",
                border: `1px solid ${feedbackKind === "success" ? "#bbf7d0" : "#fecaca"}`,
                fontSize: "0.86rem",
                fontWeight: 500,
              }}
            >
              {feedback}
            </div>
          )}

          <div style={{ display: "grid", gap: "14px" }}>
            {loading ? (
              <div className="card" style={{ padding: "32px", textAlign: "center", color: "var(--muted)", fontSize: "0.9rem" }}>
                {t.hitl.loading}
              </div>
            ) : dossiers.length === 0 ? (
              <div className="card" style={{ padding: "32px", textAlign: "center", color: "var(--muted)", fontSize: "0.9rem" }}>
                {t.hitl.empty}
              </div>
            ) : (
              dossiers.map((d) => {
                const isOpen = expandedId === d.incident_id;
                return (
                <div key={d.incident_id} className="card" style={{ padding: "22px", display: "grid", gap: "14px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "16px" }}>
                    <div style={{ display: "grid", gap: "5px" }}>
                      <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
                        <Link href={`/incidents/${d.incident_id}`} style={{ fontSize: "1rem", fontWeight: 700, color: "#0f172a", textDecoration: "none" }}>
                          {d.reference_code}
                        </Link>
                        <span className="preview-chip">{t.hitl.draftBadge}</span>
                        <span className="badge">
                          {t.hitl.statuses[d.status as keyof typeof t.hitl.statuses] ??
                            d.status.replaceAll("_", " ")}
                        </span>
                      </div>
                      <div style={{ fontSize: "0.92rem", fontWeight: 600 }}>{d.subject}</div>
                      <div style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                        {t.hitl.toLabel} <strong>{d.recipient_authority}</strong> — {t.hitl.preparedLabel} {new Date(d.created_at).toLocaleString()}
                      </div>
                    </div>
                    <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
                      <button
                        type="button"
                        className="btn-outline"
                        onClick={() => setExpandedId(isOpen ? null : d.incident_id)}
                      >
                        {isOpen ? t.hitl.hideLetter : t.hitl.previewLetter}
                      </button>
                      {d.status === "REJECTED" && (
                        <ProgressActionButton
                          state={actingId === d.incident_id ? "loading" : "idle"}
                          idleLabel={t.hitl.redraft}
                          loadingLabel={t.hitl.redrafting}
                          successLabel={t.motion.done}
                          icon={<RefreshCw size={14} />}
                          onClick={() => redraft(d.incident_id)}
                        />
                      )}
                      {d.status === "DRAFT_PENDING_APPROVAL" && (
                        <>
                          <ProgressActionButton
                            state={actingId === d.incident_id ? "loading" : "idle"}
                            idleLabel={t.hitl.approve}
                            loadingLabel={t.hitl.loading}
                            successLabel={t.motion.done}
                            icon={<CheckCircle2 size={15} />}
                            onClick={() => decide(d.incident_id, "approve")}
                          />
                          <HoldToConfirmButton
                            label={t.motion.holdToReject}
                            holdingLabel={t.motion.keepHolding}
                            tone="danger"
                            disabled={actingId === d.incident_id}
                            icon={<XCircle size={15} />}
                            onConfirm={() => decide(d.incident_id, "reject")}
                          />
                        </>
                      )}
                    </div>
                  </div>
                  {isOpen && (
                    <pre
                      style={{
                        margin: 0,
                        padding: "14px 16px",
                        borderRadius: "10px",
                        background: "#f8fafc",
                        border: "1px solid #e2e8f0",
                        fontSize: "0.84rem",
                        lineHeight: 1.6,
                        color: "#1e293b",
                        whiteSpace: "pre-wrap",
                        fontFamily: "inherit",
                      }}
                    >
                      {d.body_markdown}
                    </pre>
                  )}
                </div>
                );
              })
            )}
          </div>
        </div>
      )}
    </AppShell>
  );
}

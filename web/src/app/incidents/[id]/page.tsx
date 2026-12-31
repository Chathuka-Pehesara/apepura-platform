"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Camera, CheckCircle2, ClipboardCheck, ImageIcon, MapPin, ShieldAlert, Upload } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { MapView } from "@/components/MapView";
import { useLocale } from "@/i18n/LocaleProvider";
import { compressImageToWebpOrJpeg } from "@/features/report/compressImage";
import type { PublicIncidentPin } from "@/lib/api";
import { useAuthSession } from "@/lib/auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

interface EvidencePhoto {
  id: string;
  url: string;
  media_type: string;
  created_at: string;
}

interface ProposedAuthority {
  authority_name?: string;
  authority_type?: string;
  confidence?: number;
  is_confirmed?: boolean;
  rationale?: string;
}

interface SafetyAdvisory {
  risk_level?: string;
  warning?: string;
  guidance?: string;
  recommended_action?: string;
}

interface DuplicateCandidate {
  id: string;
  reference_code: string;
  distance_m: number;
}

interface AgentActionStep {
  step: string;
  outcome: string;
}

interface AgentTriage {
  sub_category_code?: string | null;
  severity?: string;
  severity_score?: number;
  reliability_score?: number;
  proposed_authority?: ProposedAuthority | null;
  safety_advisory?: SafetyAdvisory | null;
  possible_duplicates?: DuplicateCandidate[] | null;
  ai_summary?: string | null;
  recommended_action?: string | null;
  agent_actions?: AgentActionStep[] | null;
  llm_meta?: { provider?: string; model?: string } | null;
}

interface RepairCheckResult {
  recommendation: string;
  visual_repair_score: number;
  community_resolved_confirmations: number;
  community_disputed_count: number;
  auto_closed: boolean;
  requires_moderator_decision: boolean;
  rationale: string;
}

interface IncidentDetail extends PublicIncidentPin {
  evidence_count: number;
  confirmation_count: number;
  is_ai_triaged: boolean;
  description?: string | null;
  report_id?: string | null;
  evidence?: EvidencePhoto[];
  agent_triage?: AgentTriage | null;
}

export default function IncidentDetailPage() {
  const params = useParams<{ id: string }>();
  const { user, isAuthenticated } = useAuthSession();
  const { t } = useLocale();
  const [detail, setDetail] = useState<IncidentDetail | null>(null);
  const [repairCheck, setRepairCheck] = useState<RepairCheckResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [msgKind, setMsgKind] = useState<"success" | "error">("success");

  const loadDetail = useCallback(async () => {
    if (!params?.id) return;
    setLoading(true);
    try {
      const [res, rcRes] = await Promise.all([
        fetch(`${API_BASE}/incidents/${params.id}`, { cache: "no-store" }),
        fetch(`${API_BASE}/incidents/${params.id}/repair-check`, { cache: "no-store" }),
      ]);
      if (res.ok) {
        setDetail((await res.json()) as IncidentDetail);
      } else {
        setDetail(null);
      }
      if (rcRes.ok) {
        setRepairCheck((await rcRes.json()) as RepairCheckResult);
      } else {
        setRepairCheck(null);
      }
    } catch {
      setDetail(null);
      setRepairCheck(null);
    } finally {
      setLoading(false);
    }
  }, [params?.id]);

  useEffect(() => {
    void loadDetail();
  }, [loadDetail]);

  async function handleAttachPhoto(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !detail?.report_id || !user?.accessToken) return;
    setUploading(true);
    setMsg(null);
    try {
      const blob = await compressImageToWebpOrJpeg(file);
      const form = new FormData();
      form.append("file", blob, file.name || "photo.jpg");
      const res = await fetch(`${API_BASE}/reports/${detail.report_id}/photos`, {
        method: "POST",
        headers: { Authorization: `Bearer ${user.accessToken}` },
        body: form,
      });
      if (res.ok) {
        const uploaded = (await res.json().catch(() => ({}))) as {
          vision_analysis?: { sub_category_code?: string; summary?: string };
        };
        setMsgKind("success");
        setMsg(
          uploaded.vision_analysis?.summary
            ? `Photo uploaded. Analysis: ${uploaded.vision_analysis.summary}`
            : "Photo uploaded and saved to this report."
        );
        await loadDetail();
      } else {
        const err = (await res.json().catch(() => ({}))) as { detail?: string };
        setMsgKind("error");
        setMsg(err.detail ?? "Could not upload photo.");
      }
    } catch {
      setMsgKind("error");
      setMsg("Network error while uploading photo.");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  }

  return (
    <AppShell>
      <div style={{ display: "grid", gap: "18px", width: "100%" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "10px" }}>
          <Link href="/my-reports" className="btn-outline">
            <ArrowLeft size={14} /> {t.detail.back}
          </Link>
        </div>

        {loading ? (
          <div className="card" style={{ padding: "36px", textAlign: "center", color: "var(--muted)" }}>
            {t.detail.loading}
          </div>
        ) : !detail ? (
          <div className="card" style={{ padding: "36px", textAlign: "center", color: "var(--muted)" }}>
            {t.detail.notFound}
          </div>
        ) : (
          <div className="myreports-layout">
            <div style={{ display: "grid", gap: "16px" }}>
              <div className="card" style={{ padding: "24px", display: "grid", gap: "12px" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "10px" }}>
                  <div>
                    <h1 style={{ margin: 0, fontSize: "1.45rem" }}>{detail.reference_code}</h1>
                    <p style={{ margin: "4px 0 0", fontSize: "0.86rem", color: "var(--muted)" }}>
                      {t.common.category[detail.category_code as keyof typeof t.common.category] ??
                        detail.category_code.replaceAll("_", " ")}{" "}
                      — {t.detail.submitted} {new Date(detail.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                    <span className="badge">
                      {t.common.status[detail.status as keyof typeof t.common.status] ?? detail.status}
                    </span>
                    <span className="badge">
                      {t.common.severity[detail.severity as keyof typeof t.common.severity] ?? detail.severity}
                    </span>
                  </div>
                </div>

                <div style={{ padding: "14px", borderRadius: "12px", background: "#f8fafc", border: "1px solid #e2e8f0" }}>
                  <strong style={{ display: "block", fontSize: "0.78rem", color: "#64748b", textTransform: "uppercase", marginBottom: "4px" }}>
                    {t.detail.description}
                  </strong>
                  <p style={{ margin: 0, fontSize: "0.94rem", color: "#0f172a", lineHeight: 1.55 }}>
                    {detail.description || t.detail.noDescription}
                  </p>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.86rem", color: "#475569" }}>
                  <MapPin size={15} color="#14532d" />
                  <span>
                    {t.detail.coordinates}: <strong>{detail.lat.toFixed(5)}, {detail.lng.toFixed(5)}</strong>
                  </span>
                </div>
              </div>

              {/* Photo Gallery & Upload */}
              <div className="card" style={{ padding: "24px", display: "grid", gap: "14px" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "10px" }}>
                  <h2 style={{ margin: 0, fontSize: "1.08rem", display: "flex", alignItems: "center", gap: "8px" }}>
                    <ImageIcon size={18} color="#14532d" /> {t.detail.attachedPhotos} ({detail.evidence?.length ?? 0})
                  </h2>
                  {isAuthenticated && user?.accessToken && detail.report_id && (
                    <label className="btn-primary" style={{ cursor: uploading ? "wait" : "pointer", padding: "8px 16px", fontSize: "0.84rem" }}>
                      {uploading ? <Upload size={14} /> : <Camera size={14} />}
                      {uploading ? t.detail.uploading : t.detail.attachPhoto}
                      <input
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        onChange={handleAttachPhoto}
                        disabled={uploading}
                        style={{ display: "none" }}
                      />
                    </label>
                  )}
                </div>

                {msg && (
                  <div
                    style={{
                      padding: "10px 13px",
                      borderRadius: "10px",
                      background: msgKind === "success" ? "#f0fdf4" : "#fef2f2",
                      color: msgKind === "success" ? "#166534" : "#991b1b",
                      border: `1px solid ${msgKind === "success" ? "#bbf7d0" : "#fecaca"}`,
                      fontSize: "0.85rem",
                      display: "flex",
                      alignItems: "center",
                      gap: "8px",
                    }}
                  >
                    {msgKind === "success" && <CheckCircle2 size={15} />}
                    <span>{msg}</span>
                  </div>
                )}

                {!detail.evidence || detail.evidence.length === 0 ? (
                  <div style={{ padding: "24px", borderRadius: "12px", background: "#f8fafc", border: "1px dashed #cbd5e1", textAlign: "center", color: "var(--muted)", fontSize: "0.88rem" }}>
                    {t.detail.noPhotos}
                  </div>
                ) : (
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(180px, 1fr))", gap: "12px" }}>
                    {detail.evidence.map((photo) => (
                      <a
                        key={photo.id}
                        href={photo.url}
                        target="_blank"
                        rel="noreferrer"
                        style={{ borderRadius: "12px", overflow: "hidden", border: "1px solid #e2e8f0", display: "block" }}
                      >
                        <img
                          src={photo.url}
                          alt="Report evidence"
                          style={{ width: "100%", height: "150px", objectFit: "cover", display: "block" }}
                        />
                      </a>
                    ))}
                  </div>
                )}
              </div>

              {/* How This Report Was Reviewed (Community-Friendly Summary) */}
              {detail.agent_triage && (
                <div className="card" style={{ padding: "24px", display: "grid", gap: "14px" }}>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "8px" }}>
                    <h2 style={{ margin: 0, fontSize: "1.08rem", display: "flex", alignItems: "center", gap: "8px" }}>
                      <ClipboardCheck size={18} color="#14532d" /> {t.review.title}
                    </h2>
                    <span className="preview-chip">{t.review.waiting}</span>
                  </div>

                  {detail.agent_triage.ai_summary && (
                    <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#f0fdf4", border: "1px solid #bbf7d0", display: "grid", gap: "6px" }}>
                      <div style={{ fontSize: "0.9rem", color: "#14532d", lineHeight: 1.5, fontWeight: 500 }}>
                        {detail.agent_triage.ai_summary}
                      </div>
                      {detail.agent_triage.recommended_action && (
                        <div style={{ fontSize: "0.84rem", color: "#166534" }}>
                          <strong>{t.review.nextStep}</strong> {detail.agent_triage.recommended_action}
                        </div>
                      )}
                    </div>
                  )}

                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px" }}>
                    <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#f8fafc", border: "1px solid #e2e8f0" }}>
                      <div style={{ fontSize: "0.74rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase" }}>
                        {t.review.issueType}
                      </div>
                      <div style={{ marginTop: "4px", fontSize: "0.92rem", fontWeight: 600, color: "#0f172a" }}>
                        {detail.agent_triage.sub_category_code
                          ? (t.review.subCategories[
                              detail.agent_triage.sub_category_code as keyof typeof t.review.subCategories
                            ] ??
                            detail.agent_triage.sub_category_code
                              .replace(/^ROAD_/, "")
                              .replaceAll("_", " ")
                              .toLowerCase()
                              .replace(/\b\w/g, (c) => c.toUpperCase()))
                          : t.review.needsReview}
                      </div>
                    </div>

                    <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#f8fafc", border: "1px solid #e2e8f0" }}>
                      <div style={{ fontSize: "0.74rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase" }}>
                        {t.review.priorityLevel}
                      </div>
                      <div style={{ marginTop: "4px", fontSize: "0.92rem", fontWeight: 600, color: "#0f172a" }}>
                        {typeof detail.agent_triage.severity_score === "number"
                          ? `${detail.agent_triage.severity_score} ${t.review.outOf100}`
                          : t.review.pending}
                      </div>
                    </div>

                    <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#f8fafc", border: "1px solid #e2e8f0" }}>
                      <div style={{ fontSize: "0.74rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase" }}>
                        {t.review.suggestedOffice}
                      </div>
                      <div style={{ marginTop: "4px", fontSize: "0.92rem", fontWeight: 600, color: "#0f172a" }}>
                        {detail.agent_triage.proposed_authority?.authority_name || t.review.identifying}
                      </div>
                      <div style={{ marginTop: "2px", fontSize: "0.76rem", color: "#64748b" }}>
                        {t.review.confirmedByTeam}
                      </div>
                    </div>
                  </div>

                  {Array.isArray(detail.agent_triage.agent_actions) &&
                    detail.agent_triage.agent_actions.length > 0 && (
                      <div style={{ padding: "14px", borderRadius: "10px", background: "#f8fafc", border: "1px solid #e2e8f0", display: "grid", gap: "10px" }}>
                        <strong style={{ fontSize: "0.82rem", color: "#334155" }}>
                          {t.review.checksTitle}
                        </strong>
                        <div style={{ display: "grid", gap: "8px" }}>
                          {detail.agent_triage.agent_actions.map((act, idx) => (
                            <div
                              key={`${act.step}-${idx}`}
                              style={{
                                display: "flex",
                                alignItems: "flex-start",
                                gap: "10px",
                                padding: "8px 10px",
                                borderRadius: "8px",
                                background: "#ffffff",
                                border: "1px solid #e2e8f0",
                              }}
                            >
                              <CheckCircle2 size={16} color="#15803d" style={{ flexShrink: 0, marginTop: "2px" }} />
                              <div style={{ display: "grid", gap: "2px" }}>
                                <span style={{ fontSize: "0.84rem", fontWeight: 600, color: "#0f172a" }}>
                                  {t.review.steps[act.step as keyof typeof t.review.steps] ?? act.step}
                                </span>
                                <span style={{ fontSize: "0.82rem", color: "#475569" }}>
                                  {act.outcome}
                                </span>
                              </div>
                            </div>
                          ))}
                        </div>
                        <div style={{ fontSize: "0.76rem", color: "#64748b" }}>
                          {t.review.finalNote}
                        </div>
                      </div>
                    )}

                  {detail.agent_triage.safety_advisory &&
                    (detail.agent_triage.safety_advisory.warning ||
                      detail.agent_triage.safety_advisory.guidance ||
                      detail.agent_triage.safety_advisory.recommended_action) && (
                      <div
                        style={{
                          padding: "12px 14px",
                          borderRadius: "10px",
                          background: "#fffbeb",
                          border: "1px solid #fde68a",
                          display: "flex",
                          alignItems: "flex-start",
                          gap: "10px",
                        }}
                      >
                        <ShieldAlert size={18} color="#92400e" style={{ flexShrink: 0, marginTop: "1px" }} />
                        <div style={{ fontSize: "0.86rem", color: "#78350f", lineHeight: 1.5 }}>
                          <strong>{t.review.safetyAdvisory}</strong>{" "}
                          {detail.agent_triage.safety_advisory.warning ||
                            detail.agent_triage.safety_advisory.guidance ||
                            detail.agent_triage.safety_advisory.recommended_action}
                        </div>
                      </div>
                    )}

                  {Array.isArray(detail.agent_triage.possible_duplicates) &&
                    detail.agent_triage.possible_duplicates.length > 0 && (
                      <div style={{ padding: "12px 14px", borderRadius: "10px", background: "#f8fafc", border: "1px solid #e2e8f0", display: "grid", gap: "8px" }}>
                        <strong style={{ fontSize: "0.82rem", color: "#334155" }}>
                          {t.review.nearbyDuplicates} ({detail.agent_triage.possible_duplicates.length})
                        </strong>
                        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                          {detail.agent_triage.possible_duplicates.map((dup) => (
                            <Link
                              key={dup.id}
                              href={`/incidents/${dup.id}`}
                              style={{
                                padding: "6px 10px",
                                borderRadius: "8px",
                                border: "1px solid #cbd5e1",
                                background: "#ffffff",
                                fontSize: "0.8rem",
                                color: "#0f172a",
                                textDecoration: "none",
                                fontWeight: 600,
                              }}
                            >
                              {dup.reference_code} ({Math.round(dup.distance_m)} {t.review.away})
                            </Link>
                          ))}
                        </div>
                      </div>
                    )}
                </div>
              )}

              {/* Repair Verification Advisory */}
              {repairCheck && (
                <div className="card" style={{ padding: "20px 24px", display: "grid", gap: "8px" }}>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "8px" }}>
                    <h2 style={{ margin: 0, fontSize: "1.02rem" }}>{t.review.repairTitle}</h2>
                    <span className="badge">
                      {t.review.recommendations[
                        repairCheck.recommendation as keyof typeof t.review.recommendations
                      ] ?? repairCheck.recommendation.replaceAll("_", " ")}
                    </span>
                  </div>
                  <p style={{ margin: 0, fontSize: "0.87rem", color: "#475569", lineHeight: 1.5 }}>
                    {repairCheck.rationale}
                  </p>
                  <div style={{ fontSize: "0.78rem", color: "#64748b" }}>
                    {t.review.repairNote}
                  </div>
                </div>
              )}
            </div>

            {/* Right Column: Exact Location Map */}
            <aside className="myreports-side">
              <div className="card" style={{ padding: "16px", display: "grid", gap: "10px" }}>
                <strong style={{ fontSize: "0.92rem" }}>{t.detail.reportedLocation}</strong>
                <MapView incidents={[detail]} center={[detail.lng, detail.lat]} zoom={14} />
              </div>
            </aside>
          </div>
        )}
      </div>
    </AppShell>
  );
}

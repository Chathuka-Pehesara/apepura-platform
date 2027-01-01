"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Building2,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  FileCheck2,
  Layers,
  Lock,
  Power,
  Server,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { GlidingTabs, HoldToConfirmButton, ProgressActionButton } from "@/components/MotionControls";
import { useLocale } from "@/i18n/LocaleProvider";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";
import { saveSession, useAuthSession } from "@/lib/auth";
import {
  LK_AUTHORITIES,
  previewAuthorityRouting,
  previewSsrfCheck,
} from "@/lib/previewData";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

type AdminTab = "queue" | "agents" | "mcp" | "authorities";

interface AgentItem {
  id: string;
  name: string;
  description: string;
  enabled: boolean;
}

const MCP_SERVERS: Array<{ id: string; name: string; tools: string; status: string }> = [];

export default function AdminConsolePage() {
  const { user, isStaff, ready } = useAuthSession();
  const { t } = useLocale();
  const [activeTab, setActiveTab] = useState<AdminTab>("queue");

  // Moderation queue
  const [incidents, setIncidents] = useState<PublicIncidentPin[]>([]);
  const [actionMsg, setActionMsg] = useState<string | null>(null);
  const [actionKind, setActionKind] = useState<"success" | "error">("success");
  const [showHitlLink, setShowHitlLink] = useState(false);
  const [verifyingId, setVerifyingId] = useState<string | null>(null);
  const [pendingDraftIds, setPendingDraftIds] = useState<Set<string>>(new Set());
  const [queuePage, setQueuePage] = useState(1);
  const QUEUE_PAGE_SIZE = 5;
  const totalQueuePages = Math.max(1, Math.ceil(incidents.length / QUEUE_PAGE_SIZE));
  const safeQueuePage = Math.min(queuePage, totalQueuePages);
  const queueStartIdx = (safeQueuePage - 1) * QUEUE_PAGE_SIZE;
  const pagedIncidents = incidents.slice(queueStartIdx, queueStartIdx + QUEUE_PAGE_SIZE);

  // AgentOps state
  const [agents, setAgents] = useState<AgentItem[]>([]);
  const [agentsLoading, setAgentsLoading] = useState(false);
  const [testRoadClass, setTestRoadClass] = useState("A");
  const [testAdm3, setTestAdm3] = useState("Colombo");
  const [testAdm4, setTestAdm4] = useState("");
  const [testProvince, setTestProvince] = useState("Western");

  // SSRF Guard Tester
  const [ssrfUrl, setSsrfUrl] = useState("https://rda.gov.lk/roads");
  const [ssrfResult, setSsrfResult] = useState<{ allowed: boolean; reason: string } | null>(null);

  useEffect(() => {
    void fetchPublicIncidents().then((live) => {
      setIncidents(live);
    });
  }, []);

  useEffect(() => {
    if (!isStaff || !user?.accessToken) return;
    let cancelled = false;
    fetch(`${API_BASE}/dossiers/pending`, {
      headers: { Authorization: `Bearer ${user.accessToken}` },
      cache: "no-store",
    })
      .then(async (res) => {
        if (cancelled || !res.ok) return;
        const rows = (await res.json()) as Array<{ incident_id: string; status: string }>;
        setPendingDraftIds(
          new Set(
            rows
              .filter((r) => r.status === "DRAFT_PENDING_APPROVAL")
              .map((r) => r.incident_id)
          )
        );
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, [isStaff, user?.accessToken]);

  useEffect(() => {
    if (!isStaff || !user?.accessToken) return;
    let cancelled = false;
    setAgentsLoading(true);
    fetch(`${API_BASE}/agents`, {
      headers: { Authorization: `Bearer ${user.accessToken}` },
      cache: "no-store",
    })
      .then(async (res) => {
        if (cancelled) return;
        if (res.ok) {
          setAgents((await res.json()) as AgentItem[]);
        } else if (res.status === 401) {
          saveSession(null);
        }
      })
      .catch(() => undefined)
      .finally(() => {
        if (!cancelled) setAgentsLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [isStaff, user?.accessToken]);

  async function transitionStatus(incidentId: string, refCode: string, targetStatus: string) {
    setActionMsg(null);
    setShowHitlLink(false);
    if (targetStatus === "VERIFIED") {
      setVerifyingId(incidentId);
    }
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (user?.accessToken) headers.Authorization = `Bearer ${user.accessToken}`;
      const res = await fetch(`${API_BASE}/incidents/${incidentId}/status`, {
        method: "PATCH",
        headers,
        body: JSON.stringify({ target_status: targetStatus, reason: "Moderator triage" }),
      });
      if (res.ok) {
        setIncidents((prev) =>
          prev.map((inc) => (inc.id === incidentId ? { ...inc, status: targetStatus } : inc))
        );
        setActionKind("success");
        const label =
          targetStatus === "TRIAGED"
            ? `Report ${refCode} has been marked as triaged.`
            : targetStatus === "VERIFIED"
              ? `Report ${refCode} has been verified. A draft authority report has been prepared for human review.`
              : `Report ${refCode} has been resolved and closed.`;
        setActionMsg(label);
        if (targetStatus === "VERIFIED") {
          setShowHitlLink(true);
          setPendingDraftIds((prev) => {
            const next = new Set(prev);
            next.add(incidentId);
            return next;
          });
        }
      } else if (res.status === 401) {
        saveSession(null);
        setActionKind("error");
        setActionMsg("Your session expired. Please sign in again.");
      } else {
        const err = (await res.json().catch(() => ({}))) as { detail?: string };
        setActionKind("error");
        setActionMsg(err.detail ?? "This status change is not allowed right now.");
      }
    } catch {
      setActionKind("error");
      setActionMsg("Could not reach the server. Please try again shortly.");
    } finally {
      if (targetStatus === "VERIFIED") {
        setVerifyingId(null);
      }
    }
  }

  async function toggleAgent(agentId: string, nextEnabled: boolean) {
    const prev = agents;
    setAgents((list) => list.map((a) => (a.id === agentId ? { ...a, enabled: nextEnabled } : a)));
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (user?.accessToken) headers.Authorization = `Bearer ${user.accessToken}`;
      const res = await fetch(`${API_BASE}/agents/${agentId}/toggle`, {
        method: "PATCH",
        headers,
        body: JSON.stringify({ enabled: nextEnabled }),
      });
      if (res.ok) {
        const label = prev.find((a) => a.id === agentId)?.name ?? agentId;
        setActionKind("success");
        setActionMsg(`${label} is now ${nextEnabled ? "enabled" : "disabled"}.`);
      } else if (res.status === 401) {
        setAgents(prev);
        saveSession(null);
        setActionKind("error");
        setActionMsg("Your session expired. Please sign in again.");
      } else {
        setAgents(prev);
        setActionKind("error");
        setActionMsg("Administrator permission is required to change assistant settings.");
      }
    } catch {
      setAgents(prev);
      setActionKind("error");
      setActionMsg("Could not reach the server. Please try again shortly.");
    }
  }

  const authorityResult = previewAuthorityRouting(testRoadClass, testAdm3, testAdm4, testProvince);

  return (
    <AppShell>
      {!ready ? null : !isStaff ? (
        <div style={{ maxWidth: "560px", margin: "32px auto" }}>
          <div className="card" style={{ padding: "36px", textAlign: "center" }}>
            <div className="kpi-icon-circle" style={{ margin: "0 auto 12px", background: "#fee2e2", color: "#b91c1c" }}>
              <Lock size={20} />
            </div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.35rem" }}>Restricted Access</h1>
            <p style={{ margin: "0 0 18px", color: "var(--muted)", fontSize: "0.9rem" }}>
              The Admin &amp; AI Operations Console is only available to authorized Moderators,
              Authority Representatives, and Platform Administrators.
            </p>
            <Link href="/login?tab=login" className="btn-primary">
              Sign In with Authorized Account
            </Link>
          </div>
        </div>
      ) : (
        <div style={{ display: "grid", gap: "18px" }}>
          <div className="card" style={{ padding: "24px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                <span className="kpi-icon-circle" style={{ margin: 0, background: "#dcfce7", color: "#14532d" }}>
                  <ShieldCheck size={20} />
                </span>
                <div>
                  <h1 style={{ margin: 0, fontSize: "1.4rem" }}>Admin &amp; AI Verification Console</h1>
                  <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--muted)" }}>
                    Signed in as <strong>{user?.name}</strong> — Moderation, AgentOps, MCP SSRF Guard, and LK Authorities
                  </p>
                </div>
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
                <Link href="/admin/hitl" className="btn-outline" style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <FileCheck2 size={14} /> Pending Approvals
                </Link>
                {user?.isPreview && <span className="preview-chip">UI Preview Mode</span>}
              </div>
            </div>

            <div style={{ marginTop: "18px" }}>
              <GlidingTabs<AdminTab>
                ariaLabel="Admin Console Sections"
                value={activeTab}
                onChange={setActiveTab}
                options={[
                  { id: "queue", label: t.admin.tabQueue, icon: <ShieldAlert size={14} /> },
                  { id: "agents", label: t.admin.tabAgents, icon: <Layers size={14} /> },
                  { id: "mcp", label: t.admin.tabMcp, icon: <Server size={14} /> },
                  { id: "authorities", label: t.admin.tabAuthorities, icon: <Building2 size={14} /> },
                ]}
              />
            </div>

            {actionMsg && (
              <div
                style={{
                  marginTop: "14px",
                  padding: "11px 14px",
                  borderRadius: "10px",
                  background: actionKind === "error" ? "#fef2f2" : "#f0fdf4",
                  border: `1px solid ${actionKind === "error" ? "#fecaca" : "#bbf7d0"}`,
                  color: actionKind === "error" ? "#991b1b" : "#166534",
                  fontSize: "0.86rem",
                  fontWeight: 500,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  flexWrap: "wrap",
                  gap: "10px",
                }}
              >
                <span>{actionMsg}</span>
                {showHitlLink && (
                  <Link
                    href="/admin/hitl"
                    style={{
                      color: "#14532d",
                      fontWeight: 700,
                      textDecoration: "underline",
                      whiteSpace: "nowrap",
                    }}
                  >
                    Open Approval Queue →
                  </Link>
                )}
              </div>
            )}
          </div>

          {activeTab === "queue" && (
            <div className="card" style={{ padding: "24px", overflowX: "auto", display: "grid", gap: "14px" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "8px" }}>
                <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Incident Moderation Queue</h2>
                <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                  {t.myReports.showing} {incidents.length === 0 ? 0 : queueStartIdx + 1}–{Math.min(queueStartIdx + QUEUE_PAGE_SIZE, incidents.length)} {t.myReports.of} {incidents.length}
                </span>
              </div>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Reference</th>
                    <th>Road Segment</th>
                    <th>Status</th>
                    <th>Severity</th>
                    <th>DSD</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {pagedIncidents.map((inc) => {
                    const st = inc.status.toUpperCase();
                    const canTriage = st === "REPORTED" || st === "OPEN";
                    const canVerify = st === "TRIAGED";
                    const hasPendingDraft = pendingDraftIds.has(inc.id);
                    const canResolve = st === "VERIFIED" && !hasPendingDraft;
                    const isLocked = st === "RESOLVED";
                    return (
                      <tr key={inc.id}>
                        <td>
                          <Link
                            href={`/incidents/${inc.id}`}
                            style={{ color: "#0f172a", textDecoration: "none", fontWeight: 700 }}
                          >
                            {inc.reference_code}
                          </Link>
                        </td>
                        <td>{inc.road_name ?? "-"}</td>
                        <td><span className="badge">{inc.status}</span></td>
                        <td>{inc.severity}</td>
                        <td>{inc.adm3_pcode ?? "-"}</td>
                        <td style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap" }}>
                          {isLocked ? (
                            <span className="role-badge role-admin">Final / Locked</span>
                          ) : (
                            <>
                              <button
                                type="button"
                                className="btn-outline"
                                disabled={!canTriage}
                                style={{ opacity: canTriage ? 1 : 0.4, cursor: canTriage ? "pointer" : "not-allowed" }}
                                onClick={() => transitionStatus(inc.id, inc.reference_code, "TRIAGED")}
                              >
                                Mark Triaged
                              </button>
                              <ProgressActionButton
                                state={verifyingId === inc.id ? "loading" : "idle"}
                                idleLabel={t.admin.verify}
                                loadingLabel={t.admin.verifying}
                                successLabel={t.motion.done}
                                disabled={!canVerify}
                                className="btn-outline"
                                style={{
                                  opacity: canVerify || verifyingId === inc.id ? 1 : 0.4,
                                  cursor: canVerify ? "pointer" : "not-allowed",
                                }}
                                onClick={() => transitionStatus(inc.id, inc.reference_code, "VERIFIED")}
                              />
                              {hasPendingDraft ? (
                                <Link
                                  href="/admin/hitl"
                                  className="preview-chip"
                                  style={{ textDecoration: "none", padding: "6px 10px", fontSize: "0.76rem" }}
                                >
                                  {t.admin.approvalPending} &rarr;
                                </Link>
                              ) : (
                                <HoldToConfirmButton
                                  label={t.motion.holdToResolve}
                                  holdingLabel={t.motion.keepHolding}
                                  disabled={!canResolve}
                                  tone="primary"
                                  icon={<CheckCircle2 size={14} />}
                                  onConfirm={() => transitionStatus(inc.id, inc.reference_code, "RESOLVED")}
                                />
                              )}
                            </>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>

              <div className="pagination-bar">
                <span style={{ fontSize: "0.82rem", color: "var(--muted)" }}>
                  {t.myReports.pageLabel} {safeQueuePage} {t.myReports.of} {totalQueuePages} ({QUEUE_PAGE_SIZE} {t.myReports.maxPerPage})
                </span>
                <div style={{ display: "flex", gap: "8px" }}>
                  <button
                    type="button"
                    className="btn-outline"
                    disabled={safeQueuePage <= 1}
                    onClick={() => setQueuePage((p) => Math.max(1, p - 1))}
                  >
                    <ChevronLeft size={14} /> {t.myReports.prev}
                  </button>
                  <button
                    type="button"
                    className="btn-outline"
                    disabled={safeQueuePage >= totalQueuePages}
                    onClick={() => setQueuePage((p) => Math.min(totalQueuePages, p + 1))}
                  >
                    {t.myReports.next} <ChevronRight size={14} />
                  </button>
                </div>
              </div>
            </div>
          )}

          {activeTab === "agents" && (
            <div style={{ display: "grid", gap: "16px", gridTemplateColumns: "repeat(auto-fit, minmax(340px, 1fr))" }}>
              <div className="card" style={{ padding: "24px" }}>
                <h2 style={{ margin: "0 0 6px", fontSize: "1.1rem" }}>Assistant Controls</h2>
                <p style={{ margin: "0 0 14px", fontSize: "0.82rem", color: "var(--muted)" }}>
                  Turn individual assistants on or off anytime. The platform keeps working normally even when all assistants are disabled.
                </p>
                {agentsLoading ? (
                  <p style={{ color: "var(--muted)", fontSize: "0.86rem" }}>Loading assistants...</p>
                ) : agents.length === 0 ? (
                  <p style={{ color: "var(--muted)", fontSize: "0.86rem" }}>No assistants available from the server.</p>
                ) : (
                  <div style={{ display: "grid", gap: "10px" }}>
                    {agents.map((ag) => (
                      <div
                        key={ag.id}
                        style={{
                          display: "flex",
                          justifyContent: "space-between",
                          alignItems: "center",
                          padding: "12px",
                          border: "1px solid var(--border)",
                          borderRadius: "12px",
                          gap: "12px",
                        }}
                      >
                        <div>
                          <strong style={{ fontSize: "0.9rem" }}>{ag.name}</strong>
                          <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>{ag.description}</div>
                        </div>
                        <button
                          type="button"
                          className={ag.enabled ? "btn-outline" : "btn-danger-outline"}
                          onClick={() => toggleAgent(ag.id, !ag.enabled)}
                        >
                          <Power size={13} /> {ag.enabled ? "Enabled" : "Disabled"}
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="card" style={{ padding: "24px" }}>
                <h2 style={{ margin: "0 0 6px", fontSize: "1.1rem" }}>Road Authority Checker</h2>
                <p style={{ margin: "0 0 14px", fontSize: "0.82rem", color: "var(--muted)" }}>
                  Preview which Sri Lankan authority likely manages a road. Every suggestion requires human confirmation.
                </p>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px", marginBottom: "12px" }}>
                  <label style={{ fontSize: "0.82rem", fontWeight: 600 }}>
                    Road Class
                    <select
                      value={testRoadClass}
                      onChange={(e) => setTestRoadClass(e.target.value)}
                      style={{ marginTop: "4px", width: "100%", padding: "8px 10px", borderRadius: "9px", border: "1px solid var(--border)", background: "#fff" }}
                    >
                      <option value="E">E (Expressway)</option>
                      <option value="A">A (National)</option>
                      <option value="B">B (Main)</option>
                      <option value="C">C (Provincial)</option>
                      <option value="D">D (Minor Prov.)</option>
                      <option value="R">R (Local)</option>
                    </select>
                  </label>
                  <label style={{ fontSize: "0.82rem", fontWeight: 600 }}>
                    Province
                    <input value={testProvince} onChange={(e) => setTestProvince(e.target.value)} style={{ marginTop: "4px" }} />
                  </label>
                  <label style={{ fontSize: "0.82rem", fontWeight: 600 }}>
                    ADM3 (DSD)
                    <input value={testAdm3} onChange={(e) => setTestAdm3(e.target.value)} style={{ marginTop: "4px" }} />
                  </label>
                  <label style={{ fontSize: "0.82rem", fontWeight: 600 }}>
                    ADM4 (GN Division)
                    <input value={testAdm4} onChange={(e) => setTestAdm4(e.target.value)} placeholder="Optional" style={{ marginTop: "4px" }} />
                  </label>
                </div>
                <div style={{ padding: "14px", borderRadius: "12px", background: "#f8fafc", border: "1px solid var(--border)" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "8px" }}>
                    <strong style={{ fontSize: "0.92rem", color: "#14532d" }}>{authorityResult.authorityName}</strong>
                    <span className="preview-chip">Pending Human Review</span>
                  </div>
                  <div style={{ fontSize: "0.82rem", color: "var(--muted)", marginTop: "6px" }}>
                    Type: <strong>{authorityResult.authorityType}</strong> &nbsp;|&nbsp; Confidence: <strong>{Math.round(authorityResult.confidence * 100)}%</strong>
                  </div>
                  <div style={{ fontSize: "0.8rem", color: "var(--muted)", marginTop: "4px" }}>
                    {authorityResult.rationale}
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "mcp" && (
            <div style={{ display: "grid", gap: "16px", gridTemplateColumns: "repeat(auto-fit, minmax(340px, 1fr))" }}>
              <div className="card" style={{ padding: "24px" }}>
                <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>MCP Server Registry</h2>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Server</th>
                      <th>Tools</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {MCP_SERVERS.map((s) => (
                      <tr key={s.id}>
                        <td><strong>{s.id}</strong> — {s.name}</td>
                        <td><code>{s.tools}</code></td>
                        <td><span className="role-badge role-admin">{s.status}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="card" style={{ padding: "24px" }}>
                <h2 style={{ margin: "0 0 6px", fontSize: "1.1rem" }}>SSRF Allowlist Tester (MCP-008 / TASK-045)</h2>
                <p style={{ margin: "0 0 12px", fontSize: "0.82rem", color: "var(--muted)" }}>
                  Verify that official domains pass and private/metadata IPs are blocked.
                </p>
                <div style={{ display: "flex", gap: "8px", marginBottom: "10px" }}>
                  <input
                    value={ssrfUrl}
                    onChange={(e) => setSsrfUrl(e.target.value)}
                    placeholder="https://rda.gov.lk/roads"
                    style={{ flex: 1 }}
                  />
                  <button type="button" className="btn-primary" onClick={() => setSsrfResult(previewSsrfCheck(ssrfUrl))}>
                    Check URL
                  </button>
                </div>
                <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", marginBottom: "12px" }}>
                  {[
                    "https://rda.gov.lk/roads",
                    "http://169.254.169.254/latest/meta-data/",
                    "http://127.0.0.1:8080/admin",
                    "https://evil.example.com/phish",
                  ].map((sample) => (
                    <button
                      key={sample}
                      type="button"
                      className="btn-outline"
                      style={{ fontSize: "0.74rem", padding: "4px 8px" }}
                      onClick={() => {
                        setSsrfUrl(sample);
                        setSsrfResult(previewSsrfCheck(sample));
                      }}
                    >
                      {sample}
                    </button>
                  ))}
                </div>
                {ssrfResult && (
                  <div
                    style={{
                      padding: "12px",
                      borderRadius: "10px",
                      background: ssrfResult.allowed ? "#f0fdf4" : "#fef2f2",
                      color: ssrfResult.allowed ? "#166534" : "#b91c1c",
                      display: "flex",
                      alignItems: "center",
                      gap: "8px",
                      fontSize: "0.85rem",
                    }}
                  >
                    {ssrfResult.allowed ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
                    <span><strong>{ssrfResult.allowed ? "ALLOWED" : "BLOCKED"}:</strong> {ssrfResult.reason}</span>
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === "authorities" && (
            <div className="card" style={{ padding: "24px", overflowX: "auto" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Sri Lanka Authority Directory (TASK-042 / TASK-043)</h2>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Code</th>
                    <th>Authority</th>
                    <th>Tier</th>
                    <th>Road Classes</th>
                    <th>Coverage</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {LK_AUTHORITIES.map((a) => (
                    <tr key={a.code}>
                      <td><strong>{a.code}</strong></td>
                      <td>{a.name}</td>
                      <td>{a.tier}</td>
                      <td><code>{a.roadClasses}</code></td>
                      <td>{a.coverage}</td>
                      <td><span className="role-badge role-admin">{a.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </AppShell>
  );
}

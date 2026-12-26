"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Camera, CheckCircle2, ImageIcon, MapPin, Upload } from "lucide-react";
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

interface IncidentDetail extends PublicIncidentPin {
  evidence_count: number;
  confirmation_count: number;
  is_ai_triaged: boolean;
  description?: string | null;
  report_id?: string | null;
  evidence?: EvidencePhoto[];
}

export default function IncidentDetailPage() {
  const params = useParams<{ id: string }>();
  const { user, isAuthenticated } = useAuthSession();
  const { t } = useLocale();
  const [detail, setDetail] = useState<IncidentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [msgKind, setMsgKind] = useState<"success" | "error">("success");

  const loadDetail = useCallback(async () => {
    if (!params?.id) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/incidents/${params.id}`, { cache: "no-store" });
      if (res.ok) {
        setDetail((await res.json()) as IncidentDetail);
      } else {
        setDetail(null);
      }
    } catch {
      setDetail(null);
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
        setMsgKind("success");
        setMsg("Photo uploaded and saved to this report.");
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

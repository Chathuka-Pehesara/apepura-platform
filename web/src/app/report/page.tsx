"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Camera,
  CheckCircle2,
  FileCheck2,
  Info,
  MapPin,
  Navigation,
  Search,
  Send,
  ShieldAlert,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { ProgressActionButton } from "@/components/MotionControls";
import { useLocale } from "@/i18n/LocaleProvider";
import type { PublicIncidentPin } from "@/lib/api";
import { useAuthSession } from "@/lib/auth";
import { addPreviewReport, previewAuthorityRouting } from "@/lib/previewData";
import { compressImageToWebpOrJpeg } from "@/features/report/compressImage";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function ReportWizardPage() {
  const { user, isAuthenticated, signOut } = useAuthSession();
  const { locale, t } = useLocale();
  const [lat, setLat] = useState(6.9271);
  const [lng, setLng] = useState(79.8612);
  const [roadClass, setRoadClass] = useState("A");
  const [rawText, setRawText] = useState("");
  const [nearby, setNearby] = useState<PublicIncidentPin[]>([]);
  const [nearbyChecked, setNearbyChecked] = useState(false);
  const [checkingNearby, setCheckingNearby] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [statusKind, setStatusKind] = useState<"success" | "error" | "info">("info");
  const [compressedInfo, setCompressedInfo] = useState<string | null>(null);
  const [photoBlob, setPhotoBlob] = useState<Blob | null>(null);
  const [photoName, setPhotoName] = useState<string>("photo.jpg");
  const [locationName, setLocationName] = useState<string>("");
  const [lookingUpLoc, setLookingUpLoc] = useState(false);

  useEffect(() => {
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
      setLocationName("");
      return;
    }
    let cancelled = false;
    const timer = window.setTimeout(() => {
      setLookingUpLoc(true);
      fetch(
        `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${encodeURIComponent(
          lat
        )}&lon=${encodeURIComponent(lng)}&zoom=16`
      )
        .then(async (res) => {
          if (cancelled || !res.ok) return;
          const data = (await res.json()) as {
            display_name?: string;
            address?: {
              road?: string;
              suburb?: string;
              neighbourhood?: string;
              village?: string;
              town?: string;
              city?: string;
            };
          };
          const a = data.address;
          const parts = [
            a?.road,
            a?.neighbourhood || a?.suburb || a?.village,
            a?.town || a?.city,
          ].filter((x): x is string => Boolean(x));
          const shortName =
            parts.length > 0
              ? parts.slice(0, 2).join(", ")
              : (data.display_name ?? "").split(",").slice(0, 2).join(",").trim();
          setLocationName(shortName);
        })
        .catch(() => {
          if (!cancelled) setLocationName("");
        })
        .finally(() => {
          if (!cancelled) setLookingUpLoc(false);
        });
    }, 450);

    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [lat, lng]);

  const authorityPreview = useMemo(
    () => previewAuthorityRouting(roadClass, "Colombo"),
    [roadClass]
  );

  const urgency = useMemo(() => {
    const txt = rawText.toLowerCase();
    if (
      /collapse|flood|sinkhole|bridge|accident|deep|danger|blocking|blocked road|cannot go|cannot pass|impassable|closed|unsafe|landslide|life|ගංවතුර|අනතුරු|වසා|வெள்ளம்|விபத்து|ஆபத்து/.test(
        txt
      )
    ) {
      return {
        label: t.report.urgencyHigh,
        cls: "urgency-pill urgency-high",
        note: t.report.urgencyHighNote,
      };
    }
    if (
      /damage|damaged|pothole|crack|drain|blocked|broken|hole|several places|multiple|bumpy|mud|slippery|water|repair|වළ|හානි|කාණු|குழி|சேதம்|வடிகால்/.test(
        txt
      )
    ) {
      return {
        label: t.report.urgencyMedium,
        cls: "urgency-pill urgency-medium",
        note: t.report.urgencyMediumNote,
      };
    }
    return {
      label: t.report.urgencyLow,
      cls: "urgency-pill urgency-low",
      note: t.report.urgencyLowNote,
    };
  }, [rawText, t.report]);

  const plainRationale = useMemo(() => {
    if (["E", "A", "B"].includes(roadClass)) return t.report.rationaleRda;
    if (["C", "D"].includes(roadClass)) return t.report.rationalePrda;
    return t.report.rationaleLocal;
  }, [roadClass, t.report]);

  function detectGps() {
    if (!navigator.geolocation) {
      setStatusMsg("Location detection is unavailable in this browser. You can enter the coordinates manually.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLat(Number(pos.coords.latitude.toFixed(5)));
        setLng(Number(pos.coords.longitude.toFixed(5)));
        setStatusMsg("Your current location has been filled in.");
      },
      () => setStatusMsg("Location access was declined. You can enter the coordinates manually.")
    );
  }

  async function checkNearby() {
    setCheckingNearby(true);
    setNearbyChecked(false);
    setStatusMsg(null);
    try {
      const res = await fetch(`${API_BASE}/incidents/nearby?lat=${lat}&lng=${lng}&radius_m=100`, {
        cache: "no-store",
      });
      if (!res.ok) {
        setStatusMsg("Could not check nearby reports right now. Please try again.");
        return;
      }
      const hits = (await res.json()) as PublicIncidentPin[];
      setNearby(hits);
      setNearbyChecked(true);
    } catch {
      setNearby([]);
      setNearbyChecked(true);
      setStatusMsg("Live check is unavailable right now — no existing report found locally.");
    } finally {
      setCheckingNearby(false);
    }
  }

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const blob = await compressImageToWebpOrJpeg(file);
    setPhotoBlob(blob);
    setPhotoName(file.name || "photo.jpg");
    setCompressedInfo(`Photo ready (${(blob.size / 1024).toFixed(0)} KB — private details removed)`);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!isAuthenticated) {
      setStatusKind("error");
      setStatusMsg("Please sign in first to send your report.");
      return;
    }
    setSubmitting(true);
    setStatusMsg(null);
    try {
      const idempotencyKey = crypto.randomUUID();
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (user?.accessToken) {
        headers.Authorization = `Bearer ${user.accessToken}`;
      }
      if (user?.isPreview) {
        const ref = `AP-PREVIEW-${Math.floor(1000 + Math.random() * 9000)}`;
        const sev =
          urgency.cls.includes("urgency-high")
            ? "HIGH"
            : urgency.cls.includes("urgency-medium")
              ? "MEDIUM"
              : "LOW";
        addPreviewReport({
          id: `preview-${Date.now()}`,
          reference_code: ref,
          category_code: rawText.toLowerCase().includes("flood") ? "FLOODING_DRAINAGE" : "ROAD_DAMAGE",
          sub_category_code: roadClass,
          status: "OPEN",
          severity: sev,
          lat,
          lng,
          road_name: `Class ${roadClass} Road (${lat.toFixed(4)}, ${lng.toFixed(4)})`,
          reliability_score: authorityPreview.confidence,
          created_at: new Date().toISOString(),
        });
        setStatusKind("success");
        setStatusMsg(
          `Thank you! Your report ${ref} was saved and now appears in My Reports, the Live Map, and the Admin Queue.`
        );
        return;
      }
      const res = await fetch(`${API_BASE}/reports`, {
        method: "POST",
        headers,
        body: JSON.stringify({
          idempotency_key: idempotencyKey,
          category_code: "ROAD_INFRASTRUCTURE",
          lat,
          lng,
          location_source: "MANUAL_PIN",
          raw_text: rawText,
          language: locale,
          category_attributes: {
            road_class: roadClass,
            ...(locationName ? { location_name: locationName } : {}),
          },
        }),
      });
      if (res.ok) {
        const data = (await res.json()) as {
          report_id: string;
          incident_id: string;
          reference_code: string;
        };
        let photoNote = "";
        if (photoBlob && user?.accessToken) {
          const form = new FormData();
          form.append("file", photoBlob, photoName);
          const upRes = await fetch(`${API_BASE}/reports/${data.report_id}/photos`, {
            method: "POST",
            headers: { Authorization: `Bearer ${user.accessToken}` },
            body: form,
          }).catch(() => null);
          if (upRes?.ok) {
            photoNote = " Photo uploaded!";
          } else {
            const errBody = upRes
              ? ((await upRes.json().catch(() => ({}))) as { detail?: string })
              : null;
            photoNote = errBody?.detail
              ? ` (Report saved, but photo upload failed: ${errBody.detail})`
              : " (Report saved, but photo upload could not reach the server.)";
          }
        }
        setPhotoBlob(null);
        setCompressedInfo(null);
        setStatusKind("success");
        setStatusMsg(
          `Thank you! Your report has been submitted. Reference: ${data.reference_code}.${photoNote}`
        );
      } else if (res.status === 401) {
        signOut();
        setStatusKind("error");
        setStatusMsg("Your session expired. Please sign in again to submit.");
      } else {
        setStatusKind("error");
        setStatusMsg("We could not submit your report. Please check the details and try again.");
      }
    } catch {
      setStatusKind("error");
      setStatusMsg("Could not connect to the service right now. Please try again shortly.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AppShell>
      <div style={{ display: "grid", gap: "20px", width: "100%" }}>
        <div
          className="card"
          style={{
            padding: "22px 26px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            flexWrap: "wrap",
            gap: "14px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "14px" }}>
            <span
              className="kpi-icon-circle"
              style={{ width: "44px", height: "44px", margin: 0, background: "#dcfce7", color: "#14532d" }}
            >
              <MapPin size={22} />
            </span>
            <div>
              <h1 style={{ margin: 0, fontSize: "1.5rem" }}>{t.report.title}</h1>
              <p style={{ margin: "2px 0 0", fontSize: "0.9rem", color: "var(--muted)" }}>
                {t.report.subtitle}
              </p>
            </div>
          </div>
          {!isAuthenticated && (
            <Link href="/login?tab=login" className="btn-outline">
              {t.report.signInToSubmit}
            </Link>
          )}
        </div>

        <form onSubmit={handleSubmit} className="report-layout">
          <div className="report-main-col">
            {/* Step 1: Location */}
            <section className="report-section-card">
              <div className="report-section-head">
                <span className="step-badge">1</span>
                <div>
                  <h2 style={{ margin: 0, fontSize: "1.05rem" }}>{t.report.step1Title}</h2>
                  <p style={{ margin: "2px 0 0", fontSize: "0.82rem", color: "var(--muted)" }}>
                    {t.report.step1Sub}
                  </p>
                </div>
              </div>

              <div className="report-fields-3">
                <label className="report-field">
                  {t.report.latitude}
                  <input
                    type="number"
                    step="0.0001"
                    value={lat}
                    onChange={(e) => setLat(Number(e.target.value))}
                  />
                </label>
                <label className="report-field">
                  {t.report.longitude}
                  <input
                    type="number"
                    step="0.0001"
                    value={lng}
                    onChange={(e) => setLng(Number(e.target.value))}
                  />
                </label>
                <label className="report-field">
                  {t.report.roadType}
                  <select value={roadClass} onChange={(e) => setRoadClass(e.target.value)}>
                    <option value="E">{t.report.roadE}</option>
                    <option value="A">{t.report.roadA}</option>
                    <option value="B">{t.report.roadB}</option>
                    <option value="C">{t.report.roadC}</option>
                    <option value="D">{t.report.roadD}</option>
                    <option value="R">{t.report.roadR}</option>
                  </select>
                </label>
              </div>

              <label className="report-field">
                <span>{t.report.locationName}</span>
                <input
                  type="text"
                  readOnly
                  value={
                    lookingUpLoc
                      ? t.report.lookingUpLocation
                      : locationName || t.report.locationUnavailable
                  }
                  style={{
                    background: "#f1f5f9",
                    color: locationName ? "#0f172a" : "#64748b",
                    cursor: "default",
                  }}
                />
              </label>

              <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                <button type="button" className="filter-pill" onClick={detectGps}>
                  <Navigation size={14} /> {t.report.useLocation}
                </button>
                <button type="button" className="filter-pill" onClick={checkNearby} disabled={checkingNearby}>
                  <Search size={14} /> {checkingNearby ? t.report.checking : t.report.checkNearby}
                </button>
              </div>

              {nearbyChecked && nearby.length === 0 && (
                <div style={{ padding: "10px 14px", borderRadius: "10px", background: "#f0fdf4", color: "#166534", fontSize: "0.86rem", display: "flex", alignItems: "center", gap: "8px" }}>
                  <CheckCircle2 size={16} /> {t.report.noNearby}
                </div>
              )}

              {nearby.length > 0 && (
                <div style={{ padding: "14px", background: "#fff7ed", borderRadius: "12px", border: "1px solid #fed7aa", fontSize: "0.86rem", display: "grid", gap: "8px" }}>
                  <strong>{t.report.nearbyFound} ({nearby.length})</strong>
                  <div style={{ display: "grid", gap: "6px", maxHeight: "230px", overflowY: "auto", paddingRight: "2px" }}>
                    {nearby.map((n) => (
                      <div
                        key={n.id}
                        style={{
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "space-between",
                          gap: "10px",
                          padding: "8px 11px",
                          borderRadius: "9px",
                          background: "#ffffff",
                          border: "1px solid #fed7aa",
                        }}
                      >
                        <div style={{ display: "grid", gap: "2px", minWidth: 0 }}>
                          <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap" }}>
                            <strong style={{ color: "#0f172a", fontSize: "0.84rem" }}>
                              {n.reference_code}
                            </strong>
                            <span className="badge" style={{ fontSize: "0.7rem" }}>
                              {t.common.status[n.status as keyof typeof t.common.status] ?? n.status}
                            </span>
                          </div>
                          <span style={{ color: "#64748b", fontSize: "0.78rem", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                            {n.road_name ?? `${n.lat.toFixed(4)}, ${n.lng.toFixed(4)}`}
                          </span>
                        </div>
                        <Link
                          href={`/incidents/${n.id}`}
                          className="btn-outline"
                          style={{ padding: "5px 10px", fontSize: "0.76rem", whiteSpace: "nowrap" }}
                        >
                          {t.report.viewReport} &rarr;
                        </Link>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>

            {/* Step 2: Evidence & Description */}
            <section className="report-section-card">
              <div className="report-section-head">
                <span className="step-badge">2</span>
                <div>
                  <h2 style={{ margin: 0, fontSize: "1.05rem" }}>{t.report.step2Title}</h2>
                  <p style={{ margin: "2px 0 0", fontSize: "0.82rem", color: "var(--muted)" }}>
                    {t.report.step2Sub}
                  </p>
                </div>
              </div>

              <label className="upload-zone">
                <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                  <span className="kpi-icon-circle" style={{ margin: 0, background: "#dcfce7", color: "#14532d" }}>
                    <Camera size={18} />
                  </span>
                  <div>
                    <strong style={{ display: "block", fontSize: "0.9rem" }}>{t.report.photoTitle}</strong>
                    <span style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
                      {t.report.photoSub}
                    </span>
                  </div>
                </div>
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={handleFileChange}
                  style={{ fontSize: "0.82rem" }}
                />
              </label>
              {compressedInfo && (
                <span className="badge" style={{ width: "fit-content", background: "#dcfce7", color: "#166534" }}>
                  {compressedInfo}
                </span>
              )}

              <label className="report-field">
                {t.report.descriptionLabel}
                <textarea
                  rows={4}
                  value={rawText}
                  onChange={(e) => setRawText(e.target.value)}
                  placeholder={t.report.descriptionPlaceholder}
                />
              </label>
            </section>

            {/* Step 3: Submit */}
            <section className="report-section-card">
              <div className="report-section-head">
                <span className="step-badge">3</span>
                <div>
                  <h2 style={{ margin: 0, fontSize: "1.05rem" }}>{t.report.step3Title}</h2>
                  <p style={{ margin: "2px 0 0", fontSize: "0.82rem", color: "var(--muted)" }}>
                    {t.report.step3Sub}
                  </p>
                </div>
              </div>

              <ProgressActionButton
                type="submit"
                state={submitting ? "loading" : statusKind === "success" ? "success" : "idle"}
                idleLabel={isAuthenticated ? t.report.submit : t.report.signInRequiredBtn}
                loadingLabel={t.report.submitting}
                successLabel={t.motion.done}
                icon={<Send size={16} />}
                style={{ justifyContent: "center", padding: "14px 22px", fontSize: "0.96rem" }}
              />

              {statusMsg && (
                <div
                  style={{
                    padding: "12px 14px",
                    borderRadius: "11px",
                    background:
                      statusKind === "error"
                        ? "#fef2f2"
                        : statusKind === "success"
                          ? "#f0fdf4"
                          : "#f8fafc",
                    border: `1px solid ${
                      statusKind === "error"
                        ? "#fecaca"
                        : statusKind === "success"
                          ? "#bbf7d0"
                          : "#e2e8f0"
                    }`,
                    fontSize: "0.88rem",
                    fontWeight: 500,
                    color:
                      statusKind === "error"
                        ? "#991b1b"
                        : statusKind === "success"
                          ? "#166534"
                          : "#334155",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    flexWrap: "wrap",
                    gap: "10px",
                  }}
                >
                  <span>{statusMsg}</span>
                  {statusKind === "success" && statusMsg.includes("AP-PREVIEW-") && (
                    <Link href="/my-reports" style={{ fontWeight: 700, color: "#14532d", textDecoration: "none" }}>
                      View in My Reports &rarr;
                    </Link>
                  )}
                  {statusKind === "error" && statusMsg.includes("sign in") && (
                    <Link href="/login?tab=login" style={{ fontWeight: 700, color: "#991b1b", textDecoration: "none" }}>
                      Sign In &rarr;
                    </Link>
                  )}
                </div>
              )}
            </section>
          </div>

          {/* Right Sticky Summary */}
          <aside className="report-side-col">
            <div className="summary-card">
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "8px", flexWrap: "wrap" }}>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "7px", fontSize: "0.95rem", fontWeight: 700, color: "#14532d" }}>
                  <FileCheck2 size={17} /> {t.report.summaryTitle}
                </span>
                <span className="preview-chip">{t.report.pendingReview}</span>
              </div>

              <p style={{ margin: 0, fontSize: "0.82rem", color: "var(--muted)" }}>
                {t.report.summarySub}
              </p>

              <div className="summary-row">
                <span className="summary-label">{t.report.likelyAuthority}</span>
                <strong style={{ fontSize: "0.94rem", color: "var(--text)" }}>
                  {authorityPreview.authorityName}
                </strong>
                <span style={{ fontSize: "0.81rem", color: "var(--muted)" }}>{plainRationale}</span>
              </div>

              <div className="summary-row">
                <span className="summary-label">{t.report.urgencyLevel}</span>
                <span className={urgency.cls}>
                  <ShieldAlert size={13} /> {urgency.label}
                </span>
                <span style={{ fontSize: "0.81rem", color: "var(--muted)" }}>{urgency.note}</span>
              </div>

              <div className="summary-row">
                <span className="summary-label">{t.report.confidenceLabel}</span>
                <strong style={{ fontSize: "0.92rem", color: "var(--text)" }}>
                  {Math.round(authorityPreview.confidence * 100)}% {t.report.matchSuffix}
                </strong>
                <span style={{ fontSize: "0.8rem", color: "var(--muted)" }}>
                  {t.report.confidenceNote}
                </span>
              </div>
            </div>

            <div className="card" style={{ padding: "18px 20px", display: "grid", gap: "10px" }}>
              <strong style={{ fontSize: "0.9rem", display: "flex", alignItems: "center", gap: "7px" }}>
                <FileCheck2 size={16} color="#14532d" /> {t.report.nextTitle}
              </strong>
              <ol style={{ margin: 0, paddingLeft: "18px", display: "grid", gap: "6px", fontSize: "0.82rem", color: "var(--muted)" }}>
                <li>{t.report.next1}</li>
                <li>{t.report.next2}</li>
                <li>{t.report.next3}</li>
              </ol>
              <div style={{ display: "flex", alignItems: "flex-start", gap: "7px", fontSize: "0.78rem", color: "var(--muted)", background: "#f8fafc", padding: "9px 10px", borderRadius: "10px" }}>
                <Info size={14} style={{ flexShrink: 0, marginTop: "2px" }} />
                <span>{t.report.emergencyNote}</span>
              </div>
            </div>
          </aside>
        </form>
      </div>
    </AppShell>
  );
}

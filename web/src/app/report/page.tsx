"use client";

import { useState } from "react";
import { Camera, CheckCircle2, MapPin, Navigation, Search, Send } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import type { Locale } from "@/i18n/messages";
import type { PublicIncidentPin } from "@/lib/api";
import { compressImageToWebpOrJpeg } from "@/features/report/compressImage";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function ReportWizardPage() {
  const [locale, setLocale] = useState<Locale>("en");
  const [lat, setLat] = useState(6.9271);
  const [lng, setLng] = useState(79.8612);
  const [rawText, setRawText] = useState("");
  const [nearby, setNearby] = useState<PublicIncidentPin[]>([]);
  const [nearbyChecked, setNearbyChecked] = useState(false);
  const [checkingNearby, setCheckingNearby] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [compressedInfo, setCompressedInfo] = useState<string | null>(null);

  function detectGps() {
    if (!navigator.geolocation) {
      setStatusMsg("Geolocation is not supported by your browser; using manual coordinates.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLat(Number(pos.coords.latitude.toFixed(5)));
        setLng(Number(pos.coords.longitude.toFixed(5)));
        setStatusMsg("GPS coordinates updated.");
      },
      () => setStatusMsg("GPS permission denied; using manual coordinates.")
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
        setStatusMsg(`Nearby check failed (${res.status}).`);
        return;
      }
      const hits = (await res.json()) as PublicIncidentPin[];
      setNearby(hits);
      setNearbyChecked(true);
    } catch {
      setStatusMsg("Cannot reach backend API (http://localhost:8000). Start FastAPI to check live duplicates.");
    } finally {
      setCheckingNearby(false);
    }
  }

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const blob = await compressImageToWebpOrJpeg(file);
    setCompressedInfo(`Compressed ${(blob.size / 1024).toFixed(0)} KB (EXIF stripped)`);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setStatusMsg(null);
    try {
      const idempotencyKey = crypto.randomUUID();
      const token = typeof window !== "undefined" ? localStorage.getItem("apepura_access_token") : null;
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (token) {
        headers.Authorization = `Bearer ${token}`;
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
        }),
      });
      if (res.ok) {
        const data = (await res.json()) as { reference_code: string };
        setStatusMsg(`Submitted! Reference: ${data.reference_code}`);
      } else if (res.status === 401) {
        setStatusMsg("Please sign in via OTP (/api/v1/auth/otp/request) before submitting.");
      } else {
        setStatusMsg(`Submission failed (${res.status}). Check coordinates and try again.`);
      }
    } catch {
      setStatusMsg("Cannot reach backend API (http://localhost:8000). Start FastAPI to submit.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AppShell locale={locale} onLocaleChange={setLocale}>
      <div style={{ maxWidth: "700px", margin: "0 auto" }}>
        <div className="card" style={{ padding: "28px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "6px" }}>
            <span className="kpi-icon-circle" style={{ margin: 0, background: "#dcfce7", color: "#14532d" }}>
              <MapPin size={18} />
            </span>
            <div>
              <h1 style={{ margin: 0, fontSize: "1.45rem" }}>Report a Road Hazard</h1>
              <p style={{ margin: 0, fontSize: "0.86rem", color: "var(--muted)" }}>
                60-second intake • Sinhala, Tamil &amp; English supported
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit} style={{ display: "grid", gap: "16px", marginTop: "20px" }}>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
                Latitude
                <input
                  type="number"
                  step="0.0001"
                  value={lat}
                  onChange={(e) => setLat(Number(e.target.value))}
                  style={{ marginTop: "6px" }}
                />
              </label>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
                Longitude
                <input
                  type="number"
                  step="0.0001"
                  value={lng}
                  onChange={(e) => setLng(Number(e.target.value))}
                  style={{ marginTop: "6px" }}
                />
              </label>
            </div>

            <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
              <button type="button" className="filter-pill" onClick={detectGps}>
                <Navigation size={14} /> Use My GPS
              </button>
              <button type="button" className="filter-pill" onClick={checkNearby} disabled={checkingNearby}>
                <Search size={14} /> {checkingNearby ? "Checking..." : "Check Nearby Duplicates (100m)"}
              </button>
            </div>

            {nearbyChecked && nearby.length === 0 && (
              <div style={{ padding: "10px 14px", borderRadius: "10px", background: "#f0fdf4", color: "#166534", fontSize: "0.86rem", display: "flex", alignItems: "center", gap: "8px" }}>
                <CheckCircle2 size={16} /> No open duplicates found within 100m. You can submit a new report.
              </div>
            )}

            {nearby.length > 0 && (
              <div style={{ padding: "12px 14px", background: "#fff7ed", borderRadius: "10px", border: "1px solid #fed7aa" }}>
                <strong>Is this the same issue?</strong>
                <ul style={{ margin: "6px 0 0", paddingLeft: "18px" }}>
                  {nearby.map((n) => (
                    <li key={n.id}>
                      {n.reference_code} — {n.road_name ?? "Road"} ({n.status})
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
              <span style={{ display: "inline-flex", alignItems: "center", gap: "6px", marginBottom: "6px" }}>
                <Camera size={15} /> Photo (auto-compressed &le; 500 KB)
              </span>
              <input type="file" accept="image/jpeg,image/png,image/webp" onChange={handleFileChange} />
            </label>
            {compressedInfo && <span className="badge">{compressedInfo}</span>}

            <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
              Description (Sinhala / Tamil / English)
              <textarea
                rows={3}
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
                placeholder="Describe the pothole, drain blockage, or road damage..."
                style={{ marginTop: "6px" }}
              />
            </label>

            <button
              type="submit"
              className="btn-primary"
              disabled={submitting}
              style={{ justifyContent: "center", padding: "12px 20px" }}
            >
              <Send size={15} /> {submitting ? "Submitting..." : "Submit Report"}
            </button>
          </form>

          {statusMsg && (
            <div style={{ marginTop: "14px", padding: "10px 14px", borderRadius: "10px", background: "#f1f5f9", fontSize: "0.88rem", fontWeight: 500 }}>
              {statusMsg}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

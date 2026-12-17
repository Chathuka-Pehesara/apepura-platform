"use client";

import { useState } from "react";
import { fetchNearbyIncidents, type PublicIncidentPin } from "@/lib/api";
import { compressImageToWebpOrJpeg } from "@/features/report/compressImage";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function ReportWizardPage() {
  const [lat, setLat] = useState(6.9271);
  const [lng, setLng] = useState(79.8612);
  const [rawText, setRawText] = useState("");
  const [nearby, setNearby] = useState<PublicIncidentPin[]>([]);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [compressedInfo, setCompressedInfo] = useState<string | null>(null);

  async function checkNearby() {
    const hits = await fetchNearbyIncidents(lat, lng, 100);
    setNearby(hits);
  }

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const blob = await compressImageToWebpOrJpeg(file);
    setCompressedInfo(`Compressed ${(blob.size / 1024).toFixed(0)} KB (EXIF stripped)`);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const idempotencyKey = crypto.randomUUID();
    const res = await fetch(`${API_BASE}/reports`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        idempotency_key: idempotencyKey,
        category_code: "ROAD_INFRASTRUCTURE",
        lat,
        lng,
        location_source: "MANUAL_PIN",
        raw_text: rawText,
        language: "en",
      }),
    });
    if (res.ok) {
      const data = (await res.json()) as { reference_code: string };
      setStatusMsg(`Submitted! Reference: ${data.reference_code}`);
    } else {
      setStatusMsg("Sign in required or invalid coordinates.");
    }
  }

  return (
    <main className="animate-in" style={{ maxWidth: "680px", margin: "0 auto", padding: "24px" }}>
      <div className="card">
        <h1 style={{ marginTop: 0 }}>Report a Road Hazard</h1>
        <form onSubmit={handleSubmit} style={{ display: "grid", gap: "14px" }}>
        <label>
          Latitude
          <input
            type="number"
            step="0.0001"
            value={lat}
            onChange={(e) => setLat(Number(e.target.value))}
          />
        </label>
        <label>
          Longitude
          <input
            type="number"
            step="0.0001"
            value={lng}
            onChange={(e) => setLng(Number(e.target.value))}
          />
        </label>
        <button type="button" onClick={checkNearby}>
          Check Nearby Duplicates (100m)
        </button>

        {nearby.length > 0 && (
          <div style={{ padding: "12px", background: "#fff7ed", borderRadius: "8px" }}>
            <strong>Is this the same issue?</strong>
            <ul>
              {nearby.map((n) => (
                <li key={n.id}>
                  {n.reference_code} — {n.road_name ?? "Road"} ({n.status})
                </li>
              ))}
            </ul>
          </div>
        )}

        <label>
          Photo (auto-compressed &le; 500 KB)
          <input type="file" accept="image/jpeg,image/png,image/webp" onChange={handleFileChange} />
        </label>
        {compressedInfo && <small>{compressedInfo}</small>}

        <label>
          Description (Sinhala / Tamil / English)
          <textarea
            rows={3}
            value={rawText}
            onChange={(e) => setRawText(e.target.value)}
            placeholder="Describe the pothole, drain blockage, or road damage..."
          />
        </label>

        <button type="submit" className="btn-primary">
          Submit Report
        </button>
      </form>
      {statusMsg && <p className="badge" style={{ marginTop: "12px" }}>{statusMsg}</p>}
      </div>
    </main>
  );
}

"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { MapView } from "@/components/MapView";
import { MESSAGES, type Locale } from "@/i18n/messages";
import { fetchPublicIncidents, type PublicIncidentPin } from "@/lib/api";

export default function HomePage() {
  const [locale, setLocale] = useState<Locale>("en");
  const [incidents, setIncidents] = useState<PublicIncidentPin[]>([]);
  const t = MESSAGES[locale];

  useEffect(() => {
    void fetchPublicIncidents().then(setIncidents);
  }, []);

  return (
    <main style={{ maxWidth: "1100px", margin: "0 auto", padding: "24px" }}>
      <header
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "16px",
          gap: "12px",
          flexWrap: "wrap",
        }}
      >
        <div>
          <h1 style={{ margin: 0 }}>{t.appTitle}</h1>
          <p style={{ margin: "4px 0 0", color: "#555" }}>{t.tagline}</p>
        </div>
        <nav style={{ display: "flex", gap: "12px", alignItems: "center" }}>
          <Link href="/report">{t.reportIssue}</Link>
          <Link href="/my-reports">{t.myReports}</Link>
          <Link href="/admin">{t.adminConsole}</Link>
          <select
            aria-label="Language"
            value={locale}
            onChange={(e) => setLocale(e.target.value as Locale)}
          >
            <option value="en">English</option>
            <option value="si">සිංහල</option>
            <option value="ta">தமிழ்</option>
          </select>
        </nav>
      </header>

      <MapView incidents={incidents} />

      <section style={{ marginTop: "20px" }}>
        <h2>{t.nearbyTitle}</h2>
        {incidents.length === 0 ? (
          <p>{t.noIncidents}</p>
        ) : (
          <ul>
            {incidents.map((inc) => (
              <li key={inc.id}>
                <Link href={`/incidents/${inc.id}`}>
                  {inc.reference_code} — {inc.road_name ?? "Road"} ({inc.status})
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}

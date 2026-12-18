"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { KeyRound, Phone, ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import type { Locale } from "@/i18n/messages";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function LoginPage() {
  const router = useRouter();
  const [locale, setLocale] = useState<Locale>("en");
  const [identifier, setIdentifier] = useState("+94771234567");
  const [otpCode, setOtpCode] = useState("");
  const [step, setStep] = useState<"request" | "verify">("request");
  const [msg, setMsg] = useState<string | null>(null);

  async function handleRequestOtp(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const isPhone = identifier.trim().startsWith("+");
    const body = isPhone
      ? { phone_e164: identifier.trim(), lang: locale }
      : { email: identifier.trim(), lang: locale };

    try {
      const res = await fetch(`${API_BASE}/auth/otp/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (res.ok) {
        setStep("verify");
        setMsg("OTP sent! Check your SMS/email (or backend console in dev mode).");
      } else {
        setMsg("Enter a valid Sri Lankan phone (+947xxxxxxxx) or email.");
      }
    } catch {
      setMsg("Cannot reach backend API (http://localhost:8000).");
    }
  }

  async function handleVerifyOtp(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    try {
      const res = await fetch(`${API_BASE}/auth/otp/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          identifier: identifier.trim(),
          otp_code: otpCode.trim(),
          lang: locale,
        }),
      });
      if (res.ok) {
        const data = (await res.json()) as { access_token: string };
        localStorage.setItem("apepura_access_token", data.access_token);
        setMsg("Signed in! Redirecting to Report Hazard...");
        router.push("/report");
      } else {
        setMsg("Invalid or expired OTP code.");
      }
    } catch {
      setMsg("Cannot reach backend API (http://localhost:8000).");
    }
  }

  return (
    <AppShell locale={locale} onLocaleChange={setLocale}>
      <div style={{ maxWidth: "460px", margin: "20px auto" }}>
        <div className="card" style={{ padding: "28px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "8px" }}>
            <span className="kpi-icon-circle" style={{ margin: 0, background: "#dcfce7", color: "#14532d" }}>
              <ShieldCheck size={20} />
            </span>
            <div>
              <h1 style={{ margin: 0, fontSize: "1.35rem" }}>Sign In / Register</h1>
              <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--muted)" }}>
                Quick OTP verification — no password needed
              </p>
            </div>
          </div>

          {step === "request" ? (
            <form onSubmit={handleRequestOtp} style={{ display: "grid", gap: "14px", marginTop: "18px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px", marginBottom: "6px" }}>
                  <Phone size={14} /> Mobile (+947xxxxxxxx) or Email
                </span>
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="+94771234567"
                  required
                />
              </label>
              <button type="submit" className="btn-primary" style={{ justifyContent: "center" }}>
                Send OTP Code
              </button>
            </form>
          ) : (
            <form onSubmit={handleVerifyOtp} style={{ display: "grid", gap: "14px", marginTop: "18px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px", marginBottom: "6px" }}>
                  <KeyRound size={14} /> 6-Digit OTP Code
                </span>
                <input
                  type="text"
                  maxLength={6}
                  value={otpCode}
                  onChange={(e) => setOtpCode(e.target.value)}
                  placeholder="123456"
                  required
                />
              </label>
              <button type="submit" className="btn-primary" style={{ justifyContent: "center" }}>
                Verify &amp; Sign In
              </button>
            </form>
          )}

          {msg && (
            <div style={{ marginTop: "14px", padding: "10px 12px", borderRadius: "10px", background: "#f1f5f9", fontSize: "0.86rem" }}>
              {msg}
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

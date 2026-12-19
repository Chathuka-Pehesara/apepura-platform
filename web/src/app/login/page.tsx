"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  CheckCircle2,
  Eye,
  KeyRound,
  Lock,
  LogIn,
  Mail,
  MapPin,
  Phone,
  ShieldCheck,
  User,
  UserPlus,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useLocale } from "@/i18n/LocaleProvider";
import { useAuthSession } from "@/lib/auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

function LoginFormContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { signIn } = useAuthSession();
  const { locale, t } = useLocale();

  const [tab, setTab] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [identifier, setIdentifier] = useState("+94771234567");
  const [otpCode, setOtpCode] = useState("");
  const [step, setStep] = useState<"request" | "verify">("request");
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    const param = searchParams.get("tab");
    if (param === "register") setTab("register");
    else if (param === "login") setTab("login");
  }, [searchParams]);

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
        setMsg("Verification code sent! Check your phone or email.");
      } else {
        setMsg("Enter a valid Sri Lankan phone (+947xxxxxxxx) or email address.");
      }
    } catch {
      setMsg("The sign-in service is offline right now. Use Preview Access below to explore the app.");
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
        signIn({
          id: "live-user",
          name: fullName.trim() || "ApePura Citizen",
          identifier: identifier.trim(),
          role: "CITIZEN",
          accessToken: data.access_token,
          isPreview: false,
        });
        router.push("/");
      } else {
        setMsg("Invalid or expired verification code.");
      }
    } catch {
      setMsg("Cannot reach the sign-in service right now.");
    }
  }

  function enterPreview(role: "CITIZEN" | "ADMIN") {
    signIn({
      id: role === "ADMIN" ? "preview-admin-01" : "preview-citizen-01",
      name: role === "ADMIN" ? "Platform Admin" : "Nimal Perera",
      identifier: role === "ADMIN" ? "admin@apepura.lk" : "+94771234567",
      role,
      accessToken: null,
      isPreview: true,
    });
    router.push(role === "ADMIN" ? "/admin" : "/");
  }

  return (
    <AppShell>
      <div className="auth-split">
        {/* Left Brand Showcase Panel */}
        <div className="auth-brand-panel">
          <div style={{ display: "grid", gap: "18px" }}>
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "10px",
                background: "rgba(255,255,255,0.14)",
                padding: "8px 14px",
                borderRadius: "999px",
                width: "fit-content",
                fontSize: "0.82rem",
                fontWeight: 600,
              }}
            >
              <ShieldCheck size={16} /> Community Road Safety Network
            </div>
            <h1 style={{ margin: 0, fontSize: "2rem", lineHeight: 1.2, fontWeight: 800 }}>
              {t.home.heroTitle}
            </h1>
            <p style={{ margin: 0, fontSize: "0.95rem", lineHeight: 1.6, color: "rgba(255,255,255,0.86)", maxWidth: "460px" }}>
              {t.home.heroSub}
            </p>
          </div>

          <div style={{ display: "grid", gap: "12px" }}>
            <div className="auth-feature-item">
              <span className="auth-feature-icon"><MapPin size={18} /></span>
              <div>
                <strong style={{ display: "block", fontSize: "0.9rem" }}>Report hazards in under a minute</strong>
                <span style={{ fontSize: "0.8rem", color: "rgba(255,255,255,0.8)" }}>
                  Pin a location, add a photo, and write in Sinhala, Tamil, or English.
                </span>
              </div>
            </div>
            <div className="auth-feature-item">
              <span className="auth-feature-icon"><Users size={18} /></span>
              <div>
                <strong style={{ display: "block", fontSize: "0.9rem" }}>Verified by neighbours &amp; moderators</strong>
                <span style={{ fontSize: "0.8rem", color: "rgba(255,255,255,0.8)" }}>
                  Community confirmations help identify urgent road problems faster.
                </span>
              </div>
            </div>
            <div className="auth-feature-item">
              <span className="auth-feature-icon"><Lock size={18} /></span>
              <div>
                <strong style={{ display: "block", fontSize: "0.9rem" }}>Your privacy stays protected</strong>
                <span style={{ fontSize: "0.8rem", color: "rgba(255,255,255,0.8)" }}>
                  Phone numbers and personal details are never shared on the public map.
                </span>
              </div>
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.8rem", color: "rgba(255,255,255,0.75)" }}>
            <CheckCircle2 size={15} /> Protected under Sri Lanka PDPA No. 9 of 2022
          </div>
        </div>

        {/* Right Interactive Form Panel */}
        <div className="auth-form-panel">
          <div>
            <h2 style={{ margin: 0, fontSize: "1.55rem", fontWeight: 800 }}>
              {tab === "login" ? t.login.welcomeBack : t.login.createTitle}
            </h2>
            <p style={{ margin: "4px 0 0", fontSize: "0.88rem", color: "var(--muted)" }}>
              {tab === "login" ? t.login.loginSub : t.login.registerSub}
            </p>
          </div>

          <div className="tab-bar" style={{ width: "100%", display: "grid", gridTemplateColumns: "1fr 1fr" }}>
            <button
              type="button"
              className={tab === "login" ? "tab-btn tab-btn-active" : "tab-btn"}
              style={{ justifyContent: "center" }}
              onClick={() => {
                setTab("login");
                setStep("request");
                setMsg(null);
              }}
            >
              <LogIn size={14} /> {t.login.tabSignIn}
            </button>
            <button
              type="button"
              className={tab === "register" ? "tab-btn tab-btn-active" : "tab-btn"}
              style={{ justifyContent: "center" }}
              onClick={() => {
                setTab("register");
                setStep("request");
                setMsg(null);
              }}
            >
              <UserPlus size={14} /> {t.login.tabRegister}
            </button>
          </div>

          {step === "request" ? (
            <form onSubmit={handleRequestOtp} style={{ display: "grid", gap: "14px" }}>
              {tab === "register" && (
                <label className="report-field">
                  <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                    <User size={14} /> {t.login.fullName}
                  </span>
                  <input
                    type="text"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="e.g. Nimal Perera"
                    required
                  />
                </label>
              )}

              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  {identifier.trim().startsWith("+") ? <Phone size={14} /> : <Mail size={14} />}
                  {t.login.identifier}
                </span>
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="+94771234567 or you@example.com"
                  required
                />
              </label>

              <button type="submit" className="btn-primary" style={{ justifyContent: "center", padding: "12px 18px" }}>
                {tab === "login" ? t.login.continueOtp : t.login.createVerify}
              </button>
            </form>
          ) : (
            <form onSubmit={handleVerifyOtp} style={{ display: "grid", gap: "14px" }}>
              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <KeyRound size={14} /> {t.login.otpLabel}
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
              <button type="submit" className="btn-primary" style={{ justifyContent: "center", padding: "12px 18px" }}>
                {t.login.verifyBtn}
              </button>
              <button
                type="button"
                className="btn-outline"
                style={{ justifyContent: "center" }}
                onClick={() => setStep("request")}
              >
                {t.login.changeId}
              </button>
            </form>
          )}

          {msg && (
            <div style={{ padding: "11px 13px", borderRadius: "10px", background: "#f1f5f9", fontSize: "0.84rem" }}>
              {msg}
            </div>
          )}

          <div
            style={{
              marginTop: "6px",
              padding: "16px",
              borderRadius: "14px",
              background: "#f8fafc",
              border: "1px dashed rgba(15, 23, 42, 0.16)",
              display: "grid",
              gap: "10px",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <Eye size={15} color="#b45309" />
              <strong style={{ fontSize: "0.85rem" }}>{t.login.previewTitle}</strong>
            </div>
            <p style={{ margin: 0, fontSize: "0.79rem", color: "var(--muted)" }}>{t.login.previewSub}</p>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px" }}>
              <button type="button" className="btn-outline" style={{ justifyContent: "center" }} onClick={() => enterPreview("CITIZEN")}>
                <User size={14} /> {t.login.previewCitizen}
              </button>
              <button
                type="button"
                className="btn-outline"
                style={{ justifyContent: "center", borderColor: "#86efac", color: "#14532d" }}
                onClick={() => enterPreview("ADMIN")}
              >
                <ShieldCheck size={14} /> {t.login.previewAdmin}
              </button>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginFormContent />
    </Suspense>
  );
}

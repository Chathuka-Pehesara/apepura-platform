"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  ArrowRight,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  LogIn,
  Mail,
  Phone,
  ShieldCheck,
  User,
  UserPlus,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useLocale } from "@/i18n/LocaleProvider";
import { useAuthSession } from "@/lib/auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

type RegisterStep = "details" | "verify" | "set-password";

function LoginFormContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { signIn } = useAuthSession();
  const { locale, t } = useLocale();

  const [tab, setTab] = useState<"login" | "register">("login");
  const [registerStep, setRegisterStep] = useState<RegisterStep>("details");

  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [otpCode, setOtpCode] = useState("");
  const [verifiedToken, setVerifiedToken] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    const param = searchParams.get("tab");
    if (param === "register") {
      setTab("register");
      setRegisterStep("details");
    } else if (param === "login") {
      setTab("login");
    }
  }, [searchParams]);

  async function handlePasswordSignIn(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const normalizedEmail = email.trim().toLowerCase();
    if (!normalizedEmail.includes("@")) {
      setMsg("Please enter a valid email address.");
      return;
    }
    if (password.length < 8) {
      setMsg("Password must be at least 8 characters.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE}/auth/password/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: normalizedEmail, password }),
      });
      if (res.ok) {
        const data = (await res.json()) as {
          access_token: string;
          user?: { display_name?: string; roles?: string[] };
        };
        const isStaff = (data.user?.roles ?? []).some((r) =>
          ["MODERATOR", "AUTHORITY_REP", "AUTHORITY_ADMIN", "SUPER_ADMIN"].includes(r)
        );
        signIn({
          id: "live-user",
          name: data.user?.display_name || normalizedEmail.split("@")[0],
          identifier: normalizedEmail,
          role: isStaff ? "ADMIN" : "CITIZEN",
          accessToken: data.access_token,
          isPreview: false,
        });
        router.push("/");
      } else if (res.status === 404) {
        setMsg("Password sign-in endpoint is not enabled on the backend yet. Use Preview Mode below.");
      } else {
        setMsg("Incorrect email or password.");
      }
    } catch {
      setMsg("Sign-in service is offline right now. Use Preview Mode below to explore.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRequestOtp(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const normalizedEmail = email.trim().toLowerCase();
    if (!normalizedEmail.includes("@")) {
      setMsg("Please enter a valid email address.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE}/auth/otp/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: normalizedEmail, lang: locale }),
      });
      if (res.ok) {
        setRegisterStep("verify");
      } else {
        setMsg("Could not send the code. Please check your email address and try again.");
      }
    } catch {
      setMsg("Sign-in service is offline right now. Use Preview Mode below to explore.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleVerifyOtp(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const normalizedEmail = email.trim().toLowerCase();
    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE}/auth/otp/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          identifier: normalizedEmail,
          otp_code: otpCode.trim(),
          lang: locale,
        }),
      });
      if (res.ok) {
        const data = (await res.json()) as { access_token: string };
        setVerifiedToken(data.access_token);
        setPassword("");
        setConfirmPassword("");
        setRegisterStep("set-password");
      } else {
        setMsg("Invalid or expired verification code.");
      }
    } catch {
      setMsg("Cannot reach the sign-in service right now.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleSetPassword(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    if (password.length < 8) {
      setMsg("Password must be at least 8 characters.");
      return;
    }
    if (password !== confirmPassword) {
      setMsg("Passwords do not match.");
      return;
    }

    const normalizedEmail = email.trim().toLowerCase();
    setSubmitting(true);
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (verifiedToken) headers.Authorization = `Bearer ${verifiedToken}`;
      await fetch(`${API_BASE}/auth/password/set`, {
        method: "POST",
        headers,
        body: JSON.stringify({
          email: normalizedEmail,
          full_name: fullName.trim(),
          phone: phone.trim(),
          password,
        }),
      }).catch(() => undefined);

      signIn({
        id: "live-user",
        name: fullName.trim() || normalizedEmail.split("@")[0],
        identifier: normalizedEmail,
        role: "CITIZEN",
        accessToken: verifiedToken,
        isPreview: !verifiedToken,
      });
      router.push("/");
    } finally {
      setSubmitting(false);
    }
  }

  function enterPreview(role: "CITIZEN" | "ADMIN") {
    signIn({
      id: role === "ADMIN" ? "preview-admin-01" : "preview-citizen-01",
      name: role === "ADMIN" ? "Platform Admin" : fullName.trim() || "Nimal Perera",
      identifier:
        role === "ADMIN" ? "admin@apepura.lk" : email.trim().toLowerCase() || "citizen@apepura.lk",
      role,
      accessToken: null,
      isPreview: true,
    });
    router.push(role === "ADMIN" ? "/admin" : "/");
  }

  const heading =
    tab === "login"
      ? t.login.welcomeBack
      : registerStep === "set-password"
        ? t.login.setPasswordTitle
        : t.login.createTitle;

  const subheading =
    tab === "login"
      ? t.login.loginSub
      : registerStep === "verify"
        ? `${t.login.otpSentTo} ${email.trim().toLowerCase()}`
        : registerStep === "set-password"
          ? t.login.setPasswordSub
          : t.login.registerSub;

  return (
    <AppShell>
      <div className="auth-split">
        {/* Left Photographic Visual Panel */}
        <div className="auth-brand-panel">
          <div className="auth-brand-badge">
            <ShieldCheck size={15} />
            <span>{t.login.brandEyebrow}</span>
          </div>

          <div className="auth-brand-copy">
            <h1>{t.login.brandHeadline}</h1>
            <p>{t.login.brandSub}</p>
          </div>
        </div>

        {/* Right Clean Form Panel */}
        <div className="auth-form-panel">
          <div>
            <h2 style={{ margin: 0, fontSize: "1.6rem", fontWeight: 800, letterSpacing: "-0.02em" }}>
              {heading}
            </h2>
            <p style={{ margin: "6px 0 0", fontSize: "0.88rem", color: "var(--muted)" }}>
              {subheading}
            </p>
          </div>

          {(tab === "login" || registerStep === "details") && (
            <div className="tab-bar" style={{ width: "100%", display: "grid", gridTemplateColumns: "1fr 1fr" }}>
              <button
                type="button"
                className={tab === "login" ? "tab-btn tab-btn-active" : "tab-btn"}
                style={{ justifyContent: "center" }}
                onClick={() => {
                  setTab("login");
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
                  setRegisterStep("details");
                  setMsg(null);
                }}
              >
                <UserPlus size={14} /> {t.login.tabRegister}
              </button>
            </div>
          )}

          {/* SIGN IN: Email + Password */}
          {tab === "login" && (
            <form onSubmit={handlePasswordSignIn} style={{ display: "grid", gap: "14px" }}>
              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Mail size={14} /> {t.login.emailLabel}
                </span>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder={t.login.emailPlaceholder}
                  autoComplete="email"
                  required
                />
              </label>

              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Lock size={14} /> {t.login.passwordLabel}
                </span>
                <div style={{ position: "relative", display: "flex", alignItems: "center" }}>
                  <input
                    type={showPassword ? "text" : "password"}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={t.login.passwordPlaceholder}
                    autoComplete="current-password"
                    style={{ paddingRight: "42px" }}
                    required
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    onClick={() => setShowPassword((prev) => !prev)}
                    style={{
                      position: "absolute",
                      right: "10px",
                      border: "none",
                      background: "transparent",
                      color: "var(--muted)",
                      cursor: "pointer",
                      display: "grid",
                      placeItems: "center",
                    }}
                  >
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </label>

              <button
                type="submit"
                className="btn-primary"
                disabled={submitting}
                style={{ justifyContent: "center", padding: "13px 18px", marginTop: "4px" }}
              >
                {t.login.signInSubmit}
                <ArrowRight size={15} />
              </button>
            </form>
          )}

          {/* REGISTER STEP 1: Name, Phone, Email */}
          {tab === "register" && registerStep === "details" && (
            <form onSubmit={handleRequestOtp} style={{ display: "grid", gap: "14px" }}>
              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <User size={14} /> {t.login.fullName}
                </span>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Nimal Perera"
                  autoComplete="name"
                  required
                />
              </label>

              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Phone size={14} /> {t.login.phoneLabel}
                </span>
                <input
                  type="tel"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder={t.login.phonePlaceholder}
                  autoComplete="tel"
                  required
                />
              </label>

              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Mail size={14} /> {t.login.emailLabel}
                </span>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder={t.login.emailPlaceholder}
                  autoComplete="email"
                  required
                />
              </label>

              <button
                type="submit"
                className="btn-primary"
                disabled={submitting}
                style={{ justifyContent: "center", padding: "13px 18px", marginTop: "4px" }}
              >
                {t.login.createVerify}
                <ArrowRight size={15} />
              </button>
            </form>
          )}

          {/* REGISTER STEP 2: Verify Email Code */}
          {tab === "register" && registerStep === "verify" && (
            <form onSubmit={handleVerifyOtp} style={{ display: "grid", gap: "14px" }}>
              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <KeyRound size={14} /> {t.login.otpLabel}
                </span>
                <input
                  type="text"
                  inputMode="numeric"
                  className="auth-otp-input"
                  maxLength={6}
                  value={otpCode}
                  onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, ""))}
                  placeholder="000000"
                  required
                />
              </label>
              <button
                type="submit"
                className="btn-primary"
                disabled={submitting}
                style={{ justifyContent: "center", padding: "13px 18px" }}
              >
                {t.login.verifyBtn}
              </button>
              <button
                type="button"
                className="btn-outline"
                style={{ justifyContent: "center" }}
                onClick={() => {
                  setRegisterStep("details");
                  setOtpCode("");
                  setMsg(null);
                }}
              >
                {t.login.changeId}
              </button>
            </form>
          )}

          {/* REGISTER STEP 3: Set Password */}
          {tab === "register" && registerStep === "set-password" && (
            <form onSubmit={handleSetPassword} style={{ display: "grid", gap: "14px" }}>
              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Lock size={14} /> {t.login.passwordLabel}
                </span>
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={t.login.passwordHint}
                  autoComplete="new-password"
                  minLength={8}
                  required
                />
              </label>

              <label className="report-field">
                <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
                  <Lock size={14} /> {t.login.confirmPasswordLabel}
                </span>
                <input
                  type={showPassword ? "text" : "password"}
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder={t.login.confirmPasswordPlaceholder}
                  autoComplete="new-password"
                  minLength={8}
                  required
                />
              </label>

              <button
                type="submit"
                className="btn-primary"
                disabled={submitting}
                style={{ justifyContent: "center", padding: "13px 18px", marginTop: "4px" }}
              >
                {t.login.completeRegBtn}
                <ArrowRight size={15} />
              </button>
            </form>
          )}

          {msg && (
            <div style={{ padding: "10px 13px", borderRadius: "10px", background: "#fef2f2", color: "#991b1b", fontSize: "0.84rem" }}>
              {msg}
            </div>
          )}

          <div className="auth-privacy-line">
            <Lock size={13} />
            <span>{t.login.privacyNote}</span>
          </div>

          <div className="auth-preview-bar">
            <span style={{ fontSize: "0.78rem", color: "var(--muted)", fontWeight: 500 }}>
              {t.login.previewTitle}
            </span>
            <div style={{ display: "flex", gap: "8px" }}>
              <button
                type="button"
                className="btn-outline"
                style={{ padding: "5px 12px", fontSize: "0.78rem" }}
                onClick={() => enterPreview("CITIZEN")}
              >
                {t.login.previewCitizen}
              </button>
              <button
                type="button"
                className="btn-outline"
                style={{ padding: "5px 12px", fontSize: "0.78rem", borderColor: "#86efac", color: "#14532d" }}
                onClick={() => enterPreview("ADMIN")}
              >
                {t.login.previewAdmin}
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

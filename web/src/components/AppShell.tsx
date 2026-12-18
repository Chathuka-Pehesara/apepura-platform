"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { MESSAGES, type Locale } from "@/i18n/messages";

interface AppShellProps {
  locale: Locale;
  onLocaleChange: (locale: Locale) => void;
  children: ReactNode;
}

export function AppShell({ locale, onLocaleChange, children }: AppShellProps) {
  const pathname = usePathname();
  const t = MESSAGES[locale];

  const navItems = [
    { href: "/", label: "Live Map", icon: "M12 21s-6-5.33-6-10a6 6 0 1 1 12 0c0 4.67-6 10-6 10zm0-8a2 2 0 1 0 0-4 2 2 0 0 0 0 4z" },
    { href: "/report", label: t.reportIssue, icon: "M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7M18.5 2.5a2.12 2.12 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" },
    { href: "/my-reports", label: t.myReports, icon: "M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2m-6 7h6m-6 4h4" },
    { href: "/admin", label: t.adminConsole, icon: "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10zm-1.5-8.5 2 2 4-4" },
  ];

  return (
    <div className="app-frame">
      <header className="glass-header">
        <div className="header-inner">
          <Link href="/" className="brand-link">
            <img
              src="/brand/apepura-logo-name.png"
              alt="ApePura Safer Roads"
              height={36}
              style={{ width: "auto", objectFit: "contain" }}
            />
          </Link>

          <nav className="nav-group" aria-label="Primary">
            {navItems.map((item) => {
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={active ? "nav-pill nav-pill-active" : "nav-pill"}
                  style={{ display: "inline-flex", alignItems: "center", gap: "7px" }}
                >
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d={item.icon} />
                  </svg>
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="header-right">
            <div className="locale-switch" role="group" aria-label="Language">
              {(["en", "si", "ta"] as Locale[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => onLocaleChange(code)}
                  className={locale === code ? "locale-btn locale-btn-active" : "locale-btn"}
                >
                  {code === "en" ? "EN" : code === "si" ? "සිං" : "தமிழ்"}
                </button>
              ))}
            </div>
            <Link href="/login" className="avatar-btn" aria-label="Sign In / Profile" style={{ width: "auto", padding: "4px 10px 4px 6px", gap: "6px", display: "inline-flex", alignItems: "center" }}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" style={{ color: "var(--primary)" }}>
                <path d="M12 12a5 5 0 1 0-5-5 5 5 0 0 0 5 5zm0 2c-4.42 0-8 2.24-8 5v1h16v-1c0-2.76-3.58-5-8-5z" />
              </svg>
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <path d="m6 9 6 6 6-6" />
              </svg>
            </Link>
          </div>
        </div>
      </header>

      <main className="page-container animate-in">{children}</main>
    </div>
  );
}

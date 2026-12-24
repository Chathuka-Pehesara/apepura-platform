"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  ChevronDown,
  ClipboardList,
  Globe2,
  LogIn,
  LogOut,
  MapPin,
  PenSquare,
  ShieldCheck,
  User,
  UserPlus,
} from "lucide-react";
import { useLocale, type Locale } from "@/i18n/LocaleProvider";
import { useAuthSession } from "@/lib/auth";

interface AppShellProps {
  locale?: Locale;
  onLocaleChange?: (locale: Locale) => void;
  children: ReactNode;
}

const ROLE_LABEL: Record<string, string> = {
  GUEST: "Guest",
  CITIZEN: "Citizen",
  MODERATOR: "Moderator",
  AUTHORITY: "Authority",
  ADMIN: "Platform Admin",
};

export function AppShell({ onLocaleChange, children }: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const { locale, setLocale, t } = useLocale();
  const { user, role, isAuthenticated, isStaff, signOut } = useAuthSession();
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const navItems = [
    { href: "/", label: t.nav.liveMap, icon: MapPin, visible: true },
    { href: "/report", label: t.nav.reportIssue, icon: PenSquare, visible: true },
    { href: "/my-reports", label: t.nav.myReports, icon: ClipboardList, visible: isAuthenticated },
    { href: "/admin", label: t.nav.adminConsole, icon: ShieldCheck, visible: isStaff },
  ].filter((item) => item.visible);

  function handleLocaleSelect(code: Locale) {
    setLocale(code);
    onLocaleChange?.(code);
  }

  function handleSignOut() {
    signOut();
    setMenuOpen(false);
    if (pathname === "/admin" || pathname === "/my-reports") {
      router.push("/");
    }
  }

  return (
    <div className="app-frame">
      <header className="glass-header">
        <div className="header-inner">
          <Link href="/" className="brand-link">
            <img
              src="/brand/apepura-logo-name.png"
              alt="ApePura Safer Roads"
              height={34}
              style={{ width: "auto", objectFit: "contain" }}
            />
            <span className="brand-tag">Sri Lanka</span>
          </Link>

          <nav className="nav-group" aria-label="Primary">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={active ? "nav-pill nav-pill-active" : "nav-pill"}
                >
                  <Icon size={15} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          <div className="header-right">
            <div className="locale-switch" role="group" aria-label="Language">
              <Globe2 size={14} color="#64748b" style={{ marginLeft: "6px", marginRight: "2px", flexShrink: 0 }} />
              {(["en", "si", "ta"] as Locale[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => handleLocaleSelect(code)}
                  className={locale === code ? "locale-btn locale-btn-active" : "locale-btn"}
                >
                  {code === "en" ? "EN" : code === "si" ? "සිං" : "தமிழ்"}
                </button>
              ))}
            </div>

            <div className="profile-menu-wrap" ref={menuRef}>
              <button
                type="button"
                className="avatar-btn profile-trigger"
                aria-label="Account menu"
                aria-expanded={menuOpen}
                onClick={() => setMenuOpen((prev) => !prev)}
              >
                <span className="avatar-circle">
                  {isAuthenticated && user ? user.name.charAt(0).toUpperCase() : <User size={15} />}
                </span>
                {isAuthenticated && user && (
                  <span className="profile-trigger-name">{user.name.split(" ")[0]}</span>
                )}
                <ChevronDown size={13} color="#475569" />
              </button>

              {menuOpen && (
                <div className="profile-dropdown" role="menu">
                  {isAuthenticated && user ? (
                    <>
                      <div className="profile-dropdown-header">
                        <strong style={{ fontSize: "0.9rem", display: "block" }}>{user.name}</strong>
                        <span style={{ fontSize: "0.78rem", color: "var(--muted)", display: "block" }}>
                          {user.identifier}
                        </span>
                        <div style={{ display: "flex", gap: "6px", marginTop: "6px", flexWrap: "wrap" }}>
                          <span className={`role-badge role-${role.toLowerCase()}`}>
                            {ROLE_LABEL[role] ?? role}
                          </span>
                          {user.isPreview && <span className="preview-chip">{t.nav.preview}</span>}
                        </div>
                      </div>
                      <div className="profile-dropdown-divider" />
                      <Link href="/my-reports" className="profile-dropdown-item" onClick={() => setMenuOpen(false)}>
                        <ClipboardList size={15} /> {t.nav.myReportsPrivacy}
                      </Link>
                      {isStaff && (
                        <Link href="/admin" className="profile-dropdown-item" onClick={() => setMenuOpen(false)}>
                          <ShieldCheck size={15} /> {t.nav.adminConsole}
                        </Link>
                      )}
                      <div className="profile-dropdown-divider" />
                      <button type="button" className="profile-dropdown-item profile-signout" onClick={handleSignOut}>
                        <LogOut size={15} /> {t.nav.signOut}
                      </button>
                    </>
                  ) : (
                    <>
                      <div className="profile-dropdown-header">
                        <strong style={{ fontSize: "0.9rem", display: "block" }}>{t.nav.welcomeTitle}</strong>
                        <span style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                          {t.nav.welcomeSub}
                        </span>
                      </div>
                      <div className="profile-dropdown-divider" />
                      <Link
                        href="/login?tab=login"
                        className="profile-dropdown-item"
                        onClick={() => setMenuOpen(false)}
                      >
                        <LogIn size={15} /> {t.nav.signIn}
                      </Link>
                      <Link
                        href="/login?tab=register"
                        className="profile-dropdown-item"
                        onClick={() => setMenuOpen(false)}
                      >
                        <UserPlus size={15} /> {t.nav.createAccount}
                      </Link>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <main className="page-container animate-in">{children}</main>

      <footer className="site-footer">
        <div className="footer-inner">
          <div className="footer-grid">
            <div style={{ display: "grid", gap: "10px" }}>
              <Link href="/" className="brand-link" style={{ width: "fit-content" }}>
                <img
                  src="/brand/apepura-logo-name.png"
                  alt="ApePura"
                  height={30}
                  style={{ width: "auto", objectFit: "contain" }}
                />
              </Link>
              <p style={{ margin: 0, fontSize: "0.86rem", color: "#64748b", maxWidth: "380px", lineHeight: 1.55 }}>
                {t.home.heroSub}
              </p>
            </div>

            <div>
              <h3 className="footer-heading">Explore</h3>
              <div className="footer-links">
                <Link href="/" className="footer-link">{t.nav.liveMap}</Link>
                <Link href="/report" className="footer-link">{t.nav.reportIssue}</Link>
                {isAuthenticated && (
                  <Link href="/my-reports" className="footer-link">{t.nav.myReports}</Link>
                )}
                {isStaff && (
                  <Link href="/admin" className="footer-link">{t.nav.adminConsole}</Link>
                )}
              </div>
            </div>

            <div style={{ display: "grid", gap: "10px" }}>
              <h3 className="footer-heading" style={{ marginBottom: 0 }}>Privacy &amp; Language</h3>
              <p style={{ margin: 0, fontSize: "0.83rem", color: "#64748b", lineHeight: 1.5 }}>
                Private phone numbers and account details are never shown on the public map.
              </p>
              <div className="footer-lang-row">
                {(["en", "si", "ta"] as Locale[]).map((code) => (
                  <button
                    key={code}
                    type="button"
                    onClick={() => handleLocaleSelect(code)}
                    className={
                      locale === code ? "footer-lang-btn footer-lang-btn-active" : "footer-lang-btn"
                    }
                  >
                    {code === "en" ? "English" : code === "si" ? "සිංහල" : "தமிழ்"}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="footer-bottom">
            <span>© {new Date().getFullYear()} ApePura — Independent Civic Platform for Sri Lanka</span>
            <span>PDPA No. 9 of 2022 compliant</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

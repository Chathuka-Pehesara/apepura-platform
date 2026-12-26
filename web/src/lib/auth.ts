"use client";

import { useEffect, useState } from "react";

export type UserRole = "GUEST" | "CITIZEN" | "MODERATOR" | "AUTHORITY" | "ADMIN";

export interface SessionUser {
  id: string;
  name: string;
  identifier: string;
  role: UserRole;
  accessToken: string | null;
  isPreview: boolean;
}

const SESSION_KEY = "apepura_session";
const TOKEN_KEY = "apepura_access_token";

export function isStaffRole(role: UserRole): boolean {
  return role === "MODERATOR" || role === "AUTHORITY" || role === "ADMIN";
}

function isJwtExpired(token: string | null | undefined): boolean {
  if (!token) return false;
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return false;
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const json = atob(base64);
    const payload = JSON.parse(json) as { exp?: number };
    if (typeof payload.exp !== "number") return false;
    return Date.now() >= payload.exp * 1000;
  } catch {
    return false;
  }
}

export function getStoredSession(): SessionUser | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as SessionUser;
    if (parsed.accessToken && isJwtExpired(parsed.accessToken)) {
      localStorage.removeItem(SESSION_KEY);
      localStorage.removeItem(TOKEN_KEY);
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

export function saveSession(user: SessionUser | null): void {
  if (typeof window === "undefined") return;
  if (!user) {
    localStorage.removeItem(SESSION_KEY);
    localStorage.removeItem(TOKEN_KEY);
  } else {
    localStorage.setItem(SESSION_KEY, JSON.stringify(user));
    if (user.accessToken) {
      localStorage.setItem(TOKEN_KEY, user.accessToken);
    } else {
      localStorage.removeItem(TOKEN_KEY);
    }
  }
  window.dispatchEvent(new Event("apepura-auth-change"));
}

export function useAuthSession() {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const sync = () => setUser(getStoredSession());
    sync();
    setReady(true);
    window.addEventListener("apepura-auth-change", sync);
    window.addEventListener("storage", sync);
    window.addEventListener("focus", sync);
    const timer = window.setInterval(sync, 30_000);
    return () => {
      window.removeEventListener("apepura-auth-change", sync);
      window.removeEventListener("storage", sync);
      window.removeEventListener("focus", sync);
      window.clearInterval(timer);
    };
  }, []);

  const role: UserRole = user?.role ?? "GUEST";

  return {
    user,
    role,
    ready,
    isAuthenticated: Boolean(user),
    isStaff: isStaffRole(role),
    signIn: (next: SessionUser) => saveSession(next),
    signOut: () => saveSession(null),
  };
}

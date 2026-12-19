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

export function getStoredSession(): SessionUser | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as SessionUser;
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
    return () => {
      window.removeEventListener("apepura-auth-change", sync);
      window.removeEventListener("storage", sync);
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

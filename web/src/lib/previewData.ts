import type { PublicIncidentPin } from "@/lib/api";

export const SAMPLE_INCIDENTS: PublicIncidentPin[] = [
  {
    id: "preview-101",
    reference_code: "AP-2026-0101",
    category_code: "ROAD_DAMAGE",
    sub_category_code: "POTHOLE",
    road_name: "Galle Road (A2), Bambalapitiya",
    status: "VERIFIED",
    severity: "HIGH",
    adm3_pcode: "LK1101",
    lat: 6.8935,
    lng: 79.8554,
    reliability_score: 0.92,
    created_at: new Date(Date.now() - 2 * 3600 * 1000).toISOString(),
  },
  {
    id: "preview-102",
    reference_code: "AP-2026-0102",
    category_code: "FLOODING_DRAINAGE",
    sub_category_code: "BLOCKED_DRAIN",
    road_name: "Kandy Road (A1), Kelaniya",
    status: "TRIAGED",
    severity: "CRITICAL",
    adm3_pcode: "LK1204",
    lat: 6.9553,
    lng: 79.922,
    reliability_score: 0.95,
    created_at: new Date(Date.now() - 4 * 3600 * 1000).toISOString(),
  },
  {
    id: "preview-103",
    reference_code: "AP-2026-0103",
    category_code: "ROAD_DAMAGE",
    sub_category_code: "ROAD_CRACK",
    road_name: "Peradeniya Road (A1), Kandy",
    status: "OPEN",
    severity: "MEDIUM",
    adm3_pcode: "LK2101",
    lat: 7.2836,
    lng: 80.6251,
    reliability_score: 0.81,
    created_at: new Date(Date.now() - 7 * 3600 * 1000).toISOString(),
  },
  {
    id: "preview-104",
    reference_code: "AP-2026-0104",
    category_code: "ROAD_DAMAGE",
    sub_category_code: "POTHOLE",
    road_name: "Matara Road (A2), Galle",
    status: "RESOLVED",
    severity: "LOW",
    adm3_pcode: "LK3101",
    lat: 6.0535,
    lng: 80.221,
    reliability_score: 0.88,
    created_at: new Date(Date.now() - 26 * 3600 * 1000).toISOString(),
  },
  {
    id: "preview-105",
    reference_code: "AP-2026-0105",
    category_code: "FLOODING_DRAINAGE",
    sub_category_code: "SURFACE_FLOODING",
    road_name: "Kandy Road (A9), Jaffna",
    status: "OPEN",
    severity: "HIGH",
    adm3_pcode: "LK4101",
    lat: 9.6615,
    lng: 80.0255,
    reliability_score: 0.84,
    created_at: new Date(Date.now() - 12 * 3600 * 1000).toISOString(),
  },
];

export interface AuthorityProposal {
  authorityType: "RDA" | "PRDA" | "LOCAL_AUTHORITY";
  authorityName: string;
  roadClass: string;
  confidence: number;
  rationale: string;
  isConfirmed: false;
}

/** Client-side mirror of SK-005 (agents/nodes/ag004_authority.py) for instant UI preview. */
export function previewAuthorityRouting(
  roadClass: string,
  adm3?: string,
  adm4?: string,
  province?: string
): AuthorityProposal {
  const normalized = (roadClass || "R").trim().toUpperCase();
  if (["E", "A", "B"].includes(normalized)) {
    return {
      authorityType: "RDA",
      authorityName: "Road Development Authority (RDA)",
      roadClass: normalized,
      confidence: 0.92,
      rationale: `National/Expressway road class ${normalized} falls under RDA jurisdiction.`,
      isConfirmed: false,
    };
  }
  if (["C", "D"].includes(normalized)) {
    return {
      authorityType: "PRDA",
      authorityName: `Provincial Road Development Authority${province ? ` (${province})` : ""}`,
      roadClass: normalized,
      confidence: 0.89,
      rationale: `Provincial road class ${normalized} falls under PRDA jurisdiction.`,
      isConfirmed: false,
    };
  }
  const area = adm4?.trim() || adm3?.trim() || "Local Area";
  return {
    authorityType: "LOCAL_AUTHORITY",
    authorityName: `Local Authority - ${area}`,
    roadClass: normalized,
    confidence: adm3?.trim() || adm4?.trim() ? 0.88 : 0.72,
    rationale: `Local/unclassified road (${normalized}) routed to ${area}.`,
    isConfirmed: false,
  };
}

export const MCP_ALLOWLIST_DOMAINS = [
  "rda.gov.lk",
  "www.rda.gov.lk",
  "transport.gov.lk",
  "www.transport.gov.lk",
  "pubad.gov.lk",
  "www.pubad.gov.lk",
  "survey.gov.lk",
  "www.survey.gov.lk",
  "openstreetmap.org",
  "www.openstreetmap.org",
  "nominatim.openstreetmap.org",
];

/** Client-side mirror of MCP-008 TOOL-032 SSRF allowlist check for interactive verification. */
export function previewSsrfCheck(rawUrl: string): { allowed: boolean; reason: string } {
  let parsed: URL;
  try {
    parsed = new URL(rawUrl.trim());
  } catch {
    return { allowed: false, reason: "Invalid URL format" };
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    return { allowed: false, reason: `Unsupported URL scheme: ${parsed.protocol}` };
  }
  const host = parsed.hostname.toLowerCase();
  if (
    host === "localhost" ||
    host === "127.0.0.1" ||
    host === "::1" ||
    host.startsWith("10.") ||
    host.startsWith("192.168.") ||
    host.startsWith("169.254.") ||
    /^172\.(1[6-9]|2\d|3[0-1])\./.test(host)
  ) {
    return { allowed: false, reason: `Blocked private/link-local IP or loopback host: ${host}` };
  }
  if (!MCP_ALLOWLIST_DOMAINS.includes(host)) {
    return { allowed: false, reason: `Domain not in official allowlist: ${host}` };
  }
  return { allowed: true, reason: "Allowlisted official domain — safe for read-only fetch." };
}

const PREVIEW_REPORTS_KEY = "apepura_preview_reports";

export function getStoredPreviewReports(): PublicIncidentPin[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(PREVIEW_REPORTS_KEY);
    if (!raw) return [];
    return JSON.parse(raw) as PublicIncidentPin[];
  } catch {
    return [];
  }
}

export function addPreviewReport(report: PublicIncidentPin): void {
  if (typeof window === "undefined") return;
  const existing = getStoredPreviewReports();
  localStorage.setItem(PREVIEW_REPORTS_KEY, JSON.stringify([report, ...existing]));
  window.dispatchEvent(new Event("apepura-reports-change"));
}

export const LK_AUTHORITIES = [
  {
    code: "RDA-HQ",
    name: "Road Development Authority (RDA)",
    tier: "National",
    roadClasses: "E, A, B",
    coverage: "All 9 Provinces (Expressways & National Highways)",
    channel: "Manual Directory / Verified Portal",
    status: "VERIFIED_DIRECTORY",
  },
  {
    code: "PRDA-WP",
    name: "Provincial Road Development Authority (Western)",
    tier: "Provincial",
    roadClasses: "C, D",
    coverage: "Colombo, Gampaha, Kalutara",
    channel: "Official Letter / Provincial Desk",
    status: "VERIFIED_DIRECTORY",
  },
  {
    code: "PRDA-CP",
    name: "Provincial Road Development Authority (Central)",
    tier: "Provincial",
    roadClasses: "C, D",
    coverage: "Kandy, Matale, Nuwara Eliya",
    channel: "Official Letter / Provincial Desk",
    status: "VERIFIED_DIRECTORY",
  },
  {
    code: "LA-CMC",
    name: "Colombo Municipal Council (CMC)",
    tier: "Local Authority",
    roadClasses: "R (Urban Municipal)",
    coverage: "Colombo City Wards (LK1101)",
    channel: "Municipal Works Desk",
    status: "VERIFIED_DIRECTORY",
  },
  {
    code: "LA-KMC",
    name: "Kandy Municipal Council (KMC)",
    tier: "Local Authority",
    roadClasses: "R (Urban Municipal)",
    coverage: "Kandy City Wards (LK2101)",
    channel: "Municipal Works Desk",
    status: "VERIFIED_DIRECTORY",
  },
];

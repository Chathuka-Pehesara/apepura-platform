export interface PublicIncidentPin {
  id: string;
  reference_code: string;
  category_code: string;
  sub_category_code?: string | null;
  status: string;
  severity: string;
  lat: number;
  lng: number;
  adm3_pcode?: string | null;
  road_name?: string | null;
  reliability_score: number;
  created_at: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export async function fetchPublicIncidents(): Promise<PublicIncidentPin[]> {
  try {
    const res = await fetch(`${API_BASE}/incidents`, { cache: "no-store" });
    if (!res.ok) {
      return [];
    }
    return (await res.json()) as PublicIncidentPin[];
  } catch {
    return [];
  }
}

export async function fetchNearbyIncidents(
  lat: number,
  lng: number,
  radiusM = 100
): Promise<PublicIncidentPin[]> {
  try {
    const res = await fetch(
      `${API_BASE}/incidents/nearby?lat=${lat}&lng=${lng}&radius_m=${radiusM}`,
      { cache: "no-store" }
    );
    if (!res.ok) {
      return [];
    }
    return (await res.json()) as PublicIncidentPin[];
  } catch {
    return [];
  }
}

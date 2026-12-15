import * as SQLite from "expo-sqlite";

export interface OfflineReportDraft {
  idempotency_key: string;
  lat: number;
  lng: number;
  location_source: "GPS" | "MANUAL_PIN";
  raw_text: string;
  language: "si" | "ta" | "en";
  local_image_uri: string | null;
  synced: number;
  created_at: string;
}

export async function openDraftDb(): Promise<SQLite.SQLiteDatabase> {
  const db = await SQLite.openDatabaseAsync("apepura_offline.db");
  await db.execAsync(`
    CREATE TABLE IF NOT EXISTS offline_drafts (
      idempotency_key TEXT PRIMARY KEY NOT NULL,
      lat REAL NOT NULL,
      lng REAL NOT NULL,
      location_source TEXT NOT NULL,
      raw_text TEXT NOT NULL,
      language TEXT NOT NULL,
      local_image_uri TEXT,
      synced INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL
    );
  `);
  return db;
}

export async function saveDraftOffline(
  db: SQLite.SQLiteDatabase,
  draft: Omit<OfflineReportDraft, "synced" | "created_at">
): Promise<void> {
  await db.runAsync(
    `INSERT OR IGNORE INTO offline_drafts
      (idempotency_key, lat, lng, location_source, raw_text, language, local_image_uri, synced, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)`,
    [
      draft.idempotency_key,
      draft.lat,
      draft.lng,
      draft.location_source,
      draft.raw_text,
      draft.language,
      draft.local_image_uri,
      new Date().toISOString(),
    ]
  );
}

export async function syncPendingDrafts(
  db: SQLite.SQLiteDatabase,
  apiBaseUrl: string,
  accessToken: string
): Promise<number> {
  const pending = await db.getAllAsync<OfflineReportDraft>(
    "SELECT * FROM offline_drafts WHERE synced = 0 ORDER BY created_at ASC"
  );
  let syncedCount = 0;

  for (const draft of pending) {
    const res = await fetch(`${apiBaseUrl}/reports`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify({
        idempotency_key: draft.idempotency_key,
        category_code: "ROAD_INFRASTRUCTURE",
        lat: draft.lat,
        lng: draft.lng,
        location_source: draft.location_source,
        raw_text: draft.raw_text,
        language: draft.language,
      }),
    });
    if (res.ok) {
      await db.runAsync(
        "UPDATE offline_drafts SET synced = 1 WHERE idempotency_key = ?",
        [draft.idempotency_key]
      );
      syncedCount += 1;
    }
  }
  return syncedCount;
}

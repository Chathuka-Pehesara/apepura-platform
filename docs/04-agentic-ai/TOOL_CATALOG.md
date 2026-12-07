# MCP Tool Catalog (`TOOL-001` – `TOOL-032`)

Every tool has a strict JSON Schema input/output contract enforced by FastMCP.

---

## `MCP-001`: Geographic Intelligence MCP (`TOOL-001` – `TOOL-004`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-001` | `geo.reverse_geocode` | `{lat: float, lng: float}` | `{adm1_pcode, adm2_pcode, adm3_pcode, adm4_pcode, names: {en, si, ta}}` |
| `TOOL-002` | `geo.snap_road_segment` | `{lat: float, lng: float, max_dist_m: int}` | `{road_segment_id, road_name, osm_highway, snap_distance_m}` |
| `TOOL-003` | `geo.nearby_pois` | `{lat: float, lng: float, radius_m: int}` | `{pois: [{type: "school"|"hospital"|"bridge", distance_m: float}]}` |
| `TOOL-004` | `geo.find_spatial_clusters` | `{adm3_pcode: str, days: int, min_count: int}` | `{clusters: [{centroid, incident_count, dominant_category}]}` |

## `MCP-002`: Incident Management MCP (`TOOL-005` – `TOOL-008`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-005` | `incident.get_nearby` | `{lat: float, lng: float, radius_m: int, statuses: list[str]}` | `{incidents: [{incident_id, title, status, distance_m, category_code}]}` |
| `TOOL-006` | `incident.vector_search` | `{embedding: list[float], category_code: str, top_k: int}` | `{matches: [{incident_id, cosine_similarity}]}` |
| `TOOL-007` | `incident.link_report` | `{report_id: uuid, incident_id: uuid, confidence: float, rationale: str}` | `{linked: bool, audit_id: uuid}` |
| `TOOL-008` | `incident.get_taxonomy` | `{country_code: str, include_inactive: bool}` | `{categories: [{code, sub_categories, severity_rubric}]}` |

## `MCP-003`: Community Intelligence MCP (`TOOL-009` – `TOOL-012`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-009` | `community.get_confirmations` | `{incident_id: uuid}` | `{count: int, confirmations: [{reporter_hash, status, created_at}]}` |
| `TOOL-010` | `community.get_resolution_votes` | `{incident_id: uuid}` | `{resolved_count: int, unresolved_count: int}` |
| `TOOL-011` | `community.draft_safety_warning` | `{incident_id: uuid, messages: {si, ta, en}, hazard_type: str}` | `{warning_id: uuid, status: "PENDING_APPROVAL"}` |
| `TOOL-012` | `community.flag_suspicious_burst` | `{incident_id: uuid, reason: str}` | `{moderation_ticket_id: uuid}` |

## `MCP-004`: Authority Directory MCP (`TOOL-013` – `TOOL-016`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-013` | `authority.lookup_by_jurisdiction` | `{adm3_pcode: str, adm4_pcode: str, road_class: str, category_code: str}` | `{candidates: [{authority_id, name, priority_rank, rule_id}]}` |
| `TOOL-014` | `authority.search_directory` | `{query: str, authority_type: str}` | `{authorities: [{authority_id, name, type, contact_channel}]}` |
| `TOOL-015` | `authority.create_dossier_draft` | `{incident_id: uuid, authority_id: uuid, summary_md: str, evidence_ids: list[uuid]}` | `{dossier_id: uuid, status: "DRAFT_PENDING_APPROVAL"}` |
| `TOOL-016` | `authority.get_communications` | `{incident_id: uuid}` | `{communications: [{comm_id, channel, sent_at, response_status}]}` |

## `MCP-005`: Notification MCP (`TOOL-017` – `TOOL-020`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-017` | `notification.send_approved_dossier` | `{dossier_id: uuid, human_approval_id: uuid}` | `{dispatch_id: uuid, status: "SENT"|"QUEUED"}` |
| `TOOL-018` | `notification.draft_followup` | `{incident_id: uuid, authority_id: uuid, days_overdue: int}` | `{draft_id: uuid, status: "DRAFT_PENDING_APPROVAL"}` |
| `TOOL-019` | `notification.notify_incident_followers` | `{incident_id: uuid, event_type: str, template_vars: dict}` | `{queued_count: int}` |
| `TOOL-020` | `notification.alert_moderators` | `{queue_type: str, reference_id: uuid, priority: str}` | `{alert_id: uuid}` |

## `MCP-006`: Evidence Management MCP (`TOOL-021` – `TOOL-024`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-021` | `evidence.get_signed_view_url` | `{evidence_id: uuid, ttl_seconds: int}` | `{signed_url: str, mime_type: str, scan_status: "CLEAN"}` |
| `TOOL-022` | `evidence.save_vision_metadata` | `{evidence_id: uuid, vision_findings: dict, model_id: str}` | `{saved: bool}` |
| `TOOL-023` | `evidence.list_for_incident` | `{incident_id: uuid, include_post_repair: bool}` | `{evidence: [{evidence_id, type, captured_at, is_post_repair}]}` |
| `TOOL-024` | `evidence.save_transcript` | `{evidence_id: uuid, detected_lang: str, transcript: str, summary_en: str}` | `{saved: bool}` |

## `MCP-007`: Analytics MCP (`TOOL-025` – `TOOL-028`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-025` | `analytics.query_corridor_incidents` | `{road_segment_id: uuid, days: int}` | `{incidents: [{incident_id, category_code, created_at}]}` |
| `TOOL-026` | `analytics.link_related_incidents` | `{source_id: uuid, target_id: uuid, relation_type: str, confidence: float}` | `{edge_id: uuid}` |
| `TOOL-027` | `analytics.create_risk_advisory` | `{adm3_pcode: str, geometry_geojson: dict, rationale: str}` | `{advisory_id: uuid, label: "UNCONFIRMED_RISK_ADVISORY"}` |
| `TOOL-028` | `analytics.get_authority_sla_stats` | `{authority_id: uuid, period_days: int}` | `{avg_ack_hours: float, overdue_count: int}` |

## `MCP-008`: External Research MCP (`TOOL-029` – `TOOL-032`)
| Tool ID | Tool Name | Input Schema | Output Schema |
| :--- | :--- | :--- | :--- |
| `TOOL-029` | `research.lookup_road_gazette` | `{road_code: str}` | `{road_name, official_class, managing_agency, source_url}` |
| `TOOL-030` | `research.check_weather_context` | `{lat: float, lng: float, date_iso: str}` | `{heavy_rain_alert: bool, rainfall_mm_24h: float}` |
| `TOOL-031` | `research.lookup_authority_portal` | `{authority_id: uuid}` | `{public_portal_url, verified_at}` |
| `TOOL-032` | `research.verify_public_holiday` | `{date_iso: str, country_code: str}` | `{is_holiday: bool, name: str}` |

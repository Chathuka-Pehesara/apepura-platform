# User Roles & Permissions (`ROLE-01` – `ROLE-09`)

> **Access Control Model:** Role-Based Access Control (RBAC) combined with **Attribute-Based Access Control (ABAC)** for organization and jurisdiction scoping (`organization_id`, `jurisdiction_ids`).

---

## 1. Role Definitions

| Role ID | Role Name | Scope | Responsibilities |
| :--- | :--- | :--- | :--- |
| `ROLE-01` | **Guest Visitor** | Public | Browse public incident map, view anonymized incident details, view safety warnings. |
| `ROLE-02` | **Registered Citizen** | Self + Public | Submit reports, upload evidence, confirm nearby incidents, track own reports, comment, manage own privacy. |
| `ROLE-03` | **Community Contributor** | Public + Community | Trusted citizen with higher rate limits, ability to suggest duplicate links and submit structured verification evidence. |
| `ROLE-04` | **Community Moderator** | Assigned Region/Global | Review flagged comments/reports, hide abusive content, merge/split duplicate reports, verify resolution evidence. |
| `ROLE-05` | **Verified Community Representative** | Assigned GND/DSD | Civil society / community leader; can issue localized safety advisories (subject to audit) and co-verify resolutions. |
| `ROLE-06` | **Authority Representative** | Assigned Organization + Jurisdiction | View incidents in their jurisdiction, post official progress updates, upload repair evidence, respond to citizens. |
| `ROLE-07` | **Authority Administrator** | Assigned Organization | Manage `ROLE-06` users within their authority, configure team queues, export jurisdiction analytics. |
| `ROLE-08` | **Platform Support Administrator** | Platform Operations | Manage user support tickets, PDPA data requests, authority directory updates, and moderation escalations. |
| `ROLE-09` | **Platform Super Administrator** | Full System | Manage RBAC, AI agent configs, Skill registry, MCP servers, geographic/category schemas, and security settings. |

---

## 2. Permission Matrix

| Capability | `ROLE-01` Guest | `ROLE-02` Citizen | `ROLE-03` Contrib | `ROLE-04` Mod | `ROLE-05` Ver. Rep | `ROLE-06` Auth Rep | `ROLE-07` Auth Admin | `ROLE-08` Support | `ROLE-09` Super Admin |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| View public map & incidents | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| View reporter PII / exact home GPS | ❌ | Own only | Own only | ❌ | ❌ | ❌ | ❌ | Support-scoped | Audit-logged |
| Submit new report & evidence | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Confirm incident / add evidence | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Suggest duplicate / merge | ❌ | ❌ | ✅ | ✅ (Execute) | ✅ (Suggest) | ❌ | ❌ | ✅ (Execute) | ✅ (Execute) |
| Moderate comments / hide abuse | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Publish Community Safety Warning | ❌ | ❌ | ❌ | ✅ | ✅ (Scoped) | ✅ (Scoped) | ✅ (Scoped) | ✅ | ✅ |
| View Authority Priority Queue | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ (Jurisdiction) | ✅ (Org) | ✅ | ✅ |
| Post Official Authority Update | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ (Jurisdiction) | ✅ (Org) | ❌ | ❌ |
| Approve Official Correspondence (HITL) | ❌ | ❌ | ❌ | ✅ (Co-sign) | ❌ | ❌ | ❌ | ✅ | ✅ |
| Close Incident as `RESOLVED` | ❌ | ❌ | ❌ | ✅ (Verified) | ✅ (Co-verify) | Propose only | Propose only | ✅ | ✅ |
| Manage Authority Users | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ (Own Org) | ✅ | ✅ |
| Configure AI Agents / MCP / Categories | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Execute PDPA Erasure | ❌ | Request own | Request own | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |

---

## 3. Jurisdiction & Organization Isolation Rules

1. An Authority Representative (`ROLE-06`) of *Kandy Municipal Council* can **only** view assigned/unassigned incidents whose `jurisdiction_id` or `authority_id` matches *Kandy Municipal Council*. They **cannot** view internal notes or queues of *Colombo Municipal Council* or *RDA*.
2. Authority users **never** see citizen phone numbers, email addresses, or reporter identity unless the citizen explicitly opts in to direct follow-up contact.
3. Authority users **cannot** unilaterally mark an incident `RESOLVED` without post-repair evidence and independent verification (`FR-035`).

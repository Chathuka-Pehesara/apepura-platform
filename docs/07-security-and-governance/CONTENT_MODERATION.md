# Content Moderation

- **Automated Pre-Screening:** Profanity/hate-speech filter (`si`/`ta`/`en`) and NSFW image check on upload.
- **Community Flagging (`API-023`):** Any authenticated user can flag spam, defamation, or unsafe media (`DB-026`).
- **Moderator Actions (`ROLE-04`):** Hide comment, quarantine media, mark report `REJECTED`, or suspend repeat-offender accounts (all logged in `DB-025`).
- **Defamation & Safety Guard:** Citizen reports must describe physical infrastructure, not name or accuse private individuals.

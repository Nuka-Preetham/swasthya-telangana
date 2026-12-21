# Architecture Documentation — Swasthya Telangana

## 1. Two-Agent Separation

Swasthya Telangana enforces strict architectural and database-role separation between its two logical agents:

1. **Agent 1 (`ResearchAndCollectionAgent` — `backend/app/agents/research_agent.py`)**
   - Uses read-write SQLAlchemy sessions (`SessionLocal`).
   - Collects official directories from Rajiv Aarogyasri, Telangana EHS, and CGHS MoHFW, and logs access status for CAPTCHA-gated portals (PM-JAY).
   - Normalizes district names across all 33 Telangana districts, merges duplicate hospital records using RapidFuzz (`is_duplicate_hospital`), computes local 384-dim embeddings (`paraphrase-multilingual-MiniLM-L12-v2`), and writes immutable `verification_history` records.
   - Runs periodically via APScheduler (`DATA_REFRESH_INTERVAL_HOURS`).

2. **Agent 2 (`HealthcareDiscoveryAgent` — `backend/app/agents/discovery_agent.py`)**
   - Bound strictly to `ReadOnlySessionLocal` (`swasthya_reader` PostgreSQL role with `SELECT`-only privileges).
   - Extracts district, scheme, specialty, hospital type, and intent from English, Telugu, and Hindi citizen queries.
   - Queries PostgreSQL structured filters + pgvector cosine similarity, then formats a strictly source-grounded response using Google Gemini Flash free tier (`gemini-2.0-flash`) with rate limiting, 15-minute caching, and automatic fallback when unconfigured or quota-exhausted.

## 2. Verification Engine

Every `hospital_schemes` record tracks:
- `verification_status`: `officially_verified`, `verification_pending`, `outdated`, `conflicting_information`, `information_unavailable`
- `official_source_url` & `source_document_ref`
- `retrieved_at` & `last_verified_at`
- `evidence`
- Snapshot diffing flags hospitals absent from a fresh official snapshot as `outdated` and records a `VerificationHistory` entry.

## 3. Geospatial & Vector Search

- **PostGIS (`GEOGRAPHY(POINT, 4326)`)** stores official GPS coordinates when published by government portals (never fabricated).
- **pgvector (`VECTOR(384)`)** indexes multilingual hospital descriptions generated locally via `sentence-transformers`.

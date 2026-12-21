# Swasthya Telangana

**Tagline:** *Right Hospital. Right Scheme. Better Healthcare.*

Swasthya Telangana is an AI-powered, open-source government healthcare and hospital discovery platform built exclusively for citizens across all **33 districts of Telangana, India**. It helps citizens discover verified hospitals accepting government-sponsored healthcare schemes, compare facilities, explore district-wise access on an interactive map, and ask natural-language questions in **English, Telugu (`తెలుగు`), and Hindi (`हिन्दी`)**.

---

## Problem Statement

Millions of citizens in Telangana are eligible for cashless or subsidized care under state and central government healthcare programs—such as **Rajiv Aarogyasri**, **Ayushman Bharat PM-JAY**, **CGHS**, **Telangana EHS / NEHS**, and **Aarogya Bhadratha**—yet struggle to find:
- Which hospitals in their district accept a specific scheme.
- Whether a hospital's empanelment is officially verified, pending, or outdated.
- Which clinical specialties and treatment packages are documented.
- Plain-language eligibility, documents required, and application steps.

Swasthya Telangana solves this with a verified, source-backed PostgreSQL + pgvector + PostGIS platform powered by two separated autonomous AI agents.

---

## Key Features

- **Multilingual AI Hospital Discovery (Agent 2):** Natural-language RAG assistant powered by Google Gemini Flash (free tier) + local `sentence-transformers` embeddings + pgvector, with automatic fallback to deterministic local database search if quota is exhausted or unconfigured. Supports English, Telugu, and Hindi.
- **Autonomous Official Data Pipeline (Agent 1):** Automated Python collectors fetching official government directories (Rajiv Aarogyasri, Telangana EHS, CGHS MoHFW), normalizing hospital names/addresses across 33 Telangana districts, deduplicating multi-scheme hospitals, and logging full verification provenance.
- **Data Verification Engine:** Every hospital-scheme link tracks `official_source_url`, `source_document_ref`, `retrieved_at`, `last_verified_at`, `verification_status` (`officially_verified`, `verification_pending`, `outdated`, `conflicting_information`, `information_unavailable`), `evidence`, and immutable `verification_history`.
- **Interactive Telangana Map:** OpenStreetMap + Leaflet integration with government vs. private markers, directions, and 50 km geolocation "Near Me" search.
- **Government Scheme Information Centre:** Detailed guides for Aarogyasri, PM-JAY, CGHS, EHS, and Aarogya Bhadratha with eligibility, coverage limits, exclusions, required documents, and helplines.
- **Hospital Comparison:** Side-by-side comparison of up to 4 hospitals backed strictly by database records.
- **Admin Verification Console:** JWT + RBAC protected dashboard for triggering Agent 1 refreshes, reviewing outdated/conflicting records, adding facilities, and resolving citizen feedback.
- **Light & Dark Themes + Mobile-First UI:** Accessible React + Tailwind CSS design with persistent theme and language preferences.

---

## Architecture Overview

```
+-------------------------------------------------------------------+
|                   React + Vite + Tailwind + Leaflet               |
|         (12 Pages · EN/TE/HI · Dark/Light · Mobile Responsive)    |
+----------------------------------+--------------------------------+
                                   | REST / JSON
+----------------------------------v--------------------------------+
|                         FastAPI Backend                           |
|                                                                   |
|  +-----------------------------+   +---------------------------+  |
|  | Agent 1: Research & Data    |   | Agent 2: Citizen          |  |
|  | Collection Agent            |   | Discovery Agent           |  |
|  | (Read-Write Pipeline Role)  |   | (Read-Only DB Role)       |  |
|  +--------------+--------------+   +-------------+-------------+  |
|                 |                                |                |
|  Python Extractors (JSON/HTML/CSV/XLSX/PDF)      | Gemini Flash   |
|  RapidFuzz Deduplication + APScheduler           | Free-Tier RAG  |
+-----------------+--------------------------------+----------------+
                  |                                |
+-----------------v--------------------------------v----------------+
|              PostgreSQL 16 + pgvector + PostGIS                   |
|  13 Normalized Tables · 384-dim Local Embeddings · Read-Only Role |
+-------------------------------------------------------------------+
```

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) and [API.md](docs/API.md) for deep technical details.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router, Lucide React, Leaflet (OpenStreetMap), Vitest
- **Backend:** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, APScheduler, PyJWT, Passlib/bcrypt
- **Database:** PostgreSQL 16 + `pgvector` + `PostGIS` + `pg_trgm`
- **AI & Embeddings (Strict Zero-Cost):** Google Gemini API (`gemini-2.0-flash` free tier via `google-genai`) + Local `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384-dim, zero paid embedding APIs)
- **Data Engineering:** Pandas, BeautifulSoup4, lxml, pypdf, pdfplumber, openpyxl, RapidFuzz, httpx/urllib
- **Infrastructure:** Docker, Docker Compose, Nginx

---

## Database Design

13 normalized tables managed via Alembic (`backend/alembic/versions/001_initial_schema.py`):
`districts`, `schemes`, `specialties`, `treatments`, `treatment_packages`, `data_sources`, `hospitals`, `hospital_schemes`, `hospital_specialties`, `verification_history`, `admin_users`, `user_feedback`, `ingestion_logs`.

- `hospitals.is_demo` strictly isolates any demonstration records from real verified government records.
- `swasthya_reader` PostgreSQL role enforces read-only database isolation for Agent 2.

---

## Quick Start (Docker Compose)

1. Copy environment template:
   ```bash
   cp .env.example .env
   ```
   *(Optionally add your free Google AI Studio `GEMINI_API_KEY` in `.env`. Without it, local PostgreSQL + pgvector RAG search still works automatically.)*

2. Launch PostgreSQL (pgvector + PostGIS), FastAPI Backend, and React Frontend:
   ```bash
   docker compose up --build -d
   ```

3. Run the autonomous official hospital data collector (Agent 1):
   ```bash
   docker compose exec backend python run_ingestion.py
   ```

4. Access the application:
   - **Web App:** `http://localhost:3000`
   - **FastAPI Docs (Swagger):** `http://localhost:8000/docs`

---

## Local Development Setup

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python run_ingestion.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## Testing

### Backend (Pytest)
```bash
cd backend
pytest -v
```

### Frontend (Vitest + TypeScript build)
```bash
cd frontend
npm run build
npm test
```

---

## Data Accuracy & Limitations

- **Aarogyasri, Telangana EHS, and CGHS Telangana** expose live public directories that Agent 1 collects and verifies automatically with timestamps and official URLs.
- **Ayushman Bharat PM-JAY (`hospitals.pmjay.gov.in`)** protects its live HEM hospital search behind a human **CAPTCHA** gate. In strict compliance with security and access-control policies, Swasthya Telangana never bypasses CAPTCHAs; the Data Source & Verification Centre transparently documents PM-JAY as `captcha_gated`.
- **Aarogya Bhadratha** operates through internal Telangana Police welfare unit circulars without a public machine-readable hospital directory API; it is documented honestly as `unavailable`.
- **Medical & Coverage Disclaimer:** Hospital empanelment under a scheme does not guarantee cashless coverage for every medical procedure. Always verify active card eligibility and pre-authorization at the hospital's Aarogya Mithra counter or official helplines (**104** / **14555** / **1800-208-8900**).

---

## License

MIT License — see [LICENSE](LICENSE).

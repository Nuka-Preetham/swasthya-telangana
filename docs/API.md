# API Documentation — Swasthya Telangana

Base URL: `/api` (Interactive OpenAPI docs available at `/docs`)

## Public Discovery Endpoints

- `GET /api/health` — Database & service health check
- `GET /api/stats` — Real database counts (hospitals, verified links, districts covered, specialties)
- `GET /api/districts` — All 33 Telangana districts with headquarters, coordinates, and hospital counts
- `GET /api/schemes` — Active government schemes with verified hospital counts
- `GET /api/schemes/{slug}` — Full eligibility, benefits, exclusions, documents, steps, and packages
- `GET /api/specialties` — Documented clinical specialties
- `GET /api/hospitals` — Search & filter by `q`, `district`, `city`, `scheme`, `specialty`, `hospital_type`, `verification_status`, `nabh_only`, `lat`, `lng`, `radius_km`, `sort_by`, `page`, `page_size`
- `GET /api/hospitals/compare?ids=1,2,3` — Side-by-side comparison (1–4 hospitals)
- `GET /api/hospitals/{id}` — Detailed hospital profile, scheme evidence, packages, and verification history
- `POST /api/ai/search` — Agent 2 multilingual RAG search (`{ query, language: "en"|"te"|"hi", limit }`)
- `GET /api/verification/sources` — Official government data sources and access statuses
- `GET /api/verification/logs` — Agent 1 ingestion & snapshot diff logs
- `GET /api/verification/history` — Recent verification audit entries
- `POST /api/feedback` — Submit citizen feedback or hospital data corrections

## RBAC Admin Endpoints (JWT Bearer)

- `POST /api/admin/login` — Authenticate admin user and obtain JWT token
- `GET /api/admin/me` — Current admin profile
- `POST /api/admin/refresh` — Trigger Agent 1 autonomous official portal refresh (`super_admin`, `data_engineer`)
- `POST /api/admin/hospitals` — Create hospital record
- `PATCH /api/admin/hospital-schemes/{id}/verify` — Update verification status with audit log (`super_admin`, `verifier`)
- `GET /api/admin/outdated` — List outdated, conflicting, or pending records
- `GET /api/admin/feedback` — List citizen feedback reports
- `PATCH /api/admin/feedback/{id}` — Resolve or dismiss feedback reports

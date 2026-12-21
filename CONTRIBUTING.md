# Contributing to Swasthya Telangana

Thank you for helping improve healthcare transparency across Telangana!

## Guidelines

1. **Zero Fabrication Policy:** Never add synthetic or unverified hospital records as `officially_verified`. Every hospital-scheme record must include an `official_source_url`, `source_document_ref`, and `evidence`.
2. **Respect Official Portals:** Data collectors must obey rate limits and never bypass CAPTCHAs, logins, or access controls.
3. **Zero-Cost AI Only:** Keep LLM and embedding integrations strictly compatible with free-tier Google Gemini Flash and local open-source models (`sentence-transformers`).
4. **Testing:** Run `pytest` (backend) and `npm run build && npm test` (frontend) before opening a pull request.

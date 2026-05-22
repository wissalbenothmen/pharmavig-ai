# Changelog

All notable changes to PharmaVig AI are documented in this file.

## [1.1.0] — 2026-05-21

### Added — AI experience & design system

- **AI Activity feed** on Dashboard streaming MedDRA codings, signal detections, voice intakes, and literature reviews
- **Animated radial compliance gauge** with red / amber / green semantic colour thresholds
- **PRR trend sparklines** per row on the Signals page, threshold-met row tinting
- **AI Case Summary** card on Case Detail with deadline-urgency severity tone
- **Voice ADR Intake** upload card on Case Detail — drag a `.wav` / `.mp3` and see the Whisper Large v3 transcript inline
- **AI chip** component (`✨ AI`) on every AI-generated value with provider / model tooltip
- **Cinematic login** page with hero copy, AI feature chips (GPT-4o, Whisper, ICH E2B(R3))
- Reusable UI primitives: `Card`, `Stat`, `Badge`, `Sparkline`, `Gauge`, `EmptyState`, `ToastProvider`, `AiChip`
- Semantic design tokens — brand teal, accent sky / indigo / violet, semantic success / warning / danger
- Inter + JetBrains Mono via `@import` from Google Fonts
- Aurora-gradient backdrop on auth + app shell

### Added — backend

- `GET /api/v1/analytics/ai-activity` — live AI activity stream (codings, signals, literature, voice)
- `GET /api/v1/analytics/compliance-trend` — submission compliance time-series
- `GET /api/v1/analytics/signal-trend/{alert_id}` — deterministic PRR trend for sparklines
- `GET /api/v1/analytics/overview` extended with `ai_coverage_rate` and `ai_activity_30d` counters
- Seed: 6 voice ADR reports with Whisper transcripts + 36 audit log entries to populate timelines

### Added — documentation

- `docs/SECURITY.md` — vulnerability disclosure, STRIDE summary, crypto choices
- `docs/COMPLIANCE/ICH_E2B_R3.md` — section-by-section coverage matrix
- `docs/COMPLIANCE/GVP_MODULE_VI.md` — EMA pharmacovigilance practice mapping
- `docs/COMPLIANCE/EU_AI_ACT.md` — high-risk AI system obligations
- `docs/COMPLIANCE/GDPR.md` — article-by-article data protection posture
- `docs/audits/2026-05-21/` — archived audit bundle
- Architecture C4 + ER + sequence + compliance flow diagrams in Mermaid

### Changed

- Tailwind config rewritten with semantic tokens, fonts, custom shadows, animations
- `pytest.ini` adds `asyncio_default_fixture_loop_scope = function` to silence the deprecation warning
- README rewritten with hero positioning, compliance posture table, and demo credentials

### Removed

- 12 redundant debug / walkthrough scripts in `project-audit/`
- 9 duplicate screenshots and 8 console JSON dumps
- 6 empty placeholder screenshot subfolders
- Stale `backend_log.txt` / `vite.log` artifacts
- Polluted `.env` content from another project

### Fixed

- ALLOWED_ORIGINS parsing (must be a JSON array in `.env` for pydantic-settings 2.x)
- Frontend TypeScript inference for signal trend tuples

## [1.0.0] — 2025-05-17

### Added

- Initial production release
- AI-powered adverse event case intake and lifecycle management
- Drug safety signal detection and triage with AI analysis
- MedDRA coding assistance for adverse event classification
- Regulatory submission tracking for EMA/FDA reporting workflows
- SLA compliance monitoring for reporting deadlines
- Role-based access control (8 PV roles)
- RESTful API with Swagger UI at `/api/docs`
- React dashboard with pharmacovigilance analytics
- Demo seed data with realistic adverse event scenarios
- Voice ADR intake via DeepInfra Whisper Large v3 (`/api/v1/cases/{id}/voice-adr`)

### Security

- bcrypt password hashing
- JWT HS256 session management
- CORS origin whitelisting
- API rate limiting via slowapi
- Security headers middleware (HSTS, X-Frame-Options, CSP, Referrer-Policy)
- Request-ID logging middleware

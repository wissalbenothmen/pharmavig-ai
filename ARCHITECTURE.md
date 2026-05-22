# PharmaVig AI — Architecture

## System overview

PharmaVig AI is an AI-native pharmacovigilance platform. It manages the full ICH E2B(R3) adverse event lifecycle — from case intake (spontaneous, literature, EHR, clinical trial, social media, voice) through AI-assisted MedDRA coding, statistical signal detection (PRR/ROR), regulatory submission, and SLA compliance tracking.

## C4 — Container view

```mermaid
flowchart LR
  subgraph User["Browser"]
    SPA[React 18 SPA<br/>Vite · Tailwind · Zustand]
  end

  subgraph Edge["Edge"]
    LB[Reverse proxy<br/>nginx / Cloudflare]
  end

  subgraph App["Application"]
    API[FastAPI 0.111<br/>async SQLAlchemy 2<br/>slowapi rate limit<br/>security headers]
    Workers[(Background workers<br/>OpenAI + Whisper calls)]
  end

  subgraph Data["Data plane"]
    DB[(PostgreSQL 15<br/>asyncpg<br/>pgvector ready)]
    Cache[(Redis<br/>rate limit + cache)]
    Blob[(S3 / Azure Blob<br/>audio + generated PDFs)]
  end

  subgraph AI["AI services"]
    GPT[OpenAI GPT-4o<br/>MedDRA NER + coding]
    Whisper[DeepInfra Whisper<br/>Large v3]
  end

  SPA -- HTTPS --> LB
  LB --> API
  API --> DB
  API --> Cache
  API --> Blob
  API --> Workers
  Workers --> GPT
  Workers --> Whisper
```

## Module reference

### Backend (`backend/app/`)

| Module | Purpose |
|--------|---------|
| `main.py` | FastAPI bootstrap, CORS, slowapi rate limiting, security headers (HSTS, XCTO, XFO, CSP, Referrer-Policy), request-ID middleware, global exception handler |
| `config.py` | Pydantic settings with SECRET_KEY validation (≥32 chars, no defaults) |
| `database.py` | Async SQLAlchemy engine + session factory |
| `auth.py` | JWT HS256 token creation/verification, bcrypt password hashing |
| `models.py` | 11 ORM models: User, Product, Case, CaseCoding, MedDRATerm, SignalMetric, SignalAlert, SubmissionRecord, LiteratureArticle, AuditLog, VoiceADRReport |
| `routers/auth.py` | `/api/v1/auth/register`, `/login`, `/me` |
| `routers/products.py` | Drug product registry CRUD |
| `routers/cases.py` | ICSR cases + codings + timeline + voice ADR intake + signal audit + PDF brief |
| `routers/coding.py` | AI auto-code, MedDRA search, seed |
| `routers/signals.py` | PRR/ROR compute, alert lifecycle |
| `routers/submissions.py` | FDA/EMA submission tracking + deadlines |
| `routers/literature.py` | PubMed article queue |
| `routers/analytics.py` | `/overview`, `/compliance-trend`, `/ai-activity`, `/signal-trend/{id}` |
| `routers/sla.py` | 7-day / 15-day / periodic deadline dashboard |
| `services/ai_service.py` | ADE extraction, MedDRA exact/fuzzy/AI matching, PRR/ROR math |
| `services/whisper_service.py` | Whisper Large v3 transcription (DeepInfra → OpenAI fallback → mock) |
| `services/adr_signal_analyzer.py` | Voice transcript ↔ case coding cross-validation |
| `services/case_brief_pdf_service.py` | PV case brief PDF generation (reportlab) |
| `services/sla_monitor.py` | Deadline computation, urgency categorization |

### Frontend (`frontend/src/`)

| Directory | Purpose |
|-----------|---------|
| `pages/` | DashboardPage, CasesPage, CaseDetailPage, SignalsPage, LiteraturePage, AnalyticsPage, ProductsPage, LoginPage |
| `components/ui/` | Card, Stat, Badge, AiChip, Sparkline, Gauge (animated radial), EmptyState, ToastProvider/useToast |
| `components/Layout.tsx` | Aurora-backdrop sidebar with role badge, AI-online indicator, nav badge counts |
| `api/client.ts` | Axios + JWT interceptor + 401 redirect |
| `api/types.ts` | Strict typing for every entity + analytics responses |
| `store/authStore.ts` | Zustand auth state (token persistence in localStorage) |

## Data model — ER

```mermaid
erDiagram
  USER ||--o{ CASE : creates
  USER ||--o{ AUDIT_LOG : performs
  USER ||--o{ VOICE_ADR_REPORT : records
  PRODUCT ||--o{ CASE : about
  PRODUCT ||--o{ SIGNAL_METRIC : has
  PRODUCT ||--o{ SIGNAL_ALERT : triggers
  CASE ||--o{ CASE_CODING : has
  CASE ||--o{ SUBMISSION_RECORD : has
  CASE ||--o{ VOICE_ADR_REPORT : "audio of"
  MEDDRA_TERM ||--o{ CASE_CODING : "coded as"

  USER {
    string id PK
    string email UK
    string role
    string organization
    string account_status
  }
  PRODUCT {
    string id PK
    string name
    string active_ingredient
    string authorization_number
    string sponsor_company
    text smpc_events_json
    bool is_active
  }
  CASE {
    string id PK
    string case_number UK
    string product_id FK
    string source_type
    string seriousness
    string expectedness
    string reporting_category
    datetime submission_deadline
    text narrative
    string status
  }
  CASE_CODING {
    string id PK
    string case_id FK
    string verbatim_term
    string pt_code
    string pt_text
    string hlt_text
    string soc_text
    float confidence
    string coder_type
  }
  SIGNAL_ALERT {
    string id PK
    string product_id FK
    string pt_code
    string pt_text
    float prr
    float ror
    int n
    string status
  }
  SUBMISSION_RECORD {
    string id PK
    string case_id FK
    string submission_type
    string jurisdiction
    string status
    datetime deadline
    datetime submitted_at
  }
  VOICE_ADR_REPORT {
    string id PK
    string case_id FK
    string reporter_id FK
    text voice_transcript
    string provider
    string model
  }
  AUDIT_LOG {
    int id PK
    string actor_id
    string action
    string entity_type
    string entity_id
    text old_value
    text new_value
    text reason_for_change
  }
```

## AI pipeline — sequence

```mermaid
sequenceDiagram
  participant U as PV Officer
  participant FE as React SPA
  participant API as FastAPI
  participant W as Whisper Large v3
  participant G as GPT-4o
  participant DB as Postgres

  U->>FE: Upload clinician audio
  FE->>API: POST /cases/{id}/voice-adr (multipart)
  API->>W: transcribe(audio)
  W-->>API: transcript + provider + model
  API->>DB: INSERT VoiceADRReport
  API-->>FE: { transcript, provider, model }

  U->>FE: Click "Auto-Code MedDRA"
  FE->>API: POST /coding/cases/{id}/auto-code
  API->>G: extract_adverse_events(narrative)
  G-->>API: [{ verbatim, pt_code, pt_text, confidence }]
  loop per term
    API->>DB: INSERT CaseCoding (audit logged)
  end
  API-->>FE: { coded: N }

  U->>FE: Click "Voice Audit"
  FE->>API: POST /cases/{id}/voice-signal-audit
  API->>DB: SELECT VoiceADRReport, CaseCoding, SignalMetric
  API->>API: cross-validate (ADRSignalAnalyzer)
  API-->>FE: { missing_in_coding, signals_of_concern, drift }
```

## Compliance flow

```mermaid
flowchart TD
  A[Case received] -->|seriousness + category| B{Reporting category}
  B -->|expedited_7day| C[Deadline = received + 7d]
  B -->|expedited_15day| D[Deadline = received + 15d]
  B -->|periodic| E[Deadline = received + 90d]
  C --> F[SLA timer started]
  D --> F
  E --> F
  F --> G[AI MedDRA coding suggested]
  G --> H[Reviewer accepts/overrides]
  H --> I{Approved by QPPV?}
  I -->|yes| J[E2B XML generated]
  J --> K{Submitted on time?}
  K -->|yes| L[Compliance ✓]
  K -->|no| M[Compliance failure — banner triggered]
  I -->|no| N[Status = in_review]
```

## Threat model — STRIDE (summary)

| Threat | Mitigation |
|--------|------------|
| **Spoofing** | JWT HS256, bcrypt password hashing, no anonymous endpoints |
| **Tampering** | Server-side request signing path roadmap; HSTS + secure cookies in prod |
| **Repudiation** | `AuditLog` row per mutation; actor_id NOT NULL |
| **Information disclosure** | Role-based access control (`STAFF_ROLES` guard), CORS allow-list, no PII in logs |
| **Denial of service** | slowapi token bucket (60 req/min default), upload size cap (10 MB) |
| **Elevation of privilege** | Per-route role checks, suspended-account state |

## Security headers

Set on every response by `app/main.py`:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: geolocation=(), microphone=(), camera=()`

## Background jobs (planned)

OpenAI and Whisper calls currently run synchronously. The path to production parity is:
1. Add Redis (already in compose recipe).
2. Move OpenAI + Whisper invocations to RQ/Celery worker tasks with retry + idempotency keys.
3. Job status streamed back over SSE; UI shows real-time progress.

## Observability roadmap

| Concern | Now | Target |
|---------|-----|--------|
| Request logging | Structured stdout w/ request-ID | OpenTelemetry → Loki |
| Tracing | None | OTel spans → Tempo |
| Metrics | None | Prometheus `/metrics` |
| Error capture | Global handler logs | Sentry SDK |

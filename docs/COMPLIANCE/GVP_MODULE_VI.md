# EMA GVP Module VI — Coverage

EU Good Pharmacovigilance Practice Module VI ("Collection, management and submission of reports of suspected adverse reactions to medicinal products") governs ICSR workflows.

## Coverage

| Requirement | PharmaVig AI |
|-------------|--------------|
| VI.B.7 — Collection of ICSRs from multiple source types | Sources supported: spontaneous, literature, EHR, clinical_trial, social_media. Voice ADR intake via Whisper Large v3 as additional source. |
| VI.B.7.2 — Literature monitoring | Literature page with PMID dedup, relevance score, status lifecycle (pending → reviewed → icsr_created / irrelevant). |
| VI.B.7.5 — Internet & digital media | `source_type=social_media` enumerated. |
| VI.C.2.1 — Validity assessment | UI requires identifiable reporter (stub field), identifiable patient (initials/age/sex), suspect drug (product FK), suspect reaction (case_coding). Validity gate roadmap. |
| VI.C.3 — Follow-up | `AuditLog` timeline per case captures every state change with actor + rationale. |
| VI.C.4 — Coding | MedDRA AI auto-coding via GPT-4o + exact/fuzzy matcher. Manual override always available — every coding stored with `coder_type` and `confidence`. |
| VI.C.6.2.1 — Reporting timeframes | 7-day (life-threatening / death), 15-day (other expedited), periodic (90-day default). Deadline auto-computed on case create. |
| VI.C.6.3 — Electronic submission | E2B(R3) XML envelope per case. EudraVigilance gateway integration is operator-installed. |
| VI.App1 — Audit trail | `AuditLog` row per mutation, actor_id captured, append-only at application layer. |

## Signal management (Module IX adjacent)

PRR/ROR disproportionality with thresholds:
- PRR ≥ 2.0
- N (cases) ≥ 3
- χ² ≥ 4.0

Computed via `/api/v1/signals/compute-metrics`; trend sparklines per alert via `/api/v1/analytics/signal-trend/{id}`.

## Limitations

- QPPV oversight role exists (`qppv`) but is not enforced as a hard gate on submission — recommend wiring as required reviewer in v1.1.
- ICSR validity gate not yet enforced server-side. UI shows missing fields; submission proceeds.
- Literature monitoring auto-screening (AI relevance score) is per-article on ingest; full PubMed feed adapter ships separately.

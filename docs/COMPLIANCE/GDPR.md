# GDPR — Data Protection Posture

PharmaVig AI processes pharmacovigilance case data. While reporting obligations under the EU Clinical Trials Regulation and ICH E2B(R3) override Article 6 lawfulness questions for safety reporting, GDPR principles still apply.

## Article-by-article posture

| GDPR | PharmaVig position |
|------|---------------------|
| Art. 5(1)(a) Lawfulness | Processing is necessary for compliance with a legal obligation (pharmacovigilance reporting under EU Reg. 1235/2010 + Directive 2010/84). |
| Art. 5(1)(b) Purpose limitation | Schema explicitly contains only fields needed for ICSR processing. No marketing, no analytics-by-default. |
| Art. 5(1)(c) Data minimization | Only patient initials, age band, sex stored. No full names. No DOB. No SSN/national ID. |
| Art. 5(1)(d) Accuracy | Manual review of every AI output; full audit trail with rationale. |
| Art. 5(1)(e) Storage limitation | Retention policy is operator-configurable; recommended ≥ 6 years aligning with EMA / FDA expectations. |
| Art. 5(1)(f) Integrity and confidentiality | Bcrypt password hashing, JWT auth on every endpoint, audit log of every mutation. TLS at the edge. |
| Art. 25 Privacy by design | Default schema is minimal; PII fields require explicit operator action to extend. |
| Art. 30 Records of processing | `AuditLog` doubles as Art. 30 record. |
| Art. 32 Security of processing | See `docs/SECURITY.md`. |
| Art. 33 Breach notification | Operator responsibility — incident response runbook recommended in production deployment. |
| Art. 35 DPIA | Required for high-risk processing; template DPIA included in v1.1 roadmap. |

## Data subjects rights operational notes

- **Access (Art. 15)**: case data is structured and exportable as JSON via authenticated API.
- **Rectification (Art. 16)**: every field is editable by authorized roles; audit log captures the change.
- **Erasure (Art. 17)**: pharmacovigilance retention obligations may override erasure requests; if approved, operator deletes via SQL with audit-log entry capturing the basis.

## Subprocessors

Default install uses:
- **OpenAI** (US) for GPT-4o — Data Processing Addendum required if customer enables.
- **DeepInfra** (US) for Whisper Large v3 — DPA required if customer enables.
- Both can be turned off via `MOCK_WHISPER=true` and an empty `OPENAI_API_KEY`.

## Lawful basis for AI processing

Where AI processing involves special-category data (health), the lawful basis is Art. 9(2)(i) (public interest in the area of public health, ensuring high standards of quality and safety of healthcare and of medicinal products), combined with the legal obligation under EU pharmacovigilance regulations.

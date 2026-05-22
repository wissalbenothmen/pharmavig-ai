# Security Policy

## Reporting a vulnerability

Please email **security@pharmavigai.com** with:
- A concise description of the issue and impact
- Reproduction steps or a proof-of-concept
- Your contact details for follow-up

Do **not** open public GitHub issues for security reports.

We acknowledge receipt within **2 business days** and aim to ship a patch within **30 days** of confirmation.

## Threat model (summary)

See [`../ARCHITECTURE.md#threat-model--stride-summary`](../ARCHITECTURE.md) for the full STRIDE table.

| Vector | Control |
|--------|---------|
| Brute-force login | slowapi rate limit (60 req/min default), bcrypt cost factor 12 |
| Session theft | JWT HS256 with `ACCESS_TOKEN_EXPIRE_MINUTES`; refresh-token rotation roadmap |
| Secret leakage | `.env` never committed; SECRET_KEY length validation (≥32 chars); no defaults accepted |
| Cross-origin | CORS allow-list config-driven; no `*` in prod |
| Clickjacking | `X-Frame-Options: DENY` set globally |
| MIME sniffing | `X-Content-Type-Options: nosniff` |
| TLS downgrade | HSTS preload + includeSubDomains |
| SQL injection | SQLAlchemy ORM, no string interpolation in queries |
| XSS | React auto-escapes; no `dangerouslySetInnerHTML` |
| Audit tampering | `AuditLog` rows are append-only at the application layer; recommend WORM storage in prod |
| Insecure deserialization | Pydantic-validated request bodies only |
| File upload | Whitelist of audio extensions + max 10 MB cap |

## Cryptography

- **Passwords:** bcrypt (passlib) with default cost 12
- **JWT:** HS256 (HMAC-SHA256) — for multi-region deployments, migrate to RS256 with rotated keypairs
- **Transport:** Operators must terminate TLS 1.2+ at the edge (nginx / Cloudflare)
- **At-rest:** Postgres with disk encryption; recommend pgcrypto for narrative fields holding PII

## PII handling

PharmaVig AI is designed to store **pseudonymized** patient data only — initials, age band, sex. Full names and date-of-birth fields are intentionally absent from the schema. See [`COMPLIANCE/GDPR.md`](COMPLIANCE/GDPR.md).

## Dependencies

- Production dependencies in `backend/requirements.txt` and `frontend/package.json` are pinned.
- Recommend `pip-audit` and `npm audit` in CI.

## Out of scope

- Denial-of-service requiring botnet-scale traffic
- Social engineering of org admins
- Anything requiring physical access to a server

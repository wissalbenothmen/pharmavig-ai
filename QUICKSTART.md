# PharmaVig AI — Quick start

Get from zero to a running stack in under 5 minutes.

## Prerequisites
- Python 3.11+
- Node.js 18+

## 1. Backend

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
# source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:
- `SECRET_KEY` — generate with `python -c "import secrets; print(secrets.token_hex(32))"`
- `OPENAI_API_KEY` — optional; without it AI auto-code falls back to deterministic fuzzy matching
- `DEEPINFRA_API_KEY` — optional; without it voice transcription uses the mock (clinical Stevens-Johnson narrative)
- `MOCK_WHISPER=true` — set to skip remote calls entirely (useful for offline demos)

Seed and run:

```bash
python init_db.py                                # 22 cases, 8 products, 6 voice ADRs
python -m uvicorn app.main:app --reload --port 8027
```

API docs: http://localhost:8027/api/docs

## 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

App: **http://localhost:5027**

Vite proxies `/api` → `http://localhost:8027`, so no CORS config is needed in dev.

## 3. Demo credentials

| Role | Email | Password |
|------|-------|----------|
| PV Officer | pv@pharmavigai.com | PVOfficer2026! |
| Safety Scientist | safety@pharmavigai.com | Safety2026! |
| QPPV | qppv@pharmavigai.com | QPPV2026! |

## 4. What to click first

1. **Dashboard** — see the animated compliance gauge + live AI Activity feed.
2. **Signals** — every row has its own PRR trend sparkline.
3. **Cases** → open any case → **Overview** — AI Case Summary card with deadline urgency.
4. **Cases** → open any case → **Submissions** — full ICH E2B(R3) XML preview with Download / Submit / Validate.
5. **Cases** → open any case → drag a `.wav` / `.mp3` into the Voice ADR Intake card.

## 5. Run tests

```bash
cd backend && python -m pytest -q
```

65 tests, all green.

## 6. Take screenshots

```bash
cd ..
pip install playwright
playwright install chromium
python project-audit/take_screenshots.py
```

Outputs land in `project-audit/screenshots/`.

## Troubleshooting

- **Backend fails on startup** — verify `.env` has SECRET_KEY ≥ 32 chars (no defaults).
- **CORS errors** — confirm `ALLOWED_ORIGINS` is a JSON array in `.env` (e.g. `["http://localhost:5027"]`).
- **Voice upload fails** — set `MOCK_WHISPER=true` to skip remote calls.
- **Frontend blank** — restart `npm run dev` after editing `tailwind.config.js`.
- **Database errors** — delete `backend/pharmavigai_audit.db` and re-run `python init_db.py`.

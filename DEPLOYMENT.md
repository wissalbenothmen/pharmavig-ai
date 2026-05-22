# Deployment — PharmaVig AI

## Docker Compose

```bash
cp backend/.env.example backend/.env
# Edit backend/.env with production credentials
docker compose up --build -d
docker compose exec backend python seed_audit_data.py
```

## Manual Deployment

### Backend

```bash
cd backend
pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export DATABASE_URL="sqlite:///./prod.db"
export OPENAI_API_KEY="sk-..."
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8027
```

### Frontend

```bash
cd frontend && npm run build
# Serve dist/ with nginx or a static file server
```

## Required Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| SECRET_KEY | Yes | JWT signing key (64+ hex chars) |
| DATABASE_URL | Yes | SQLite or PostgreSQL URI |
| OPENAI_API_KEY | Yes | AI processing |
| ALLOWED_ORIGINS | Yes | CORS whitelist (production domain) |
| RATE_LIMIT_PER_MINUTE | No | Default: 60 |

## Security Checklist

- [ ] Change default admin password
- [ ] Use strong unique SECRET_KEY
- [ ] Restrict ALLOWED_ORIGINS to production domain
- [ ] Enable HTTPS with TLS certificate
- [ ] Configure log rotation

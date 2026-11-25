# 05 — PRODUCTION DEPLOYMENT & INFRASTRUCTURE REVIEW

**Backend Host:** Render Web Service (FastAPI / Uvicorn)  
**Database Host:** Neon Serverless PostgreSQL / Render PostgreSQL  
**Frontend Host:** Streamlit Community Cloud / Render Web Service  
**Local Fallback:** SQLite 3 (`backend/minor.db`)

---

## 1. Cloud Architecture Overview

```
+------------------------------------+          +------------------------------------+
|     Candidate / Administrator      |          |     Candidate / Administrator      |
|           Web Browser              |          |           Web Browser              |
+-----------------+------------------+          +-----------------+------------------+
                  |                                               |
                  | HTTPS (Port 443)                              | HTTPS (Port 443)
                  v                                               v
+------------------------------------+          +------------------------------------+
|    Streamlit Community Cloud       |          |         Render Web Service         |
|         (Frontend App)             |  ----->  |       (FastAPI REST Backend)       |
|    URL: *.streamlit.app            |  HTTPX   |    URL: *.onrender.com/api/v1      |
+------------------------------------+          +-----------------+------------------+
                                                                  |
                                                                  | SSL / TLS (Port 5432)
                                                                  v
                                                +------------------------------------+
                                                |     Neon Serverless PostgreSQL     |
                                                |       (Relational Database)        |
                                                |     13 Tables, Indexes, Alembic    |
                                                +------------------------------------+
```

---

## 2. Infrastructure Specification (`render.yaml`)

The repository root includes a declarative Infrastructure-as-Code specification `render.yaml` defining the production build pipeline:

```yaml
services:
  # 1. FastAPI Backend Web Service
  - type: web
    name: exam-portal-backend
    env: python
    region: oregon
    plan: free
    buildCommand: pip install -r backend/requirements.txt && cd backend && alembic upgrade head
    startCommand: cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 4
    envVars:
      - key: DATABASE_URL
        sync: false
      - key: SECRET_KEY
        generateValue: true
      - key: ENVIRONMENT
        value: "production"
      - key: ACCESS_TOKEN_EXPIRE_MINUTES
        value: "180"
      - key: ALLOWED_ORIGINS
        value: "*"

  # 2. Streamlit Frontend Web Service
  - type: web
    name: exam-portal-frontend
    env: python
    region: oregon
    plan: free
    buildCommand: pip install -r frontend/requirements.txt
    startCommand: cd frontend && streamlit run app.py --server.port $PORT --server.headless true --server.enableCORS false
    envVars:
      - key: API_BASE_URL
        fromService:
          name: exam-portal-backend
          type: web
          property: host
```

---

## 3. Environment Variables Matrix

| Service | Variable Name | Required | Default / Example Value | Description |
|---|---|---|---|---|
| **Backend** | `DATABASE_URL` | Optional (Production) | `postgresql://user:pass@ep-cool-fog.neon.tech/exam_portal?sslmode=require` | Managed PostgreSQL connection string. If omitted, falls back to local SQLite. |
| **Backend** | `SQLITE_URL` | Optional (Local) | `sqlite:///E:/Minor/backend/minor.db` | Local file path for offline development. |
| **Backend** | `SECRET_KEY` | **Required (Prod)** | Cryptographic 64-char hex string | Key for signing JWT tokens. App warns if default is left in production. |
| **Backend** | `ENVIRONMENT` | Recommended | `production` | Enables production security logging and strict SSL checks. |
| **Backend** | `ACCESS_TOKEN_EXPIRE_MINUTES` | Optional | `180` | Lifetime of candidate/admin JWT bearer tokens (3 hours). |
| **Backend** | `ALLOWED_ORIGINS` | Optional | `*` (or `https://*.streamlit.app`) | CORS whitelist allowing Streamlit frontend requests. |
| **Frontend** | `API_BASE_URL` | **Required** | `https://exam-portal-backend.onrender.com/api/v1` | URL of the deployed FastAPI backend. |

---

## 4. Operational Risk Analysis & Mitigation

1. **Free-Tier Cold Starts (Render / Neon):**
   - *Risk:* On Render free tier, web services spin down after 15 minutes of inactivity; the first request after idle can take 30-50 seconds to boot.
   - *Mitigation:* A lightweight `/health` endpoint is provided. Users or administrators can configure a free 5-minute ping monitor (e.g., UptimeRobot or Cron) to keep the backend warm during critical examination schedules.
2. **Database Migration Separation:**
   - *Risk:* Running full demo data seed scripts on production startup can overwrite user accounts or duplicate records.
   - *Mitigation:* The build command in `render.yaml` strictly executes `alembic upgrade head`. The administrative account is seeded safely via `seed_admin_user()` only if no users exist. Demo question bank seeding is executed manually via `python -m app.utils.seed_demo_data`.
3. **Database Dialect Portability:**
   - *Risk:* SQLAlchemy models or Alembic scripts relying on dialect-specific syntax (e.g. SQLite batch alterations vs. Postgres ALTER TABLE) can fail across environments.
   - *Mitigation:* `backend/alembic/env.py` has `render_as_batch=True` enabled with explicit naming conventions configured in `backend/app/database.py`, guaranteeing clean execution on both SQLite and PostgreSQL.

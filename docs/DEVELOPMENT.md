# Development

## Prerequisites

- Python 3.12+
- Node.js 20+
- Docker Desktop (for PostgreSQL)

## Configure the database

The API defaults to a local SQLite database at `apps/api/signalreach.db`. To use PostgreSQL locally, start the included service:

```bash
docker compose up -d db
```

Copy `.env.example` to `.env` and use the supplied PostgreSQL `DATABASE_URL`. The sample credentials are for local development only. Use managed secrets and unique credentials outside local development.

## API

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn signalreach.main:app --reload
```

API docs: http://localhost:8000/docs

Tables are created automatically when the API starts. Schema migrations (Alembic) will be added before production use.

## Web

```bash
cd apps/web
npm install
npm run dev
```

Web app: http://localhost:5173

Set `VITE_API_URL=http://localhost:8000` in the web app environment when the API is hosted elsewhere.

## Current API

- `GET /health`: service health.
- `POST /api/v1/workspaces`: create a workspace.
- `GET /api/v1/workspaces/{workspace_id}`: retrieve a workspace.
- `POST /api/v1/workspaces/{workspace_id}/prospects`: create a prospect with source evidence and a draft.
- `GET /api/v1/workspaces/{workspace_id}/prospects`: list prospects.
- `POST /api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision`: approve or reject a draft.

Workspaces and prospects are stored in SQLite or PostgreSQL through SQLAlchemy. Approval records an authorization decision only; it never sends a message.

## Before real customer use

The current API is a development foundation, not production-ready. Authentication, tenant authorization, database migrations, audit events, rate limits, and compliant discovery integrations must be implemented and reviewed before storing real customer or prospect data.

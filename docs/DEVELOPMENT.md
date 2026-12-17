# Development

## Prerequisites

- Python 3.12+
- Node.js 20+
- Docker Desktop

## Start PostgreSQL

```bash
docker compose up -d db
```

## API

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn signalreach.main:app --reload
```

API docs: http://localhost:8000/docs

## Web

```bash
cd apps/web
npm install
npm run dev
```

Web app: http://localhost:5173

## Current API

- `GET /health`: service health.
- `POST /api/v1/workspaces`: create a workspace.
- `GET /api/v1/workspaces/{workspace_id}`: retrieve a workspace.
- `POST /api/v1/workspaces/{workspace_id}/prospects`: create a prospect with source evidence and a draft.
- `GET /api/v1/workspaces/{workspace_id}/prospects`: list prospects.
- `POST /api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision`: approve or reject a draft.

The current API uses an in-memory repository for a runnable vertical slice. PostgreSQL persistence and authentication are the next implementation gates before real customer data is used.

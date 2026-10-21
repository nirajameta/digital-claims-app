# Insurance Claim App

Policyholder portal for self-registration, online claim submission with document upload, and a login task list for claim confirmation messages.

The project is split into two apps:

- `backend/` — FastAPI microservices, PostgreSQL, SQLAlchemy, Pydantic, Alembic
- `frontend/` — Vite + React + TypeScript

## Architecture

Independent services talk over synchronous REST. Claim confirmation is published asynchronously on Redis so the notification service can create a task for the policyholder.

```
Vite UI (5173)
    -> API Gateway (8000)
        -> Auth service (8001)
        -> Claims service (8002)
        -> Notification service (8003)
Redis  : claim.submitted events
PostgreSQL : auth_db, claims_db, notifications_db
```

## Run the backend

Docker Desktop must be running.

```powershell
cd backend
docker compose up --build
```

Gateway health: http://localhost:8000/health

Tables are created on service startup. Alembic migrations also live in each service if you want explicit schema control:

```powershell
cd backend\services\auth-service
$env:PYTHONPATH="..\.."
alembic upgrade head
```

Repeat for `claims-service` and `notification-service`.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

Vite proxies `/api` to the gateway on port 8000.

## What you can do

1. Register as a policyholder and sign in.
2. Submit a claim with optional PDF/JPG/PNG documents (max 5 files, 5 MB each).
3. After login, the static confirmation message appears as a task/notification.

## Validation, logging, performance

- Client validation in `frontend/src/validation.ts`
- Server validation with Pydantic plus HTML stripping via Bleach
- JSON structured logs (`INFO` request completion, `ERROR` failures)
- DB indexes on email, claim user/status/reference, and notification unread flags
- SQLAlchemy pool + statement timeout
- Locust load test in `backend/load-tests`

```powershell
pip install locust
cd backend\load-tests
locust -f locustfile.py --host http://localhost:8000
```

## Default credentials

There is no seed user. Register from the UI. Change `JWT_SECRET` in `backend/docker-compose.yml` before any real deployment.

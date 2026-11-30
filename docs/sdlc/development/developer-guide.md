# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `21d34de` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
PMS23 is a generated performance-management system made of two independent apps in one repo. The frontend (frontend/) is an approved React 19 + Vite SPA whose screens currently render seeded sample data rather than calling the API. The backend (backend/) is a FastAPI 0.115 service with SQLAlchemy models, Pydantic schemas and Alembic migrations; auth, employees, goals, check-ins, praise, notifications and audit-log are implemented, while dashboard/me, analytics, objectives and password-reset still return a typed StubResponse placeholder. The backend defaults to a local SQLite file so it runs with no database server, but docker-compose.yml provisions Postgres 16 and Redis for a fuller local environment, and DATABASE_URL/ALLOWED_ORIGINS switch it to a real deployment.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Python 3.12 (matches backend/Dockerfile)
- Node.js 18+ (frontend uses Vite 6, React 19, TypeScript 5.6)
- pip and npm
- Docker and Docker Compose (optional, for Postgres/Redis via docker-compose.yml)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. git clone <repo-url> && cd PMS23
2. cd backend && pip install -r requirements.txt
3. (optional) copy .env.example to .env and set DATABASE_URL / ALLOWED_ORIGINS for your environment; defaults to a local sqlite:///./app.db and http://localhost:5173
4. Apply schema migrations: alembic upgrade head (the app no longer creates tables at startup)
5. cd ../frontend && npm install
6. (optional) set VITE_API_BASE_URL and VITE_API_SECRET_KEY if pointing the SPA at a real backend instance
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `cd backend && uvicorn app.main:app --reload` | Runs the FastAPI service with autoreload; exposes /health and all routers mounted in app/routers/__init__.py |
| backend lint | `cd backend && ruff check .` | Lints the backend with ruff per backend/ruff.toml |
| backend format | `cd backend && ruff format .` | Formats backend source with ruff |
| frontend dev | `cd frontend && npm run dev` | Starts the Vite dev server for the SPA |
| frontend build | `cd frontend && npm run build` | Bundles the SPA with vite build (does not typecheck) |
| frontend preview | `cd frontend && npm run preview` | Serves the production build locally |
| frontend typecheck | `cd frontend && npm run typecheck` | Runs tsc --noEmit over the frontend |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the whole frontend app; gate the platform runs during development |
| frontend format | `cd frontend && npm run format` | Applies Prettier formatting |
| docker services | `docker compose up -d` | Starts Postgres 16 and two Redis instances (db, redis-queue, redis) defined in docker-compose.yml |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `backend/` | FastAPI service: app code, Alembic migrations, tests |
| `backend/app/` | Application package: main.py entrypoint, models.py, schemas.py, security.py, routers/, services.py |
| `backend/app/routers/` | One FastAPI router per resource (auth, employees, goals, objectives, dashboard, analytics, praise, notifications, audit), mounted via ALL_ROUTERS |
| `backend/alembic/` | Alembic migration environment and versioned schema migrations |
| `backend/tests/` | Pytest suite, including unit/ and integration/ subpackages |
| `backend/scripts/` | Standalone operational scripts (e.g. check_connections.py) |
| `frontend/` | React 19 + Vite single-page app: approved screens, build/test config |
| `frontend/src/` | Application source: screens/, lib/ (api client, UI/icon/brand vocabulary), App.tsx route table, main.tsx entrypoint |
| `frontend/e2e/` | Playwright acceptance specs run against the built app or a deployed URL |
| `frontend/coverage/` | Vitest coverage output (json-summary) read by the platform dashboard |
| `.devcontainer/` | VS Code devcontainer configuration for a consistent dev environment |
| `.quorq/` | Quorq AI SDLC platform metadata for this generated project |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Backend: one router module per resource under app/routers/, all registered together in the ALL_ROUTERS tuple in app/routers/__init__.py
- Backend: Pydantic schemas follow an *Create / *Update / *Read naming pattern per entity in app/schemas.py
- Backend: unimplemented endpoints return a typed StubResponse (endpoint, status, detail) rather than failing, so the OpenAPI document stays complete
- Backend: UUID primary keys use a custom GUID TypeDecorator so the same model works against Postgres and SQLite
- Backend: access control goes through get_current_user / require_roles dependencies in app/security.py; reporting-line checks go through app/scoping.py
- Backend: sensitive mutations (employee changes, manager reassignment, personal-data deletion) are recorded via app/audit.py's record_change into the AuditLog model
- Backend: schema changes are made via Alembic migrations under backend/alembic/versions/, never via create_all at runtime
- Frontend: one module per approved screen under src/screens/, each paired with a colocated *.test.tsx
- Frontend: all backend calls go through the single apiFetch wrapper in src/lib/api.ts, which attaches the bearer token and base URL
- Frontend: brand/styling tokens live in src/lib/brand.ts and src/index.css; shared UI/icon components in src/lib/ui.tsx and src/lib/icons.tsx
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs the pytest suite (tests/, tests/unit/, tests/integration/); pythonpath is set via pytest.ini |
| backend coverage | `cd backend && pytest --cov` | Runs tests with coverage, matching the pytest-cov dependency used for the platform's sprint check |
| frontend unit tests | `cd frontend && npm test` | Runs Vitest component tests colocated with screens, using jsdom |
| frontend e2e | `cd frontend && npm run test:e2e` | Runs Playwright specs from e2e/; without E2E_BASE_URL it boots the backend (from backend/.venv) and a built frontend preview locally |
| install e2e browser | `cd frontend && npm run test:e2e:install` | Installs the Chromium browser Playwright needs before the first e2e run |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend starts but API calls fail with missing table errors | The app no longer calls create_all on startup; run 'alembic upgrade head' from backend/ to apply migrations before starting uvicorn |
| Frontend dev server calls to the API are blocked by CORS | The backend's CORS middleware defaults to http://localhost:5173 and http://127.0.0.1:5173 when ALLOWED_ORIGINS is unset; set ALLOWED_ORIGINS to a comma-separated list if serving the frontend from another origin |
| npm run build succeeds but deployment or CI fails on type errors | vite build does not typecheck; run 'npm run typecheck' (tsc --noEmit) to catch issues before they surface elsewhere |
| Playwright e2e run fails to start the backend | playwright.config.ts expects backend dependencies installed into backend/.venv and launches uvicorn from there; install requirements into that venv first, or set E2E_BASE_URL to point at an already-running instance |
| Frontend requests are unauthenticated (401) even after login | apiFetch sends the token from getSessionToken() (localStorage) if present, else VITE_API_SECRET_KEY; confirm the login screen calls setSessionToken with the access_token returned from POST /auth/login |
<!-- sdlc:auto:end troubleshooting -->

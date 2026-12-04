# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `72f7aab` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
PMS23 is a generated performance-management system consisting of two separate applications in one repo: a Vite + React 19 SPA (the approved, reviewed UI design, currently rendering seeded sample data) and a FastAPI 0.115 backend. The backend has a real auth/session layer, RBAC, audit logging, and working routers for employees, goals, dashboard, praise and notifications, backed by SQLAlchemy models and Alembic migrations; a few routes (objectives, analytics, password reset) are still typed stubs returning a placeholder body. The backend defaults to a local SQLite file so it runs with no database server, while docker-compose provides Postgres and Redis for a fuller local setup matching the approved AWS/Postgres architecture.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for Vite 6 / React 19 frontend tooling)
- Python 3.12
- pip
- Docker and docker-compose (optional, for Postgres/Redis matching the approved architecture)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository
2. cd backend && pip install -r requirements.txt
3. (optional) copy .env.example to .env and set values such as DATABASE_URL, ALLOWED_ORIGINS, and the auth secret
4. (optional) docker-compose up -d — starts Postgres and Redis if you want them instead of the SQLite default
5. cd backend && alembic upgrade head — creates the schema (the app no longer auto-creates tables at startup)
6. cd backend && uvicorn app.main:app --reload — start the API
7. cd frontend && npm install
8. cd frontend && npm run dev — start the SPA
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev server | `uvicorn app.main:app --reload` | Runs the FastAPI app with reload, from backend/ |
| frontend dev server | `npm run dev` | Starts the Vite dev server for the SPA, from frontend/ |
| frontend build | `npm run build` | Bundles the app with Vite (does not typecheck) |
| frontend preview | `npm run preview` | Serves the production build locally |
| infra services | `docker-compose up -d` | Starts Postgres and Redis containers defined in docker-compose.yml |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `backend/app` | FastAPI application: main entrypoint, models, schemas, security, services, and the routers/ package (one module per resource) |
| `backend/alembic` | Schema migrations; alembic.ini and versioned migration scripts, run before the app starts |
| `backend/tests` | Pytest unit and integration tests, plus e2e helper scripts for migrating/seeding a test database |
| `backend/scripts` | Operational scripts, e.g. check_connections.py |
| `frontend/src` | React SPA source: screens/ (one per approved screen), blocks/ (page/component building blocks), lib/ (api client, ui kit, icons, brand tokens) |
| `frontend/e2e` | Playwright acceptance specs run against either a locally built app or a deployed URL |
| `.devcontainer` | VS Code devcontainer configuration |
| `.quorq` | Quorq platform metadata for this generated project (handoff/prepared/project-start records) |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- One FastAPI router per resource under backend/app/routers, all mounted via the ALL_ROUTERS tuple in routers/__init__.py
- SQLAlchemy models (backend/app/models.py) hold only columns/foreign keys; access control and queries live in routers/services, not in relationship() graphs
- Cross-database UUID primary keys via a custom GUID TypeDecorator (native uuid on Postgres, CHAR(36) on SQLite)
- Pydantic schemas mirror each model with a *Create/*Update/*Read split; unimplemented endpoints return a typed StubResponse rather than a stub error
- Role-based access enforced with get_current_user / require_roles dependencies and reporting-line checks in app/scoping.py
- Mutations that matter for compliance/audit write an AuditLog row via app.audit.record_change
- Frontend: one module per approved screen under src/screens, shared page/UI building blocks in src/blocks and src/lib/ui.tsx, brand tokens in src/lib/brand.ts and index.css
- Frontend API access is centralized in src/lib/api.ts (apiFetch, session token in localStorage); screens currently render seeded sample data rather than calling it
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `pytest` | Runs backend unit/integration tests (run from backend/, pythonpath set via pytest.ini) |
| backend lint | `ruff check .` | Lints the backend code |
| backend format | `ruff format .` | Formats the backend code |
| frontend unit tests | `npm test` | Runs Vitest component tests colocated with components |
| frontend lint | `npm run lint` | Runs ESLint over the frontend app |
| frontend typecheck | `npm run typecheck` | Runs tsc --noEmit (not run by npm run build) |
| frontend e2e install | `npm run test:e2e:install` | Installs the Playwright Chromium browser |
| frontend e2e tests | `npm run test:e2e` | Runs Playwright specs from frontend/e2e; builds/serves the app and boots the backend locally unless E2E_BASE_URL is set |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Frontend calls to the API fail with a CORS error | Set ALLOWED_ORIGINS (comma-separated) to the frontend's origin; the backend otherwise only allows the local Vite dev origins |
| Backend starts but queries fail because no tables exist | Run 'alembic upgrade head' in backend/ before starting the app — the lifespan no longer calls create_all |
| 'pytest' fails with ImportError: No module named app | Run pytest from the backend/ directory, where pytest.ini sets pythonpath = . |
| 'npm run build' succeeds but deployment/typecheck later fails | Run 'npm run typecheck' (tsc --noEmit) locally — the build step does not typecheck |
| Playwright tests fail to launch a browser | Run 'npm run test:e2e:install' first to fetch Chromium |
| Login returns 401 for a seemingly correct user | Check the user's is_active flag and password hash; auth.py returns one generic 'Invalid email or password' message for unknown email, wrong password, or an inactive account |
<!-- sdlc:auto:end troubleshooting -->

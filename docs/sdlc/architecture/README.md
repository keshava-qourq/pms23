# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-SUM-001 · approved · source: architecture:summary

PMS23 is a single-region AWS deployment: React 19 SPA, FastAPI 0.115 REST backend, PostgreSQL 16, Redis for cache+queue, SendGrid for email, serving one organisation of 200-1,000 employees.

Role-based access control (employee, manager, HR admin, executive read-only) gates every endpoint. Redis caches analytics dashboards and backs a queue for a background worker that sends due-date/check-in reminders; if email fails, the in-app notification is still created and the failure logged. Single AWS region chosen to meet data-residency and GDPR-style obligations (export, delete/anonymise, audit). Architecture version 1, status approved.

**Related:** REQ-STACK-001, REQ-SERVICES-001

### ARCH-COMP-001 · approved · source: architecture:components:frontend

Web App (SPA) built in React 19: login, goal trackers with progress bars, personal/team dashboards, check-ins, praise and executive analytics.

Enforces role-appropriate navigation and renders empty states.

**Related:** REQ-STACK-001

### ARCH-COMP-002 · approved · source: architecture:components:backend_api

Performance Management API (FastAPI 0.115): the REST API implementing authentication, RBAC, employee/reporting-line management, goals/objectives, progress/check-ins, notifications, praise, dashboards, audit logging and GDPR export/delete.

Single backend service exposing all endpoints listed under ARCH-API-001..005.

**Related:** REQ-STACK-001

### ARCH-COMP-003 · approved · source: architecture:components:worker

Reminder & Notification Worker (arq worker on the FastAPI codebase, Python 3.12): processes scheduled due-date/overdue check-in reminders.

Creates in-app notifications and sends emails via SendGrid; logs failures without losing the in-app notification.

**Related:** REQ-SERVICES-001

### ARCH-COMP-004 · approved · source: architecture:components:database

Relational Database (PostgreSQL 16): stores all relational HR and performance data with referential integrity and encryption at rest.

Supports aggregate queries for dashboards; source of truth for the audit trail.

**Related:** REQ-STACK-001

### ARCH-COMP-005 · approved · source: architecture:components:cache

Dashboard Cache (Redis 7): caches aggregated dashboard/team-view results to keep analytics fast during the appraisal period.

Falls back to a PostgreSQL aggregate query and repopulates on a cache miss (see ARCH-CP-004).

**Related:** REQ-SERVICES-001

### ARCH-COMP-006 · approved · source: architecture:components:queue

Job Queue (Redis 7): holds scheduled and batched reminder jobs so email/notification work runs out of the request path.

Feeds the Reminder & Notification Worker (ARCH-COMP-003).

**Related:** REQ-SERVICES-001

### ARCH-COMP-007 · approved · source: architecture:components:email

Transactional Email (SendGrid): sends reminder, password-reset and feedback emails with good deliverability for an internal audience.

Used by the worker (reminders) and the API (password reset, praise notifications).

**Related:** REQ-SERVICES-001

### ARCH-CP-001 · approved · source: architecture:critical_path:login

Login and role-based access: credentials are verified, a JWT carrying the role is issued, and failures return a generic error.

User submits email/password; backend verifies hashed password, issues a JWT carrying the role, and returns a generic error on any failure without revealing which field was wrong. Subsequent requests are authorised per role and reporting line.

### ARCH-CP-002 · approved · source: architecture:critical_path:reminders

Due-date and check-in reminders: a scheduled sweep enqueues reminder jobs; the worker always creates an in-app notification and attempts email, logging failures.

A scheduled sweep enqueues reminder jobs for goals due soon or with overdue check-ins; the worker always creates an in-app notification, then attempts a SendGrid email and logs any failure so nothing is silently lost.

**Related:** ARCH-COMP-003, ARCH-COMP-006, ARCH-COMP-007

### ARCH-CP-003 · approved · source: architecture:critical_path:reporting_line

Reporting-line change with cycle prevention: HR admin reassigns a manager; cyclical assignments are rejected, access updates, and an audit entry is written.

HR admin sets or reassigns an employee's manager; the service rejects assignments that would create a cycle, updates access so the previous manager loses visibility, and writes an audit entry.

### ARCH-CP-004 · approved · source: architecture:critical_path:dashboard_cache

Personal dashboard with cached aggregates: dashboard reads from Redis cache, falling back to a PostgreSQL aggregate query on a cache miss and repopulating the cache.

Employee opens their dashboard; the backend serves goal progress and due-date flags from the Redis cache, falling back to a PostgreSQL aggregate query and repopulating the cache on a miss.

**Related:** ARCH-COMP-005, ARCH-COMP-004

### ARCH-DATA-001 · approved · source: architecture:entities

Core relational data model: users, objectives, goals, check-ins, praise, password-reset tokens, notifications and an audit log.

- users: id, name, email, password_hash, role, manager_id, is_active, anonymised_at, created_at, updated_at
- objectives: id, title, description, level, owner_id, created_at
- goals: id, owner_id, created_by, parent_objective_id, title, description, target_metric, progress_type, progress_percent, status, check_in_interval_days, due_date, completed_at, created_at, updated_at
- check_ins: id, goal_id, author_id, note, created_at
- praise: id, sender_id, recipient_id, message, created_at
- notifications: id, user_id, type, message, is_read, email_status, created_at
- password_reset_tokens: id, user_id, token_hash, expires_at, used_at, created_at
- audit_log: id, actor_id, entity_type, entity_id, action, changes, created_at

**Related:** ARCH-COMP-004

### ARCH-API-001 · approved · source: architecture:endpoints:auth

Auth endpoints: login, logout, and password reset request/confirm.

- POST /auth/login -- authenticate with email/password; returns JWT and role; generic error on failure.
- POST /auth/logout -- end the current session.
- POST /auth/password-reset/request -- send a time-limited reset link to a registered email.
- POST /auth/password-reset/confirm -- set a new password with a valid, unused, unexpired token.

**Related:** ARCH-CP-001

### ARCH-API-002 · approved · source: architecture:endpoints:employees

Employee, reporting-line and data-protection endpoints managed by HR admins.

- POST /employees -- create an employee record (name, email, role).
- PUT /employees/{id} -- edit an employee record.
- POST /employees/{id}/deactivate -- deactivate so they can no longer log in while keeping history.
- PUT /employees/{id}/manager -- set/reassign a manager, rejecting cycles.
- GET /employees/{id}/export -- export an individual's personal and performance data.
- DELETE /employees/{id}/personal-data -- delete/anonymise identifying data on an approved request; writes audit entry.
- GET /audit-log -- view who changed what and when.

**Related:** ARCH-CP-003

### ARCH-API-003 · approved · source: architecture:endpoints:goals

Goal and objective endpoints covering creation, editing, progress, check-ins and cascading.

- POST /goals -- create a goal (self or, for managers, a direct report); optional parent objective.
- GET /goals -- list goals visible to the caller per role and reporting line.
- PUT /goals/{id} -- edit a goal's details or link/unlink a parent objective.
- PATCH /goals/{id}/progress -- update progress by percentage (0-100) or status; marks complete at 100%/Completed.
- POST /goals/{id}/check-ins -- add a dated check-in note.
- GET /goals/{id}/check-ins -- list a goal's check-ins chronologically.
- GET /objectives -- list higher-level objectives available to cascade from.

### ARCH-API-004 · approved · source: architecture:endpoints:dashboard_analytics

Dashboard and analytics endpoints for personal, team and executive views.

- GET /dashboard/me -- personal goal dashboard with progress, due dates and flags; cached aggregate.
- GET /dashboard/team -- manager team view of direct reports' goals and progress; cached aggregate.
- GET /analytics -- executive read-only org-level analytics (cycle completion, ratings/goal aggregates).

**Related:** ARCH-CP-004

### ARCH-API-005 · approved · source: architecture:endpoints:praise_notifications

Praise and in-app notification endpoints.

- POST /praise -- send a praise note naming a recipient and message; notifies recipient in-app.
- GET /praise/received -- list praise received by the caller, most recent first.
- GET /notifications -- list the caller's in-app notifications.
- PATCH /notifications/{id}/read -- mark/dismiss a notification as read.

**Related:** ARCH-CP-002

### ARCH-DEPLOY-001 · approved · source: architecture:deployment_nodes

Target single-region AWS deployment topology for all components.

- Web App: React 19 SPA served via S3 + CloudFront (single region), static build.
- API Service: FastAPI 0.115 (Uvicorn), Python 3.12 container on ECS Fargate.
- Reminder Worker: arq worker on the FastAPI codebase, Python 3.12 container on ECS Fargate.
- PostgreSQL: Amazon RDS for PostgreSQL 16, managed, encryption at rest, single region.
- Redis: Amazon ElastiCache for Redis 7 (cache + queue), managed, single region.
- SendGrid: external SaaS transactional email API.

**Related:** ARCH-COMP-001, ARCH-COMP-002, ARCH-COMP-003, ARCH-COMP-004, ARCH-COMP-005, ARCH-COMP-006, ARCH-COMP-007

### ARCH-TECH-001 · approved · source: architecture:technology_decision:frontend

Frontend: React 19 chosen over Vue/Angular.

Builds the four interaction-heavy surfaces (goal trackers, multi-step forms, dashboards, praise threads) as a responsive SPA served from CloudFront; widest developer pool for a tight deadline. Alternatives considered: Vue, Angular.

**Related:** REQ-STACK-001

### ARCH-TECH-002 · approved · source: architecture:technology_decision:backend

Backend: FastAPI 0.115 chosen over Django REST Framework/Express.

Expresses RBAC, configurable goal/check-in rules and the audit trail clearly, with Pydantic request validation enforcing permission and form checks before data is written. Alternatives considered: Django REST Framework, Express.

**Related:** REQ-STACK-001

### ARCH-TECH-003 · approved · source: architecture:technology_decision:database

Database: PostgreSQL 16 chosen over MySQL/SQL Server.

Enforces the relational model (reporting lines, cascaded goals, objectives, check-ins) and runs dashboard aggregates reliably; jsonb stores audit change-sets and row-level control suits sensitive HR data. Alternatives considered: MySQL, SQL Server.

**Related:** REQ-STACK-001

### ARCH-TECH-004 · approved · source: architecture:technology_decision:cloud

Cloud: AWS chosen over Azure/GCP.

Single-region RDS, ElastiCache and ECS give dependable hosting, backups, access controls and data-residency for one organisation's HR data. Alternatives considered: Azure, GCP.

**Related:** REQ-STACK-001
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| frontend | Web App (SPA) | React 19 | Responsive UI for login, goal trackers with progress bars, personal and team dashboards, check-ins, praise and executive analytics; enforces role-appropriate navigation and renders empty states. | backend_api |
| backend_api | Performance Management API | FastAPI 0.115 | REST API implementing authentication, RBAC, employee and reporting-line management, goals and objectives, progress and check-ins, notifications, praise, dashboards, audit logging and GDPR export/delete. | database, cache, queue |
| worker | Reminder & Notification Worker | FastAPI 0.115 (arq worker, Python 3.12) | Background job runner that processes scheduled due-date/overdue check-in reminders, creates in-app notifications and sends emails via SendGrid, logging failures without losing the in-app notification. | database, queue, email |
| database | Relational Database | PostgreSQL 16 | Stores all relational HR and performance data with referential integrity, aggregate queries for dashboards, and encryption at rest; source of truth for the audit trail. | — |
| cache | Dashboard Cache | Redis 7 | Caches aggregated dashboard/team-view results to keep analytics fast during the appraisal period. | — |
| queue | Job Queue | Redis 7 | Holds scheduled and batched reminder jobs so email/notification work runs out of the request path. | — |
| email | Transactional Email | SendGrid | Sends reminder, password-reset and feedback emails with good deliverability for an internal audience. | — |

```mermaid
graph TD
  c_frontend["Web App (SPA)"]
  c_backend_api["Performance Management API"]
  c_worker["Reminder & Notification Worker"]
  c_database["Relational Database"]
  c_cache["Dashboard Cache"]
  c_queue["Job Queue"]
  c_email["Transactional Email"]
  c_frontend --> c_backend_api
  c_backend_api --> c_database
  c_backend_api --> c_cache
  c_backend_api --> c_queue
  c_worker --> c_database
  c_worker --> c_queue
  c_worker --> c_email
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Login and role-based access

User submits email/password; backend verifies hashed password, issues a JWT carrying the role, and returns a generic error on any failure without revealing which field was wrong. Subsequent requests are authorised per role and reporting line.

- **Components:** frontend, backend_api, database
- **Modules:** auth.routes, auth.service, auth.security, rbac.dependencies
- **Key functions:** login(email, password), verify_password(raw, hash), create_access_token(user), require_role(roles), can_access_employee(actor, target)

```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend
  participant API as Backend API
  participant DB as PostgreSQL
  U->>FE: Enter email and password
  FE->>API: POST /auth/login
  API->>DB: Fetch active user by email
  DB-->>API: User row or none
  API->>API: Verify password hash and role
  alt Valid credentials
    API-->>FE: 200 JWT and role
    FE-->>U: Role-appropriate home
  else Invalid
    API-->>FE: 401 generic error
    FE-->>U: Show generic message
  end
```

### Due-date and check-in reminders

A scheduled sweep enqueues reminder jobs for goals due soon or with overdue check-ins; the worker always creates an in-app notification, then attempts a SendGrid email and logs any failure so nothing is silently lost.

- **Components:** backend_api, queue, worker, email, database
- **Modules:** reminders.scheduler, reminders.jobs, notifications.service, email.sendgrid_client
- **Key functions:** enqueue_due_reminders(), process_reminder(goal_id, user_id), create_notification(user_id, type, message), send_email(to, template, context)

```mermaid
sequenceDiagram
  participant SCH as Scheduler
  participant Q as Redis Queue
  participant W as Worker
  participant DB as PostgreSQL
  participant SG as SendGrid
  SCH->>DB: Find goals due soon or overdue check-ins
  SCH->>Q: Enqueue reminder jobs
  W->>Q: Pull job
  W->>DB: Create in-app notification
  W->>SG: Send reminder email
  alt Email sent
    SG-->>W: Accepted
  else Email fails or no credential
    W->>DB: Log email failure
  end
```

### Reporting-line change with cycle prevention

HR admin sets or reassigns an employee's manager; the service rejects assignments that would create a cycle, updates access so the previous manager loses visibility, and writes an audit entry.

- **Components:** frontend, backend_api, database
- **Modules:** employees.routes, reporting.service, audit.service
- **Key functions:** set_manager(employee_id, manager_id), would_create_cycle(employee_id, manager_id), record_audit(actor, entity, action, changes)

```mermaid
sequenceDiagram
  participant HR as HR Admin
  participant FE as Frontend
  participant API as Backend API
  participant DB as PostgreSQL
  HR->>FE: Assign manager to employee
  FE->>API: PUT /employees/{id}/manager
  API->>DB: Walk reporting chain for cycle
  alt Cycle detected
    API-->>FE: 400 cycle not allowed
  else No cycle
    API->>DB: Update manager_id
    API->>DB: Write audit log entry
    API-->>FE: 200 updated
  end
```

### Personal dashboard with cached aggregates

Employee opens their dashboard; the backend serves goal progress and due-date flags from the Redis cache, falling back to a PostgreSQL aggregate query and repopulating the cache on a miss.

- **Components:** frontend, backend_api, cache, database
- **Modules:** dashboard.routes, dashboard.service, cache.client
- **Key functions:** get_personal_dashboard(user_id), cache_get(key), cache_set(key, value, ttl), aggregate_goal_summary(user_id)

```mermaid
sequenceDiagram
  participant U as Employee
  participant FE as Frontend
  participant API as Backend API
  participant C as Redis Cache
  participant DB as PostgreSQL
  U->>FE: Open dashboard
  FE->>API: GET /dashboard/me
  API->>C: Get cached summary
  alt Cache hit
    C-->>API: Summary
  else Cache miss
    API->>DB: Aggregate goals and due dates
    DB-->>API: Summary
    API->>C: Store summary with TTL
  end
  API-->>FE: Dashboard data
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Web App | React 19 SPA served via S3 + CloudFront (single region) | Static build | CDN edge cache | dev |
| API Service | FastAPI 0.115 (Uvicorn) | Python 3.12 container on ECS Fargate | Horizontal, 1-3 tasks | dev |
| Reminder Worker | arq worker on FastAPI codebase | Python 3.12 container on ECS Fargate | 1 task + scheduled sweep | dev |
| PostgreSQL | Amazon RDS for PostgreSQL 16 | Managed, encryption at rest, single region | Single instance + automated backups | dev |
| Redis | Amazon ElastiCache for Redis 7 (cache + queue) | Managed, single region | Single node | dev |
| SendGrid | SendGrid transactional email (SaaS) | External API | Managed | dev |

| Source | Target | Protocol |
|---|---|---|
| Web App | API Service | HTTPS |
| API Service | PostgreSQL | TLS/PostgreSQL |
| API Service | Redis | TLS/Redis |
| Reminder Worker | Redis | TLS/Redis |
| Reminder Worker | PostgreSQL | TLS/PostgreSQL |
| Reminder Worker | SendGrid | HTTPS |

```mermaid
graph LR
  n_Web_App["Web App<br/>React 19 SPA served via S3 + CloudFront (single region)"]
  n_API_Service["API Service<br/>FastAPI 0.115 (Uvicorn)"]
  n_Reminder_Worker["Reminder Worker<br/>arq worker on FastAPI codebase"]
  n_PostgreSQL["PostgreSQL<br/>Amazon RDS for PostgreSQL 16"]
  n_Redis["Redis<br/>Amazon ElastiCache for Redis 7 (cache + queue)"]
  n_SendGrid["SendGrid<br/>SendGrid transactional email (SaaS)"]
  n_Web_App -->|"HTTPS"| n_API_Service
  n_API_Service -->|"TLS/PostgreSQL"| n_PostgreSQL
  n_API_Service -->|"TLS/Redis"| n_Redis
  n_Reminder_Worker -->|"TLS/Redis"| n_Redis
  n_Reminder_Worker -->|"TLS/PostgreSQL"| n_PostgreSQL
  n_Reminder_Worker -->|"HTTPS"| n_SendGrid
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | React 19 | [ADR-0001](adr/frontend.md) |
| Backend | FastAPI 0.115 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->

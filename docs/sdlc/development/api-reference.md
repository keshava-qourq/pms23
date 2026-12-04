# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| GET | /analytics | analytics | `backend/app/routers/analytics.py:12` | — |
| GET | /audit-log | list_audit_log | `backend/app/routers/audit.py:21` | — |
| POST | /auth/login | login | `backend/app/routers/auth.py:48` | — |
| POST | /auth/logout | logout | `backend/app/routers/auth.py:66` | — |
| POST | /auth/password-reset/confirm | confirm_password_reset | `backend/app/routers/auth.py:84` | — |
| POST | /auth/password-reset/request | request_password_reset | `backend/app/routers/auth.py:75` | — |
| GET | /dashboard/me | personal_dashboard | `backend/app/routers/dashboard.py:25` | — |
| GET | /dashboard/team | team_dashboard | `backend/app/routers/dashboard.py:52` | — |
| POST | /employees | create_employee | `backend/app/routers/employees.py:34` | — |
| PUT | /employees/{id} | update_employee | `backend/app/routers/employees.py:72` | — |
| POST | /employees/{id}/deactivate | deactivate_employee | `backend/app/routers/employees.py:103` | — |
| GET | /employees/{id}/export | export_employee | `backend/app/routers/employees.py:183` | — |
| PUT | /employees/{id}/manager | set_manager | `backend/app/routers/employees.py:126` | — |
| DELETE | /employees/{id}/personal-data | delete_personal_data | `backend/app/routers/employees.py:229` | — |
| GET | /employees/{id}/reports | list_direct_reports | `backend/app/routers/employees.py:161` | — |
| GET | /goals | list_goals | `backend/app/routers/goals.py:92` | — |
| POST | /goals | create_goal | `backend/app/routers/goals.py:50` | — |
| PUT | /goals/{id} | update_goal | `backend/app/routers/goals.py:108` | — |
| GET | /goals/{id}/check-ins | list_check_ins | `backend/app/routers/goals.py:179` | — |
| POST | /goals/{id}/check-ins | add_check_in | `backend/app/routers/goals.py:159` | — |
| PATCH | /goals/{id}/progress | update_goal_progress | `backend/app/routers/goals.py:137` | — |
| GET | /health | health | `backend/app/main.py:59` | Liveness probe, and the only route here that is not a stub. |
| GET | /notifications | list_notifications | `backend/app/routers/notifications.py:22` | — |
| PATCH | /notifications/{id}/read | mark_notification_read | `backend/app/routers/notifications.py:50` | — |
| GET | /objectives | list_objectives | `backend/app/routers/objectives.py:10` | — |
| POST | /praise | send_praise | `backend/app/routers/praise.py:14` | — |
| GET | /praise/received | received_praise | `backend/app/routers/praise.py:45` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Code only:**

- GET /employees/{id}/reports
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `72f7aab`
<!-- sdlc:auto:end source -->

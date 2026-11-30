# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-STACK-001 · approved · source: requirements:technology_stack

Product owner approved a fixed technology stack for PMS23; the design must use exactly these, no substitutions.

- Backend: FastAPI 0.115 -- chosen to express RBAC, configurable review cycles, cascading goals and an audit trail clearly and quickly, with built-in request validation for forms/permission checks.
- Cloud: AWS -- single-jurisdiction hosting with managed PostgreSQL, backups, access controls and data-residency for sensitive internal HR data.
- Database: PostgreSQL 16 -- enforces the highly relational model (employees, reporting lines, cascaded goals, review cycles, ratings, feedback) and supports reliable aggregate queries for dashboards plus row-level auditability.
- Frontend: React 19 -- builds four interaction-heavy surfaces (goal trackers, multi-step review forms, feedback threads, analytics dashboards); widest developer pool for a tight deadline.
Requirements version 2, status approved.

### REQ-SERVICES-001 · approved · source: requirements:services

Three runtime services were approved: SendGrid for transactional email, and Redis used both as a background job queue and as a dashboard cache.

- Email: SendGrid (SaaS, env SENDGRID_API_KEY) -- drives deadline reminders, goal check-in and feedback-request emails with reliable deliverability for an internal audience.
- Queue: Redis as a queue (container redis:7-alpine) -- runs time-based/batched reminder and notification jobs as background work rather than blocking requests.
- Cache: Redis (container redis:7-alpine) -- caches executive/HR analytics aggregates so dashboards stay fast during the appraisal period.
Required API keys/env vars: REDIS_URL, SENDGRID_API_KEY (placeholders only, no literal values provided).

### REQ-SCOPE-001 · approved · source: requirements:scope

Delivery scope is 'lightweight'; the first release explicitly excludes native mobile, payroll/compensation, learning/training management, recruitment/ATS and HRIS/SSO directory integration.

Out of scope -- do not design or build: native mobile apps (iOS/Android); payroll/compensation processing; learning/training management; recruitment/ATS; HRIS or SSO directory integration in the first release.
In-scope capabilities are documented as individual feature-group requirements (see REQ-FEAT-001 to REQ-FEAT-006).

### REQ-FEAT-001 · approved · source: requirements:capability:goal_creation

In-scope capability: goal creation using a SMART/OKR structure.

Capability in scope: 'Goal creation with SMART/OKR structure.'

### REQ-FEAT-002 · approved · source: requirements:capability:progress_tracking

In-scope capability: tracking goal progress either by percentage or by status.

Capability in scope: 'Goal progress tracking by percentage or status.'

### REQ-FEAT-003 · approved · source: requirements:capability:due_dates_checkins

In-scope capability: goals carry due dates and periodic check-ins.

Capability in scope: 'Goal due dates and periodic check-ins.'

### REQ-FEAT-004 · approved · source: requirements:capability:personal_dashboard

In-scope capability: a personal dashboard showing an employee's own goals.

Capability in scope: 'Personal dashboard of an employee's own goals.'

### REQ-FEAT-005 · approved · source: requirements:capability:employee_records

In-scope capability: HR manually enters employee records and reporting lines (no HRIS/SSO sync in this release).

Capability in scope: 'Manual employee records and reporting-line entry by HR.'

### REQ-FEAT-006 · approved · source: requirements:capability:praise

In-scope capability: lightweight praise and recognition notes between colleagues.

Capability in scope: 'Praise and recognition notes.'
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v2  
**Delivery scope:** lightweight  
**Approved:** 2026-11-06

**Capabilities in scope:** Goal creation with SMART/OKR structure, Goal progress tracking by percentage or status, Goal due dates and periodic check-ins, Personal dashboard of an employee's own goals, Manual employee records and reporting-line entry by HR, Praise and recognition notes

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | FastAPI | The heart of this system is business rules, not heavy computation: role-based access to sensitive HR data (employees see only their own and their reports'), configurable review cycles, cascading goals, and an audit trail. FastAPI lets a small team express these rules and APIs clearly and quickly, with built-in request validation that helps enforce the configurable forms and permission checks you need before the cycle opens. |
| cloud | AWS | This is an internal tool holding sensitive HR data for one organisation, so you need dependable hosting, backups, access controls and data-residency options in a single jurisdiction. AWS covers all of that with managed PostgreSQL and standard web hosting, and its breadth means you won't hit a wall as usage grows across the appraisal cycle. |
| database | PostgreSQL | Your data is highly relational — employees, reporting lines, goals cascaded from objectives, review cycles, forms, ratings and feedback all reference each other — and the analytics dashboards need reliable aggregate queries across the org. PostgreSQL enforces these relationships, handles the reporting queries well at your scale, and gives you the row-level control and auditability expected of sensitive HR data. |
| frontend | React | Your product is a responsive web app with four distinct, interaction-heavy surfaces — goal trackers with progress bars and cascading, multi-step review forms with configurable fields and rating scales, feedback threads, and analytics dashboards for executives. React handles this kind of stateful, form-driven UI well and makes the dashboards and configurable review forms practical to build quickly before your appraisal cycle. It also gives you the widest pool of developers, which matters for a tight deadline. |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Access, Authentication & Role-Based Access Control

Foundation for the internal performance management tool: email/password login and four-role access control (employee, manager, HR admin, executive). This underpins every other capability so that sensitive HR data is only visible to authorised people. ASSUMPTION: four roles (employee, manager, HR admin, executive/leadership read-only analytics) are assumed from the confirmed understanding, not independently verified. ASSUMPTION: email/password authentication only — no SSO or HRIS directory sync in the first release. ASSUMPTION: no payment, billing or subscription functionality exists, as this is an internal single-organisation tool; that capability makes no sense here and is intentionally absent.

### US-001: Email/password login

**Priority:** critical

> As a registered user (employee, manager, HR admin or executive), I want to log in with my email address and password, so that I can access the performance management tool securely.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | I am an active user with a valid email and password | I submit correct credentials on the login page | I am authenticated and taken to my role-appropriate home screen |
| AC-002 | I am on the login page | I submit an incorrect password or an unknown email | I am denied access and shown a generic error message that does not reveal which field was wrong |
| AC-003 | I am logged in | I choose to log out | my session is ended and I must log in again to continue |

### US-002: Role-based access to sensitive HR data

**Priority:** critical

> As a security-conscious organisation, I want each user to see only the data permitted for their role, so that sensitive performance data is protected from unauthorised access.

| ID | Given | When | Then |
|---|---|---|---|
| AC-004 | I am logged in as an employee | I try to open another employee's goals or praise detail that is not mine | access is denied |
| AC-005 | I am logged in as a manager | I view goals data | I can see my own records and those of my direct reports, but not employees outside my reporting line |
| AC-006 | I am logged in as an executive/leadership user | I access the application | I have read-only access to analytics-level views and cannot edit individual employee records or goals |
| AC-007 | I am logged in as an HR admin | I access employee and org data | I can view and manage records across the organisation |

### US-003: Password reset

**Priority:** medium

> As a user who has forgotten my password, I want to reset my password via my email address, so that I can regain access without contacting IT.

| ID | Given | When | Then |
|---|---|---|---|
| AC-008 | I am on the login page and have forgotten my password | I request a reset for my registered email | a time-limited reset link is sent to that email address |
| AC-009 | I have received a valid, unexpired reset link | I set a new password meeting the password rules | my password is updated and I can log in with it |
| AC-010 | I have a reset link that has expired or already been used | I open it | it is rejected and I am prompted to request a new one |

### US-017: Remove role-permission description text from sign-in form

**Priority:** low

> As a user visiting the login page, I want the sign-in form to no longer show the role-permission description paragraph, so that the sign-in screen is cleaner and free of that explanatory text.

| ID | Given | When | Then |
|---|---|---|---|
| AC-044 | I am on the login page | the page renders | the paragraph with class "description" containing the text "PMS23 shows only what your role permits..." is not present anywhere on the sign-in form |
| AC-045 | I am on the login page after the text is removed | I view the form | all other sign-in elements (email field, password field, submit button, forgot-password link) remain unchanged in behaviour and position |

## EPIC-002: Employee Records & Reporting-Line Management

HR admins manually create and maintain employee accounts and the organisation's reporting structure inside the app, since there is no HRIS or SSO sync in the first release. Includes basic data-protection handling of these records. ASSUMPTION: performance/employee data is treated as sensitive HR data; a single jurisdiction with GDPR-style practices (access control, retention, export/delete on request) and an audit trail is assumed because the region was not specified.

### US-004: HR creates and maintains employee records

**Priority:** critical

> As a HR admin, I want to create and edit employee records manually, so that the organisation's people are represented in the system without an HRIS integration.

| ID | Given | When | Then |
|---|---|---|---|
| AC-011 | I am an HR admin | I create an employee record with name, email and role | the record is saved and the employee can be assigned goals and a reporting line |
| AC-012 | an employee record exists | I edit its details (e.g. name, email, role) and save | the updated details are stored and reflected across the application |
| AC-013 | an employee has left the organisation | I deactivate their record | they can no longer log in but their historical goals and praise remain for reporting |

### US-005: Define and maintain reporting lines

**Priority:** critical

> As a HR admin, I want to assign each employee a manager and build the org/reporting structure, so that managers see the right reports and access control works correctly.

| ID | Given | When | Then |
|---|---|---|---|
| AC-014 | two employee records exist | I set one employee's manager to another | the first appears as a direct report of the second |
| AC-015 | an employee already has a manager | I reassign them to a different manager | the reporting line updates and the previous manager loses access to that employee's data |
| AC-016 | I attempt to set a reporting line | the assignment would create a cycle (e.g. A reports to B and B reports to A) | the system prevents the change and shows an error |

### US-006: Data protection: export, delete and audit trail

**Priority:** medium

> As a HR admin responsible for data protection, I want to export or delete an individual's personal data and see an audit trail of record changes, so that the organisation can honour data-protection obligations.

| ID | Given | When | Then |
|---|---|---|---|
| AC-017 | an employee record exists | I request an export of that person's data | the system produces a file containing their personal and performance data |
| AC-018 | a valid data-deletion request is approved | I delete an employee's personal data | their identifying data is removed or anonymised and the action is recorded in the audit trail |
| AC-019 | changes are made to employee records or reporting lines | I view the audit trail | I can see who changed what and when. ASSUMPTION: GDPR-style retention/export/delete is assumed as region was unspecified. |

## EPIC-003: Goal Setting (SMART/OKR)

Employees and managers create goals with a SMART/OKR-style structure, optionally cascaded from company or manager objectives. ASSUMPTION: a SMART/OKR-style goal structure (specific, measurable, with a target and timeframe) is assumed from the confirmed understanding. Cascading from higher-level objectives is optional, not mandatory.

### US-007: Create a goal with SMART/OKR structure

**Priority:** critical

> As a employee, I want to create a goal with a clear title, description, measurable target and timeframe, so that my objectives are well defined and trackable.

| ID | Given | When | Then |
|---|---|---|---|
| AC-020 | I am logged in as an employee | I create a goal with a title, description, measurable target/metric and a due date | the goal is saved and linked to me |
| AC-021 | I am creating a goal | I omit a required field such as title or due date | the goal is not saved and I am prompted to complete the missing field |
| AC-022 | I have created a goal | I edit its title, description, target or due date | the changes are saved |

### US-008: Manager sets goals for direct reports

**Priority:** high

> As a manager, I want to create or assign goals for my direct reports, so that team objectives are aligned and visible.

| ID | Given | When | Then |
|---|---|---|---|
| AC-023 | I am a manager with direct reports | I create a goal and assign it to one of my reports | the goal appears on that report's goal list attributed to them |
| AC-024 | I am a manager | I attempt to assign a goal to an employee who is not my direct report | the action is not permitted |

### US-009: Optionally cascade a goal from a higher-level objective

**Priority:** medium

> As a employee or manager, I want to optionally link my goal to a manager or company objective, so that individual goals show how they contribute to broader objectives.

| ID | Given | When | Then |
|---|---|---|---|
| AC-025 | a higher-level (manager or company) objective exists | I create or edit a goal and link it to that objective | the goal shows its parent objective |
| AC-026 | I am creating a goal | I choose not to link it to any parent objective | the goal is still saved as a valid standalone goal |

## EPIC-004: Goal Progress Tracking, Due Dates & Check-ins

Goals are kept up to date through percentage or status progress, due dates, and periodic check-ins, with reminders so updates actually happen. ASSUMPTION: progress may be expressed as a percentage or a status value; periodic check-in cadence is assumed and configurable per goal. ASSUMPTION: email reminders require an email-sending service and credential (e.g. SendGrid/SMTP API key) to be provisioned; in-app notifications are also provided.

### US-010: Update goal progress by percentage or status

**Priority:** high

> As a goal owner, I want to update my goal's progress as a percentage or a status, so that my progress is current and visible.

| ID | Given | When | Then |
|---|---|---|---|
| AC-027 | I own a goal that uses percentage progress | I set its completion to a value between 0 and 100 | the new percentage is saved and displayed |
| AC-028 | I own a goal that uses status progress | I change its status (e.g. Not started, In progress, Completed, Blocked) | the new status is saved and displayed |
| AC-029 | I set a goal's progress to 100% or Completed | I save it | the goal is marked complete and its completion date is recorded |

### US-011: Record periodic check-ins on a goal

**Priority:** medium

> As a goal owner, I want to add dated check-in notes against a goal, so that there is an ongoing record of progress and blockers.

| ID | Given | When | Then |
|---|---|---|---|
| AC-030 | I own a goal | I add a check-in note | the note is saved with its date and author and shown in the goal's check-in history |
| AC-031 | a goal has multiple check-ins | I view the goal | I see the check-ins in chronological order |

### US-012: Due-date and check-in reminders

**Priority:** medium

> As a goal owner, I want to be reminded by email and in-app notification of upcoming due dates and overdue check-ins, so that I keep my goals up to date.

| ID | Given | When | Then |
|---|---|---|---|
| AC-032 | a goal's due date is approaching or a check-in is overdue | the reminder schedule runs | I receive an email and an in-app notification prompting me to update the goal |
| AC-033 | the email-sending service credential is not configured | a reminder is due | the in-app notification is still created and the email failure is logged. ASSUMPTION: an email service (e.g. SendGrid/SMTP) credential must be provisioned for emails to send. |
| AC-034 | I have an unread in-app notification | I open my notifications | I can see and dismiss it |

## EPIC-005: Personal Goal Dashboard

Each employee has a personal dashboard summarising their own goals, progress and upcoming due dates; managers can view the goals of their direct reports consistent with role-based access.

### US-013: Employee views personal goal dashboard

**Priority:** high

> As a employee, I want a dashboard of my own goals with their progress and due dates, so that I can see at a glance where I stand.

| ID | Given | When | Then |
|---|---|---|---|
| AC-035 | I am logged in as an employee with goals | I open my dashboard | I see my goals with their progress (percentage or status) and due dates |
| AC-036 | I have goals that are overdue or due soon | I view my dashboard | those goals are highlighted or clearly flagged |
| AC-037 | I have no goals | I open my dashboard | I see an empty state inviting me to create a goal |

### US-014: Manager views direct reports' goals

**Priority:** medium

> As a manager, I want to view the goals and progress of my direct reports, so that I can support and track my team.

| ID | Given | When | Then |
|---|---|---|---|
| AC-038 | I am a manager with direct reports who have goals | I open my team view | I see each direct report's goals and their progress |
| AC-039 | I am a manager | I attempt to view goals of an employee outside my reporting line | access is denied |

## EPIC-006: Praise & Recognition

Lightweight continuous feedback: employees and managers can give praise/recognition notes to colleagues, visible to the recipient. (Peer/360 feedback, 1:1 notes and structured reviews are out of scope for this MVP.)

### US-015: Give a praise/recognition note

**Priority:** medium

> As a employee or manager, I want to send a praise note to a colleague, so that good work is recognised.

| ID | Given | When | Then |
|---|---|---|---|
| AC-040 | I am logged in | I create a praise note naming a recipient and a message | the praise is saved and the recipient is notified in-app |
| AC-041 | I am writing a praise note | I leave the recipient or message empty | the praise is not saved and I am prompted to complete it |

### US-016: View praise received

**Priority:** low

> As a employee, I want to see the praise I have received, so that I feel recognised and can reference it later.

| ID | Given | When | Then |
|---|---|---|---|
| AC-042 | I have received praise notes | I open my praise/recognition view | I see each note with its message and sender, most recent first |
| AC-043 | I have received no praise | I open my praise view | I see an empty state |
<!-- sdlc:auto:end epics -->

# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### PLAN-EPIC-001 · approved · source: planning:EPIC-001

Access, Authentication & Role-Based Access Control: foundation email/password login and four-role access control, underpinning all other capabilities.

Assumptions noted: four roles (employee, manager, HR admin, executive read-only); email/password auth only, no SSO/HRIS sync in the first release; no payment/billing functionality (not applicable to an internal tool).

**Related:** US-001, US-002, US-003, US-017

### PLAN-EPIC-002 · approved · source: planning:EPIC-002

Employee Records & Reporting-Line Management: HR admins manually create/maintain employee accounts and the reporting structure, with basic data-protection handling, since there is no HRIS/SSO sync.

Assumption noted: performance/employee data treated as sensitive HR data; single jurisdiction with GDPR-style practices (access control, retention, export/delete on request) and an audit trail assumed because region was unspecified.

**Related:** US-004, US-005, US-006

### PLAN-EPIC-003 · approved · source: planning:EPIC-003

Goal Setting (SMART/OKR): employees and managers create goals in a SMART/OKR-style structure, optionally cascaded from higher-level objectives.

Assumption noted: SMART/OKR-style structure (specific, measurable, with a target and timeframe) assumed; cascading from higher-level objectives is optional, not mandatory.

**Related:** US-007, US-008, US-009

### PLAN-EPIC-004 · approved · source: planning:EPIC-004

Goal Progress Tracking, Due Dates & Check-ins: goals stay current via percentage/status progress, due dates and periodic check-ins, with reminders.

Assumptions noted: progress may be percentage or status; check-in cadence is assumed and configurable per goal; email reminders require an email-sending service/credential to be provisioned, with in-app notifications also provided.

**Related:** US-010, US-011, US-012

### PLAN-EPIC-005 · approved · source: planning:EPIC-005

Personal Goal Dashboard: each employee gets a dashboard of their own goals/progress/due dates; managers can view direct reports' goals per RBAC.

No additional assumptions stated beyond role-based access already defined in EPIC-001.

**Related:** US-013, US-014

### PLAN-EPIC-006 · approved · source: planning:EPIC-006

Praise & Recognition: lightweight continuous feedback via praise/recognition notes visible to the recipient.

Explicitly out of scope for this MVP: peer/360 feedback, 1:1 notes and structured reviews.

**Related:** US-015, US-016

### PLAN-SPRINT-1 · draft · source: planning:plan:Sprint 1

Sprint 1 goal: stand up login/session foundation and manual employee/reporting-line records. Capacity 20.

Plan status: preview, version 0 (not yet approved). Items delivered this sprint per development phase: US-001, US-004, US-005 (see DEV-US-001, DEV-US-004, DEV-US-005).

**Related:** US-001, US-004, US-005

### PLAN-SPRINT-2 · draft · source: planning:plan:Sprint 2

Sprint 2 goal: role-based access control, password reset, sign-in cleanup, and praise notes. Capacity 20.

Plan status: preview, version 0 (not yet approved). Items delivered this sprint per development phase: US-002, US-017, US-003, US-015, US-016.

**Related:** US-002, US-017, US-003, US-015, US-016

### PLAN-SPRINT-3 · draft · source: planning:plan:Sprint 3

Sprint 3 goal: goal creation, cascading, manager assignment, and HR data-protection tooling. Capacity 20.

Plan status: preview, version 0 (not yet approved). Items delivered this sprint per development phase: US-006, US-007, US-008, US-009.

**Related:** US-006, US-007, US-008, US-009

### PLAN-SPRINT-4 · draft · source: planning:plan:Sprint 4

Sprint 4 goal: goal check-in history. Capacity 20.

Plan status: preview, version 0 (not yet approved). Development phase shows mixed outcomes this sprint: US-010 planned, US-011 skipped, US-013 planned, and an additional unplanned item US-FIX-1 (fix scaffold's failing checks) failed -- see DEV-US-010, DEV-US-011, DEV-US-013, DEV-US-FIX-1.

**Related:** US-010, US-011, US-013

### PLAN-SPRINT-5 · draft · source: planning:plan:Sprint 5

Sprint 5 goal: reminders/notifications and manager team view. Capacity 20.

Plan status: preview, version 0 (not yet approved). Items delivered this sprint per development phase: US-012, US-014.

**Related:** US-012, US-014

### PLAN-SPRINT-6 · draft · source: planning:plan:Sprint 6

Sprint 6 has no goal defined yet. Capacity 20.

Plan status: preview, version 0 (not yet approved). No goal or items specified for this sprint in the input.
<!-- sdlc:auto:end narrative -->

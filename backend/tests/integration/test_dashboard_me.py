"""Personal goal dashboard integration tests (US-013.3): GET /dashboard/me.

AC-035 an employee's dashboard lists their own goals with progress (percent
or status) and due dates. AC-036 goals that are overdue or due soon are
flagged distinctly from goals that are not close to their due date. AC-037
an employee with no goals sees an empty goals list and an indicator inviting
them to create one.

This story gives no confirmed response envelope for GET /dashboard/me (no
endpoint of this shape appears yet in the readable API spec or in any
sibling dashboard test), so the body is read here as `{"goals": [...]}` of
per-goal progress/due_date/overdue/due_soon fields, and the empty state as
an empty `goals` list plus an `is_empty` indicator, following the shape
`GET /dashboard/team` already uses for its own aggregate envelope
(`{"reports": [...]}`, see backend/tests/integration/test_dashboard_team.py).
"""

import datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import models
from app.security import hash_password

PASSWORD = "correct horse battery staple"


def _create_user(
    db_session: Session, *, email: str, name: str = "Test User", role: str = "employee"
) -> models.User:
    user = models.User(
        email=email,
        name=name,
        password_hash=hash_password(PASSWORD),
        role=role,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _login(client: TestClient, email: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["access_token"]
    return body["access_token"]


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _make_goal(
    db_session: Session,
    *,
    owner: models.User,
    title: str,
    due_date: datetime.date,
    progress_type: str = "percent",
    progress_percent: int | None = None,
    status: str = "In progress",
) -> models.Goal:
    goal = models.Goal(
        owner_id=owner.id,
        created_by=owner.id,
        title=title,
        target_metric="Progress toward completion",
        progress_type=progress_type,
        progress_percent=progress_percent,
        status=status,
        due_date=due_date,
    )
    db_session.add(goal)
    db_session.commit()
    db_session.refresh(goal)
    return goal


# ============================================================================
# TC-015 / AC-035: dashboard returns goals with progress and due dates
# ============================================================================


def test_tc015_dashboard_returns_goals_with_progress_and_due_dates(
    client: TestClient, db_session: Session
) -> None:
    maria = _create_user(db_session, email="maria@example.com", name="Maria")
    _make_goal(
        db_session,
        owner=maria,
        title="Improve sales pipeline",
        due_date=datetime.date(2026, 12, 20),
        progress_type="percent",
        progress_percent=40,
    )
    _make_goal(
        db_session,
        owner=maria,
        title="Complete certification",
        due_date=datetime.date(2027, 1, 15),
        progress_type="status",
        status="In Progress",
    )
    token = _login(client, "maria@example.com")

    response = client.get("/dashboard/me", headers=_headers(token))

    assert response.status_code == 200, response.text
    goals_by_title = {g["title"]: g for g in response.json()["goals"]}
    assert set(goals_by_title) == {"Improve sales pipeline", "Complete certification"}

    pipeline = goals_by_title["Improve sales pipeline"]
    assert pipeline["progress_percent"] == 40
    assert pipeline["due_date"] == "2026-12-20"

    certification = goals_by_title["Complete certification"]
    assert certification["status"] == "In Progress"
    assert certification["due_date"] == "2027-01-15"


# ============================================================================
# TC-017 / AC-036: overdue and due-soon goals are flagged distinctly
# ============================================================================


def test_tc017_dashboard_flags_overdue_and_due_soon_goals(
    client: TestClient, db_session: Session
) -> None:
    noah = _create_user(db_session, email="noah@example.com", name="Noah")
    _make_goal(
        db_session,
        owner=noah,
        title="Finish report",
        due_date=datetime.date(2026, 11, 30),
        progress_type="percent",
        progress_percent=50,
    )
    _make_goal(
        db_session,
        owner=noah,
        title="Draft budget",
        due_date=datetime.date(2026, 12, 6),
        progress_type="percent",
        progress_percent=20,
    )
    _make_goal(
        db_session,
        owner=noah,
        title="Long term plan",
        due_date=datetime.date(2027, 6, 1),
        progress_type="percent",
        progress_percent=10,
    )
    token = _login(client, "noah@example.com")

    response = client.get("/dashboard/me", headers=_headers(token))

    assert response.status_code == 200, response.text
    goals_by_title = {g["title"]: g for g in response.json()["goals"]}

    finish_report = goals_by_title["Finish report"]
    assert finish_report["overdue"] is True
    assert finish_report["due_soon"] is False

    draft_budget = goals_by_title["Draft budget"]
    assert draft_budget["due_soon"] is True
    assert draft_budget["overdue"] is False

    long_term_plan = goals_by_title["Long term plan"]
    assert long_term_plan["overdue"] is False
    assert long_term_plan["due_soon"] is False


# ============================================================================
# TC-019 / AC-037: empty goal list for an employee with no goals
# ============================================================================


def test_tc019_dashboard_returns_empty_goal_list_for_employee_with_no_goals(
    client: TestClient, db_session: Session
) -> None:
    _create_user(db_session, email="priya@example.com", name="Priya")
    token = _login(client, "priya@example.com")

    response = client.get("/dashboard/me", headers=_headers(token))

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["goals"] == []
    assert body["is_empty"] is True

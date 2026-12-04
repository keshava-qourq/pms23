"""Goal progress update integration tests (US-010.3): PATCH /goals/{id}/progress.

AC-027 a goal owner sets percentage progress (0-100) and the new value is
saved and displayed; an out-of-range value is rejected and a non-owner's
attempt is rejected, in both cases leaving the goal unchanged. AC-028 a goal
owner sets status progress to a recognised value and it is saved and
displayed; an unrecognised value is rejected and a non-owner's attempt is
rejected, in both cases leaving the goal unchanged. AC-029 reaching 100% or
setting status to Completed marks the goal complete and records its
completion date.
"""

import datetime
import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import models
from app.security import hash_password

PASSWORD = "correct horse battery staple"

TODAY = "2026-12-04"


def _create_user(
    db_session: Session,
    *,
    email: str,
    name: str = "Test User",
    manager_id: uuid.UUID | None = None,
) -> models.User:
    user = models.User(
        email=email,
        name=name,
        password_hash=hash_password(PASSWORD),
        role="employee",
        is_active=True,
        manager_id=manager_id,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _login(client: TestClient, email: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _make_goal(
    db_session: Session,
    *,
    owner: models.User,
    title: str,
    progress_type: str,
    status: str = "In progress",
    progress_percent: int | None = None,
    due_date: datetime.date = datetime.date(2026, 12, 31),
) -> models.Goal:
    goal = models.Goal(
        owner_id=owner.id,
        created_by=owner.id,
        title=title,
        target_metric="done",
        progress_type=progress_type,
        status=status,
        progress_percent=progress_percent,
        due_date=due_date,
    )
    db_session.add(goal)
    db_session.commit()
    db_session.refresh(goal)
    return goal


def _goal_from_list(client: TestClient, token: str, title: str) -> dict:
    response = client.get("/goals", headers=_headers(token))
    assert response.status_code == 200, response.text
    matches = [g for g in response.json() if g["title"] == title]
    assert len(matches) == 1
    return matches[0]


# ============================================================================
# TC-021 / AC-027: update percentage progress to a valid value
# ============================================================================


def test_tc021_update_percentage_progress_to_a_valid_value(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Increase sales by 20%",
        progress_type="percent",
        progress_percent=30,
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"progress_percent": 65},
    )

    assert response.status_code == 200, response.text
    assert response.json()["progress_percent"] == 65

    listed = _goal_from_list(client, token, "Increase sales by 20%")
    assert listed["progress_percent"] == 65
    assert listed["completed_at"] is None


# ============================================================================
# TC-022 / AC-027: reject a percentage update outside 0-100
# ============================================================================


def test_tc022_reject_percentage_update_outside_0_100_range(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Increase sales by 20%",
        progress_type="percent",
        progress_percent=30,
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"progress_percent": 120},
    )

    assert response.status_code == 422, response.text

    listed = _goal_from_list(client, token, "Increase sales by 20%")
    assert listed["progress_percent"] == 30


# ============================================================================
# TC-024 / AC-027: reject a percentage update from a non-owner
# ============================================================================


def test_tc024_reject_percentage_update_from_a_non_owner(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    _create_user(db_session, email="bob@example.com", name="Bob")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Increase sales by 20%",
        progress_type="percent",
        progress_percent=30,
    )
    bob_token = _login(client, "bob@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(bob_token),
        json={"progress_percent": 65},
    )

    assert response.status_code == 403, response.text

    alice_token = _login(client, "alice@example.com")
    listed = _goal_from_list(client, alice_token, "Increase sales by 20%")
    assert listed["progress_percent"] == 30


# ============================================================================
# TC-025 / AC-028: update status progress to a valid value
# ============================================================================


def test_tc025_update_status_progress_to_a_valid_value(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Complete onboarding",
        progress_type="status",
        status="Not started",
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"status": "In progress"},
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "In progress"

    listed = _goal_from_list(client, token, "Complete onboarding")
    assert listed["status"] == "In progress"
    assert listed["completed_at"] is None


# ============================================================================
# TC-026 / AC-028: reject an unrecognised status value
# ============================================================================


def test_tc026_reject_an_unrecognised_status_value(client: TestClient, db_session: Session) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Complete onboarding",
        progress_type="status",
        status="Not started",
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"status": "Paused"},
    )

    assert response.status_code == 422, response.text

    listed = _goal_from_list(client, token, "Complete onboarding")
    assert listed["status"] == "Not started"


# ============================================================================
# TC-028 / AC-028: reject a status update from a non-owner
# ============================================================================


def test_tc028_reject_status_update_from_a_non_owner(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    _create_user(db_session, email="bob@example.com", name="Bob")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Complete onboarding",
        progress_type="status",
        status="Not started",
    )
    bob_token = _login(client, "bob@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(bob_token),
        json={"status": "In progress"},
    )

    assert response.status_code == 403, response.text

    alice_token = _login(client, "alice@example.com")
    listed = _goal_from_list(client, alice_token, "Complete onboarding")
    assert listed["status"] == "Not started"


# ============================================================================
# TC-029 / AC-029: reaching 100% marks a percentage goal complete
# ============================================================================


def test_tc029_reaching_100_percent_marks_a_percentage_goal_complete(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Finish certification",
        progress_type="percent",
        progress_percent=80,
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"progress_percent": 100},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["progress_percent"] == 100
    assert body["completed_at"] is not None
    assert body["completed_at"].startswith(TODAY)

    listed = _goal_from_list(client, token, "Finish certification")
    assert listed["progress_percent"] == 100
    assert listed["completed_at"] is not None
    assert listed["completed_at"].startswith(TODAY)


# ============================================================================
# TC-030 / AC-029: setting status to Completed marks a status goal complete
# ============================================================================


def test_tc030_setting_status_to_completed_marks_a_status_goal_complete(
    client: TestClient, db_session: Session
) -> None:
    alice = _create_user(db_session, email="alice@example.com", name="Alice")
    goal = _make_goal(
        db_session,
        owner=alice,
        title="Lead quarterly workshop",
        progress_type="status",
        status="In progress",
    )
    token = _login(client, "alice@example.com")

    response = client.patch(
        f"/goals/{goal.id}/progress",
        headers=_headers(token),
        json={"status": "Completed"},
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "Completed"
    assert body["completed_at"] is not None
    assert body["completed_at"].startswith(TODAY)

    listed = _goal_from_list(client, token, "Lead quarterly workshop")
    assert listed["status"] == "Completed"
    assert listed["completed_at"] is not None
    assert listed["completed_at"].startswith(TODAY)

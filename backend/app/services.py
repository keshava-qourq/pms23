"""The backing services this application is configured to reach.

Each entry maps a service to the environment variable that addresses it. The value
comes from docker-compose.yml through .env.example, so the health check reports
what the running deployment can actually reach.
"""

import os
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app import models
from app.cache import get_cached, set_cached

SERVICES = {
    "redis-queue": "REDIS_QUEUE_URL",
    "redis": "REDIS_URL",
}


def configured_services() -> dict[str, bool]:
    """Each service mapped to whether its connection variable is set."""
    return {name: bool(os.getenv(var)) for name, var in SERVICES.items()}


# ---- team dashboard (US-014) -----------------------------------------------

TEAM_DASHBOARD_CACHE_TTL_SECONDS = 60


def _team_dashboard_cache_key(employee_id: uuid.UUID) -> str:
    return f"dashboard:team:{employee_id}"


def team_dashboard_reports(db: Session, employee_id: uuid.UUID) -> list[dict[str, Any]]:
    """AC-038: each of `employee_id`'s direct reports with their goals and
    progress, read through a short-lived cache (NFR-009) so a manager
    opening their team view repeatedly does not re-walk the table every
    time; a cache miss or a disabled cache falls straight through to the
    database and still answers correctly."""
    cache_key = _team_dashboard_cache_key(employee_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    reports = (
        db.query(models.User)
        .filter(models.User.manager_id == employee_id)
        .order_by(models.User.name)
        .all()
    )
    result: list[dict[str, Any]] = []
    for report in reports:
        goals = (
            db.query(models.Goal)
            .filter(models.Goal.owner_id == report.id)
            .order_by(models.Goal.due_date)
            .all()
        )
        result.append(
            {
                "id": str(report.id),
                "name": report.name,
                "email": report.email,
                "goals": [
                    {
                        "id": str(goal.id),
                        "title": goal.title,
                        "progress_type": goal.progress_type,
                        "progress_percent": goal.progress_percent,
                        "status": goal.status,
                        "due_date": goal.due_date.isoformat(),
                    }
                    for goal in goals
                ],
            }
        )
    set_cached(cache_key, result, TEAM_DASHBOARD_CACHE_TTL_SECONDS)
    return result


# ---- personal dashboard (US-013) -------------------------------------------

PERSONAL_DASHBOARD_CACHE_TTL_SECONDS = 60
DUE_SOON_DAYS = 7


def _personal_dashboard_cache_key(employee_id: uuid.UUID) -> str:
    return f"dashboard:personal:{employee_id}"


def personal_dashboard_goals(db: Session, employee_id: uuid.UUID) -> list[dict[str, Any]]:
    """AC-035/AC-036: `employee_id`'s own goals with progress and due date,
    each flagged overdue (past its due date, not yet complete) or due soon
    (due within `DUE_SOON_DAYS` days, not yet complete), read through a
    short-lived cache (NFR-009) so repeatedly opening the dashboard does not
    re-walk the table every time."""
    cache_key = _personal_dashboard_cache_key(employee_id)
    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    goals = (
        db.query(models.Goal)
        .filter(models.Goal.owner_id == employee_id)
        .order_by(models.Goal.due_date)
        .all()
    )
    today = datetime.now(UTC).date()
    result: list[dict[str, Any]] = []
    for goal in goals:
        is_complete = goal.completed_at is not None
        is_overdue = not is_complete and goal.due_date < today
        is_due_soon = (
            not is_complete
            and not is_overdue
            and goal.due_date <= today + timedelta(days=DUE_SOON_DAYS)
        )
        result.append(
            {
                "id": str(goal.id),
                "title": goal.title,
                "progress_type": goal.progress_type,
                "progress_percent": goal.progress_percent,
                "status": goal.status,
                "due_date": goal.due_date.isoformat(),
                "is_overdue": is_overdue,
                "is_due_soon": is_due_soon,
            }
        )
    set_cached(cache_key, result, PERSONAL_DASHBOARD_CACHE_TTL_SECONDS)
    return result


# ---- goal progress (US-010) -------------------------------------------------

COMPLETED_STATUS = "Completed"


def apply_goal_progress_update(
    goal: models.Goal,
    *,
    progress_percent: int | None,
    status: str | None,
) -> models.Goal:
    """AC-027/AC-028: save a percentage or status update on `goal`. AC-029:
    reaching 100% (for a percentage goal) or Completed (for a status goal)
    marks the goal complete and records its completion date, once, the
    first time that threshold is reached."""
    if progress_percent is not None:
        goal.progress_percent = progress_percent
    if status is not None:
        goal.status = status

    reached_completion = goal.progress_percent == 100 or goal.status == COMPLETED_STATUS
    if reached_completion:
        if goal.completed_at is None:
            goal.completed_at = datetime.now(UTC)
    else:
        goal.completed_at = None

    return goal

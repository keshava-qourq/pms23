"""Goal progress update logic (US-010.1).

AC-027: a percentage update (0-100) is saved.
AC-028: a status update is saved.
AC-029: reaching 100% or Completed marks the goal complete and records a
completion date; moving away from that threshold afterwards clears it.
"""

import datetime

from app import models
from app.services import apply_goal_progress_update


def _percent_goal(*, progress_percent: int = 30, completed_at=None) -> models.Goal:
    return models.Goal(
        title="Increase sales by 20%",
        target_metric="20% increase",
        progress_type="percent",
        progress_percent=progress_percent,
        status="Not started",
        due_date=datetime.date(2026, 12, 31),
        completed_at=completed_at,
    )


def _status_goal(*, status: str = "Not started", completed_at=None) -> models.Goal:
    return models.Goal(
        title="Complete onboarding",
        target_metric="Onboarded",
        progress_type="status",
        status=status,
        due_date=datetime.date(2026, 12, 31),
        completed_at=completed_at,
    )


def test_ac027_saves_a_valid_percentage_update() -> None:
    goal = _percent_goal(progress_percent=30)

    apply_goal_progress_update(goal, progress_percent=65, status=None)

    assert goal.progress_percent == 65
    assert goal.completed_at is None


def test_ac028_saves_a_valid_status_update() -> None:
    goal = _status_goal(status="Not started")

    apply_goal_progress_update(goal, progress_percent=None, status="In progress")

    assert goal.status == "In progress"
    assert goal.completed_at is None


def test_ac029_reaching_100_percent_marks_complete_with_completion_date() -> None:
    goal = _percent_goal(progress_percent=80)

    apply_goal_progress_update(goal, progress_percent=100, status=None)

    assert goal.progress_percent == 100
    assert goal.completed_at is not None


def test_ac029_setting_status_to_completed_marks_complete_with_completion_date() -> None:
    goal = _status_goal(status="In progress")

    apply_goal_progress_update(goal, progress_percent=None, status="Completed")

    assert goal.status == "Completed"
    assert goal.completed_at is not None


def test_ac029_completion_date_is_not_rewritten_on_a_later_update() -> None:
    first_completed_at = datetime.datetime(2026, 11, 1, tzinfo=datetime.UTC)
    goal = _status_goal(status="Completed", completed_at=first_completed_at)

    apply_goal_progress_update(goal, progress_percent=None, status="Completed")

    assert goal.completed_at == first_completed_at


def test_ac029_moving_away_from_completion_clears_the_completion_date() -> None:
    completed_at = datetime.datetime(2026, 11, 1, tzinfo=datetime.UTC)
    goal = _status_goal(status="Completed", completed_at=completed_at)

    apply_goal_progress_update(goal, progress_percent=None, status="In progress")

    assert goal.status == "In progress"
    assert goal.completed_at is None

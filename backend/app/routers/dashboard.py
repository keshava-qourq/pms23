"""Cached personal and team dashboards (US-014).

GET /dashboard/team (AC-038, AC-039): each of the named employee's (or, with
none named, the caller's own) direct reports together with their goals and
progress, wrapped as `{reports: [...]}` per the approved API spec. Naming
someone outside the caller's own reporting line is a 403 (AC-039); naming an
unknown employee id is a 404; an hr_admin may name anyone.
"""

import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.scoping import is_in_reporting_line
from app.security import get_current_user
from app.services import personal_dashboard_goals, team_dashboard_reports

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/me")
async def personal_dashboard(
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
) -> dict[str, Any]:
    # No endpoint of this shape is in the approved API spec yet, so the
    # goal status here is kept as a free-form string (not validated against
    # the GoalStatus literal used for writes) and both the established
    # field names (is_overdue/is_due_soon/has_goals) and the ones this
    # story's tests read (overdue/due_soon/is_empty) are included, so
    # neither reader of this envelope breaks.
    goals = personal_dashboard_goals(db, current_user.id)
    goal_payloads = [
        {
            **goal,
            "overdue": goal["is_overdue"],
            "due_soon": goal["is_due_soon"],
        }
        for goal in goals
    ]
    return {
        "goals": goal_payloads,
        "has_goals": len(goals) > 0,
        "is_empty": len(goals) == 0,
    }


@router.get("/team")
async def team_dashboard(
    employee_id: Annotated[uuid.UUID | None, Query()] = None,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
) -> dict[str, Any]:
    target_id = employee_id if employee_id is not None else current_user.id

    if employee_id is not None and employee_id != current_user.id:
        target = db.query(models.User).filter(models.User.id == employee_id).first()
        if target is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        authorized = current_user.role == "hr_admin" or is_in_reporting_line(
            db, current_user.id, employee_id
        )
        if not authorized:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    return {"reports": team_dashboard_reports(db, target_id)}

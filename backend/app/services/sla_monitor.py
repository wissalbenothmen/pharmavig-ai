"""
FDA 15-Day ADE Reporting SLA Monitor — CRITICAL COMPLIANCE.
Monitors approaching submission deadlines and escalates.
"""
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

logger = logging.getLogger(__name__)

REPORTING_WINDOWS = {
    "expedited_15day": 15,
    "expedited_7day": 7,
    "periodic": 90,
}

WARNING_THRESHOLD_DAYS = 5    # Warn at day 10 (15 - 5)
ESCALATION_THRESHOLD_DAYS = 2  # Escalate at day 13 (15 - 2)


def compute_deadline(received_date: datetime, reporting_category: str) -> datetime | None:
    days = REPORTING_WINDOWS.get(reporting_category)
    if days is None:
        return None
    return received_date + timedelta(days=days)


def get_deadline_status(submission_deadline: datetime | None) -> dict[str, Any]:
    """Returns deadline status for a case."""
    if not submission_deadline:
        return {"status": "NO_DEADLINE", "days_remaining": None, "is_overdue": False}

    # Normalize to UTC-aware — SQLite returns naive datetimes stored as UTC
    if submission_deadline.tzinfo is None:
        submission_deadline = submission_deadline.replace(tzinfo=timezone.utc)

    now = datetime.now(timezone.utc)
    days_remaining = (submission_deadline - now).days

    if days_remaining < 0:
        status = "OVERDUE"
    elif days_remaining <= ESCALATION_THRESHOLD_DAYS:
        status = "CRITICAL"
    elif days_remaining <= WARNING_THRESHOLD_DAYS:
        status = "WARNING"
    else:
        status = "ON_TRACK"

    return {
        "status": status,
        "days_remaining": max(days_remaining, 0),
        "is_overdue": days_remaining < 0,
        "deadline": submission_deadline.isoformat(),
        "days_overdue": abs(days_remaining) if days_remaining < 0 else 0,
    }


def get_cases_needing_attention(cases: list[dict]) -> dict[str, list]:
    """
    Categorize cases by urgency. Input: list of case dicts with submission_deadline.
    Returns dict with 'overdue', 'critical', 'warning' keys.
    """
    result: dict[str, list] = {"overdue": [], "critical": [], "warning": []}
    for case in cases:
        if not case.get("submission_deadline"):
            continue
        deadline = case["submission_deadline"]
        if isinstance(deadline, str):
            deadline = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        status = get_deadline_status(deadline)
        if status["status"] == "OVERDUE":
            result["overdue"].append({**case, "deadline_status": status})
        elif status["status"] == "CRITICAL":
            result["critical"].append({**case, "deadline_status": status})
        elif status["status"] == "WARNING":
            result["warning"].append({**case, "deadline_status": status})
    return result

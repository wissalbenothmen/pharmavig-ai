"""
P27 — FDA SLA Compliance Tests.
CRITICAL: These tests verify 15-day reporting deadline enforcement.
"""
import pytest
from datetime import datetime, timedelta, timezone
from app.services.sla_monitor import (
    compute_deadline, get_deadline_status, get_cases_needing_attention
)


def test_expedited_15day_deadline():
    received = datetime(2026, 4, 1)
    deadline = compute_deadline(received, "expedited_15day")
    assert deadline == datetime(2026, 4, 16)


def test_expedited_7day_deadline():
    received = datetime(2026, 4, 1)
    deadline = compute_deadline(received, "expedited_7day")
    assert deadline == datetime(2026, 4, 8)


def test_no_deadline_for_periodic():
    received = datetime(2026, 4, 1)
    deadline = compute_deadline(received, "periodic")
    # Periodic has 90 days
    assert deadline == datetime(2026, 6, 30)


def test_overdue_status():
    past_deadline = datetime.now(timezone.utc) - timedelta(days=2)
    status = get_deadline_status(past_deadline)
    assert status["status"] == "OVERDUE"
    assert status["is_overdue"] is True
    assert status["days_overdue"] >= 1


def test_critical_status_within_2_days():
    near_deadline = datetime.now(timezone.utc) + timedelta(hours=36)  # 1.5 days
    status = get_deadline_status(near_deadline)
    assert status["status"] == "CRITICAL"
    assert status["is_overdue"] is False


def test_warning_status():
    warning_deadline = datetime.now(timezone.utc) + timedelta(days=4)
    status = get_deadline_status(warning_deadline)
    assert status["status"] == "WARNING"


def test_on_track_status():
    safe_deadline = datetime.now(timezone.utc) + timedelta(days=10)
    status = get_deadline_status(safe_deadline)
    assert status["status"] == "ON_TRACK"


def test_categorize_cases_by_urgency():
    now = datetime.now(timezone.utc)
    cases = [
        {"id": "1", "case_number": "PV-001", "submission_deadline": now - timedelta(days=1), "seriousness": "serious", "reporting_category": "expedited_15day", "status": "new"},
        {"id": "2", "case_number": "PV-002", "submission_deadline": now + timedelta(hours=20), "seriousness": "serious", "reporting_category": "expedited_15day", "status": "new"},
        {"id": "3", "case_number": "PV-003", "submission_deadline": now + timedelta(days=4), "seriousness": "serious", "reporting_category": "expedited_15day", "status": "new"},
        {"id": "4", "case_number": "PV-004", "submission_deadline": now + timedelta(days=12), "seriousness": "serious", "reporting_category": "expedited_15day", "status": "new"},
    ]
    attention = get_cases_needing_attention(cases)
    assert len(attention["overdue"]) == 1
    assert attention["overdue"][0]["id"] == "1"
    assert len(attention["critical"]) == 1
    assert len(attention["warning"]) == 1


def test_no_deadline_case_excluded():
    cases = [{"id": "1", "case_number": "PV-001", "submission_deadline": None, "seriousness": "non_serious", "reporting_category": "periodic", "status": "new"}]
    attention = get_cases_needing_attention(cases)
    assert all(len(v) == 0 for v in attention.values())


@pytest.mark.asyncio
async def test_sla_dashboard_requires_auth(client):
    """SLA dashboard must require authentication."""
    resp = await client.get("/api/v1/sla/dashboard")
    assert resp.status_code in (401, 403)


def test_deadline_status_naive_datetime():
    """Regression: naive datetimes from SQLite must not cause TypeError."""
    from datetime import datetime
    naive_future = datetime(2099, 12, 31, 0, 0, 0)  # no tzinfo — simulates SQLite read
    result = get_deadline_status(naive_future)
    assert result["status"] == "ON_TRACK"
    assert result["is_overdue"] is False


def test_deadline_status_naive_overdue():
    """Regression: naive past datetime from SQLite returns OVERDUE."""
    from datetime import datetime
    naive_past = datetime(2020, 1, 1, 0, 0, 0)  # well in the past, no tzinfo
    result = get_deadline_status(naive_past)
    assert result["status"] == "OVERDUE"
    assert result["is_overdue"] is True


@pytest.mark.asyncio
async def test_sla_dashboard_authenticated(client):
    """SLA dashboard must return valid JSON (not 500) for authenticated users."""
    from httpx import AsyncClient
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "test@pharmavigai.com", "password": "Test1234!"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    resp = await client.get("/api/v1/sla/dashboard", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_open_cases" in data
    assert "overdue_count" in data
    assert "critical_count" in data
    assert "warning_count" in data
    assert "fda_requirement" in data

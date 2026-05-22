"""
PharmaVig AI — Integration Tests
All tests use session-scoped client and SQLite in-memory DB.
State is shared across tests (ordered by dependency).
"""
import pytest
from httpx import AsyncClient

# Shared state between tests
_state: dict = {}


async def _auth_headers(client: AsyncClient) -> dict:
    """Return Authorization header for the registered test user."""
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "test@pharmavigai.com", "password": "Test1234!"},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@pharmavigai.com",
            "password": "Test1234!",
            "full_name": "Test DB Manager",
            "role": "db_manager",
            "organization": "PharmaCorp",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["email"] == "test@pharmavigai.com"
    assert data["role"] == "db_manager"
    _state["user_id"] = data["id"]


@pytest.mark.asyncio
async def test_register_invalid_role(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "badrole@pharmavigai.com",
            "password": "Test1234!",
            "full_name": "Bad Role User",
            "role": "hacker",
        },
    )
    assert resp.status_code == 400, resp.text


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@pharmavigai.com",
            "password": "Other1234!",
            "full_name": "Duplicate",
            "role": "pv_officer",
        },
    )
    assert resp.status_code == 400, resp.text
    assert "already registered" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "test@pharmavigai.com", "password": "Test1234!"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data
    assert data["role"] == "db_manager"
    _state["token"] = data["access_token"]
    _state["headers"] = {"Authorization": f"Bearer {data['access_token']}"}


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "test@pharmavigai.com", "password": "WrongPass!"},
    )
    assert resp.status_code == 401, resp.text


@pytest.mark.asyncio
async def test_me(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["email"] == "test@pharmavigai.com"
    assert data["role"] == "db_manager"


@pytest.mark.asyncio
async def test_me_unauthenticated(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401, resp.text


@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
    resp = await client.post(
        "/api/v1/products/",
        json={
            "name": "Examplidine 100mg",
            "active_ingredient": "Examplidine HCl",
            "authorization_number": "EU/1/21/001",
            "sponsor_company": "PharmaCorp",
            "smpc_events_json": '["nausea","headache","fatigue"]',
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["name"] == "Examplidine 100mg"
    _state["product_id"] = data["id"]


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient):
    resp = await client.get("/api/v1/products/", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_product(client: AsyncClient):
    resp = await client.get(f"/api/v1/products/{_state['product_id']}", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["id"] == _state["product_id"]
    assert data["name"] == "Examplidine 100mg"


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/products/nonexistent-id", headers=_state["headers"])
    assert resp.status_code == 404, resp.text


@pytest.mark.asyncio
async def test_update_product(client: AsyncClient):
    resp = await client.patch(
        f"/api/v1/products/{_state['product_id']}",
        json={
            "name": "Examplidine 200mg",
            "active_ingredient": "Examplidine HCl",
            "sponsor_company": "PharmaCorp",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["name"] == "Examplidine 200mg"


@pytest.mark.asyncio
async def test_create_case(client: AsyncClient):
    resp = await client.post(
        "/api/v1/cases/",
        json={
            "product_id": _state["product_id"],
            "source_type": "spontaneous",
            "seriousness": "serious",
            "expectedness": "unexpected",
            "reporting_category": "expedited_15day",
            "narrative": "Patient experienced nausea and headache after administration.",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["seriousness"] == "serious"
    assert data["status"] == "new"
    assert data["submission_deadline"] is not None
    _state["case_id"] = data["id"]
    _state["case_number"] = data["case_number"]


@pytest.mark.asyncio
async def test_create_periodic_case_has_deadline(client: AsyncClient):
    """Bug fix: periodic cases now get a 90-day deadline (was returning None)."""
    resp = await client.post(
        "/api/v1/cases/",
        json={
            "product_id": _state["product_id"],
            "source_type": "spontaneous",
            "seriousness": "non_serious",
            "reporting_category": "periodic",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["reporting_category"] == "periodic"
    assert data["submission_deadline"] is not None, "Periodic cases must have a 90-day deadline"
    _state["periodic_case_id"] = data["id"]


@pytest.mark.asyncio
async def test_list_cases(client: AsyncClient):
    resp = await client.get("/api/v1/cases/", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_list_cases_filter_by_status(client: AsyncClient):
    resp = await client.get("/api/v1/cases/?status=new", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert all(c["status"] == "new" for c in data)


@pytest.mark.asyncio
async def test_get_case(client: AsyncClient):
    resp = await client.get(f"/api/v1/cases/{_state['case_id']}", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["id"] == _state["case_id"]


@pytest.mark.asyncio
async def test_get_case_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/cases/nonexistent-id", headers=_state["headers"])
    assert resp.status_code == 404, resp.text


@pytest.mark.asyncio
async def test_update_case_status(client: AsyncClient):
    resp = await client.patch(
        f"/api/v1/cases/{_state['case_id']}/status",
        json={"status": "in_review", "reason": "Under review by safety team"},
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "in_review"


@pytest.mark.asyncio
async def test_update_case_status_invalid(client: AsyncClient):
    """Bug fix: invalid case status must be rejected with 400."""
    resp = await client.patch(
        f"/api/v1/cases/{_state['case_id']}/status",
        json={"status": "invalid_status"},
        headers=_state["headers"],
    )
    assert resp.status_code == 400, resp.text


@pytest.mark.asyncio
async def test_add_coding(client: AsyncClient):
    resp = await client.post(
        f"/api/v1/cases/{_state['case_id']}/codings",
        json={
            "verbatim_term": "nausea",
            "pt_code": "10028813",
            "pt_text": "Nausea",
            "hlt_text": "Nausea and vomiting symptoms",
            "soc_text": "Gastrointestinal disorders",
            "confidence": 0.98,
            "coder_type": "exact",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["pt_code"] == "10028813"
    _state["coding_id"] = data["id"]


@pytest.mark.asyncio
async def test_get_codings(client: AsyncClient):
    resp = await client.get(
        f"/api/v1/cases/{_state['case_id']}/codings",
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_case_timeline(client: AsyncClient):
    resp = await client.get(
        f"/api/v1/cases/{_state['case_id']}/timeline",
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    # Timeline should have at least CREATE_CASE and UPDATE_STATUS entries
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_seed_meddra_and_search(client: AsyncClient):
    # Seed — only db_manager/it_admin can seed
    resp = await client.post("/api/v1/coding/meddra/seed", headers=_state["headers"])
    assert resp.status_code == 201, resp.text
    seed_data = resp.json()
    assert seed_data["seeded"] >= 0  # may be 0 if already seeded

    # Search
    resp2 = await client.get("/api/v1/coding/meddra/search?q=Nausea", headers=_state["headers"])
    assert resp2.status_code == 200, resp2.text
    results = resp2.json()
    assert len(results) >= 1
    assert any(r["pt_text"] == "Nausea" for r in results)


@pytest.mark.asyncio
async def test_seed_meddra_forbidden_for_pv_officer(client: AsyncClient):
    """Bug fix: pv_officer must not be allowed to seed MedDRA terms."""
    # Register a pv_officer
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "pvofficer@pharmavigai.com",
            "password": "Test1234!",
            "full_name": "PV Officer",
            "role": "pv_officer",
        },
    )
    login = await client.post(
        "/api/v1/auth/login",
        data={"username": "pvofficer@pharmavigai.com", "password": "Test1234!"},
    )
    pv_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    resp = await client.post("/api/v1/coding/meddra/seed", headers=pv_headers)
    assert resp.status_code == 403, resp.text


@pytest.mark.asyncio
async def test_auto_code(client: AsyncClient):
    resp = await client.post(
        f"/api/v1/coding/cases/{_state['case_id']}/auto-code",
        json={"text": "Patient reported severe headache and dizziness", "source_type": "spontaneous"},
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "coded" in data
    assert data["coded"] >= 1


@pytest.mark.asyncio
async def test_compute_signals(client: AsyncClient):
    # Create a background product with many unrelated AEs so PRR threshold can be met
    bg_resp = await client.post(
        "/api/v1/products/",
        json={"name": "BackgroundDrug", "active_ingredient": "BackgroundHCl"},
        headers=_state["headers"],
    )
    assert bg_resp.status_code == 201
    bg_product_id = bg_resp.json()["id"]
    # Add 10 background cases with headache only (no nausea) to push n2 high
    for _ in range(10):
        bg_case_resp = await client.post(
            "/api/v1/cases/",
            json={
                "product_id": bg_product_id,
                "source_type": "spontaneous",
                "seriousness": "non_serious",
                "reporting_category": "periodic",
            },
            headers=_state["headers"],
        )
        bg_case_id = bg_case_resp.json()["id"]
        await client.post(
            f"/api/v1/cases/{bg_case_id}/codings",
            json={"verbatim_term": "headache", "pt_code": "10019211", "pt_text": "Headache", "coder_type": "exact"},
            headers=_state["headers"],
        )

    # Add more nausea cases to first product to meet threshold (a >= 3)
    for _ in range(3):
        case_resp = await client.post(
            "/api/v1/cases/",
            json={
                "product_id": _state["product_id"],
                "source_type": "spontaneous",
                "seriousness": "serious",
                "reporting_category": "expedited_15day",
            },
            headers=_state["headers"],
        )
        assert case_resp.status_code == 201
        cid = case_resp.json()["id"]
        await client.post(
            f"/api/v1/cases/{cid}/codings",
            json={"verbatim_term": "nausea", "pt_code": "10028813", "pt_text": "Nausea", "coder_type": "exact"},
            headers=_state["headers"],
        )

    resp = await client.post("/api/v1/signals/compute-metrics", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "metrics_computed" in data


@pytest.mark.asyncio
async def test_list_signal_metrics(client: AsyncClient):
    resp = await client.get("/api/v1/signals/metrics", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_list_alerts(client: AsyncClient):
    resp = await client.get("/api/v1/signals/alerts", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    # Store first alert if any
    if data:
        _state["alert_id"] = data[0]["id"]


@pytest.mark.asyncio
async def test_get_alert(client: AsyncClient):
    if "alert_id" not in _state:
        pytest.skip("No alert created yet")
    resp = await client.get(f"/api/v1/signals/alerts/{_state['alert_id']}", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["id"] == _state["alert_id"]


@pytest.mark.asyncio
async def test_update_alert_status(client: AsyncClient):
    if "alert_id" not in _state:
        pytest.skip("No alert created yet")
    resp = await client.patch(
        f"/api/v1/signals/alerts/{_state['alert_id']}/status",
        json={"status": "under_review", "reason": "Under safety team review"},
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "under_review"


@pytest.mark.asyncio
async def test_create_submission(client: AsyncClient):
    resp = await client.post(
        "/api/v1/submissions/",
        json={
            "case_id": _state["case_id"],
            "submission_type": "e2b_xml",
            "jurisdiction": "EMA",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["status"] == "pending"
    assert data["jurisdiction"] == "EMA"
    _state["submission_id"] = data["id"]


@pytest.mark.asyncio
async def test_list_submissions(client: AsyncClient):
    resp = await client.get("/api/v1/submissions/", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_update_submission_status(client: AsyncClient):
    resp = await client.patch(
        f"/api/v1/submissions/{_state['submission_id']}/status",
        json={"status": "submitted"},
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "submitted"
    assert data["submitted_at"] is not None


@pytest.mark.asyncio
async def test_update_submission_status_invalid(client: AsyncClient):
    """Bug fix: invalid submission status must be rejected."""
    resp = await client.patch(
        f"/api/v1/submissions/{_state['submission_id']}/status",
        json={"status": "hacked"},
        headers=_state["headers"],
    )
    assert resp.status_code == 400, resp.text


@pytest.mark.asyncio
async def test_get_submission_deadlines(client: AsyncClient):
    resp = await client.get("/api/v1/submissions/deadlines?days=30", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_literature_article(client: AsyncClient):
    resp = await client.post(
        "/api/v1/literature/",
        json={
            "pmid": "12345678",
            "title": "Adverse effects of Examplidine: a systematic review",
            "abstract": "We reviewed adverse events associated with Examplidine HCl.",
            "journal": "Drug Safety",
            "relevance_score": 0.92,
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["pmid"] == "12345678"
    assert data["status"] == "pending"
    _state["article_id"] = data["id"]


@pytest.mark.asyncio
async def test_create_literature_duplicate_pmid(client: AsyncClient):
    resp = await client.post(
        "/api/v1/literature/",
        json={
            "pmid": "12345678",
            "title": "Duplicate article",
        },
        headers=_state["headers"],
    )
    assert resp.status_code == 400, resp.text


@pytest.mark.asyncio
async def test_list_literature_articles(client: AsyncClient):
    resp = await client.get("/api/v1/literature/", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_update_literature_status(client: AsyncClient):
    resp = await client.patch(
        f"/api/v1/literature/{_state['article_id']}/status?status=reviewed",
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "reviewed"


@pytest.mark.asyncio
async def test_mark_icsr_created(client: AsyncClient):
    resp = await client.post(
        f"/api/v1/literature/{_state['article_id']}/mark-icsr-created",
        headers=_state["headers"],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "icsr_created"


@pytest.mark.asyncio
async def test_analytics_overview(client: AsyncClient):
    resp = await client.get("/api/v1/analytics/overview", headers=_state["headers"])
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "total_cases" in data
    assert data["total_cases"] >= 1
    assert "pending_submissions" in data
    assert "open_signals" in data
    assert "submission_compliance_rate" in data
    assert "cases_by_status" in data
    assert "cases_by_source" in data
    assert "literature_pending" in data


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

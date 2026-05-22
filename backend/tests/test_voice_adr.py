"""Phase A + B + C tests for PharmaVigAI — voice ADR intake, signal audit, case brief PDF."""
from __future__ import annotations

import os
import uuid

import pytest


pytestmark = pytest.mark.asyncio


@pytest.fixture(autouse=True)
def _mock_whisper_and_fraud_gpt():
    os.environ["MOCK_WHISPER"] = "true"
    os.environ["MOCK_FRAUD_GPT"] = "true"
    yield
    os.environ.pop("MOCK_WHISPER", None)
    os.environ.pop("MOCK_FRAUD_GPT", None)


# ---- unit tests --------------------------------------------------------


async def test_extract_pts_and_detect_signals():
    from app.services.adr_signal_analyzer import (
        extract_voice_pts, detect_seriousness, infer_voice_seriousness,
        detect_missing_in_coding, detect_seriousness_drift, detect_signals_of_concern,
        ADRSignalAnalyzer,
    )

    transcript = (
        "Patient presented with severe rash, fever 39.5°C, and mucosal lesions. "
        "Hospitalised overnight — looks like Stevens-Johnson syndrome. "
        "Life-threatening and unexpected."
    )

    pts = extract_voice_pts(transcript)
    pt_codes = {p["pt_code"] for p in pts}
    # Stevens-Johnson syndrome detected even though "rash" also matches — both kept.
    assert "10042033" in pt_codes  # Stevens-Johnson syndrome
    assert "10037844" in pt_codes  # Rash
    assert "10016558" in pt_codes  # Pyrexia (fever)

    markers = detect_seriousness(transcript)
    assert markers["life_threatening"]
    assert markers["hospitalization"]

    v_sev = infer_voice_seriousness(markers)
    assert v_sev == "serious"

    # Existing case coding only covers Rash — Stevens-Johnson + Fever are missing.
    codings = [{"pt_code": "10037844", "pt_text": "Rash"}]
    missing = detect_missing_in_coding(pts, codings)
    missing_codes = {m["pt_code"] for m in missing}
    assert "10042033" in missing_codes
    assert "10016558" in missing_codes

    # Case is filed as non_serious — voice says life-threatening → drift.
    drift = detect_seriousness_drift("serious", "non_serious", markers)
    assert drift is not None and drift["type"] == "seriousness_under_classified"

    # Signal-of-concern: Stevens-Johnson is in the product's signal metrics threshold-met.
    metrics = [
        {"pt_code": "10042033", "case_count": 12, "prr": 4.2, "ror": 5.1, "threshold_met": "yes"},
        {"pt_code": "10000000", "case_count": 1, "prr": 0.1, "ror": 0.2, "threshold_met": "no"},
    ]
    concerns = detect_signals_of_concern(pts, metrics)
    assert concerns and concerns[0]["pt_code"] == "10042033"

    analyzer = ADRSignalAnalyzer()
    result = await analyzer.analyze(transcript, {"seriousness": "non_serious"}, codings, metrics)
    assert result["mode"] == "deterministic"
    severities = {tp["severity"] for tp in result["talking_points"]}
    assert "critical" in severities


async def test_clean_case_returns_summary():
    from app.services.adr_signal_analyzer import ADRSignalAnalyzer
    analyzer = ADRSignalAnalyzer()
    result = await analyzer.analyze(
        "Mild nausea, resolved spontaneously. Patient discharged home.",
        {"seriousness": "non_serious"},
        [{"pt_code": "10028813", "pt_text": "Nausea"}],
        [],
    )
    topics = {tp["topic"] for tp in result["talking_points"]}
    assert "summary" in topics


async def test_empty_transcript_no_transcript_mode():
    from app.services.adr_signal_analyzer import ADRSignalAnalyzer
    analyzer = ADRSignalAnalyzer()
    result = await analyzer.analyze("", {"seriousness": "non_serious"}, [], [])
    assert result["mode"] == "no_transcript"


# ---- endpoint tests --------------------------------------------------------


async def _register_and_login(client) -> dict:
    unique = uuid.uuid4().hex[:6]
    email = f"pv_{unique}@example.com"
    reg = await client.post("/api/v1/auth/register", json={
        "email": email, "password": "Secure123!", "full_name": "Test PV Officer",
        "role": "pv_officer",
    })
    assert reg.status_code == 201, reg.text
    login = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "Secure123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


async def _create_product_and_case(client, headers) -> tuple[str, str]:
    prod = await client.post("/api/v1/products/", json={
        "name": f"Drug-{uuid.uuid4().hex[:5]}",
        "active_ingredient": "Active ingredient X",
        "authorization_number": "EU/1/00/000",
        "sponsor_company": "PV Sponsor Ltd",
    }, headers=headers)
    assert prod.status_code == 201, prod.text
    product_id = prod.json()["id"]

    case = await client.post("/api/v1/cases/", json={
        "product_id": product_id,
        "source_type": "spontaneous",
        "seriousness": "non_serious",
        "expectedness": "unexpected",
        "reporting_category": "periodic",
        "narrative": "Initial filing — non-serious.",
    }, headers=headers)
    assert case.status_code == 201, case.text
    return product_id, case.json()["id"]


async def test_phase_a_upload_voice_adr(client):
    headers = await _register_and_login(client)
    _, case_id = await _create_product_and_case(client, headers)
    res = await client.post(
        f"/api/v1/cases/{case_id}/voice-adr",
        files={"file": ("adr.wav", b"\x00fake", "audio/wav")},
        headers=headers,
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert "stevens-johnson" in body["transcript"].lower()
    assert body["case_id"] == case_id


async def test_phase_a_upload_voice_rejects_bad_extension(client):
    headers = await _register_and_login(client)
    _, case_id = await _create_product_and_case(client, headers)
    res = await client.post(
        f"/api/v1/cases/{case_id}/voice-adr",
        files={"file": ("note.txt", b"hi", "text/plain")},
        headers=headers,
    )
    assert res.status_code == 415


async def test_phase_a_upload_voice_unknown_case_404(client):
    headers = await _register_and_login(client)
    res = await client.post(
        "/api/v1/cases/nonexistent-id/voice-adr",
        files={"file": ("adr.wav", b"\x00fake", "audio/wav")},
        headers=headers,
    )
    assert res.status_code == 404


async def test_voice_signal_audit_endpoint(client):
    headers = await _register_and_login(client)
    product_id, case_id = await _create_product_and_case(client, headers)

    # Upload voice → fills VoiceADRReport
    up = await client.post(
        f"/api/v1/cases/{case_id}/voice-adr",
        files={"file": ("adr.wav", b"\x00fake", "audio/wav")},
        headers=headers,
    )
    assert up.status_code == 201, up.text

    # Add one existing case coding for "Rash" — so Stevens-Johnson + Fever should surface as missing.
    code_res = await client.post(
        f"/api/v1/cases/{case_id}/codings",
        json={
            "verbatim_term": "rash",
            "pt_code": "10037844",
            "pt_text": "Rash",
            "coder_type": "ai",
            "confidence": 0.9,
        },
        headers=headers,
    )
    assert code_res.status_code == 201, code_res.text

    # Inject a threshold-met SignalMetric so the signal-of-concern detector fires.
    from app.models import SignalMetric
    from tests.conftest import TestSessionLocal
    async with TestSessionLocal() as session:
        session.add(SignalMetric(
            id=str(uuid.uuid4()),
            product_id=product_id,
            pt_code="10042033",
            case_count=12,
            prr=4.2, ror=5.1,
            ror_lower_ci=2.3, ror_upper_ci=8.7,
            threshold_met="yes",
        ))
        await session.commit()

    res = await client.post(f"/api/v1/cases/{case_id}/voice-signal-audit", headers=headers)
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["mode"] == "deterministic"
    missing_codes = {m["pt_code"] for m in body["missing_in_coding"]}
    assert "10042033" in missing_codes  # Stevens-Johnson not yet coded
    assert body["seriousness_drift"] is not None
    assert any(c["pt_code"] == "10042033" for c in body["signals_of_concern"])


async def test_case_brief_pdf_renders(client):
    headers = await _register_and_login(client)
    _, case_id = await _create_product_and_case(client, headers)
    up = await client.post(
        f"/api/v1/cases/{case_id}/voice-adr",
        files={"file": ("adr.wav", b"\x00fake", "audio/wav")},
        headers=headers,
    )
    assert up.status_code == 201, up.text

    pdf = await client.get(f"/api/v1/cases/{case_id}/case-brief.pdf", headers=headers)
    assert pdf.status_code == 200, pdf.text
    assert pdf.headers["content-type"].startswith("application/pdf")
    assert pdf.content[:4] == b"%PDF"
    assert "pharmavigai-case-" in pdf.headers.get("content-disposition", "")
    assert pdf.headers.get("x-pharmavigai-mode") == "deterministic"


async def test_voice_signal_audit_unknown_case_404(client):
    headers = await _register_and_login(client)
    res = await client.post("/api/v1/cases/nonexistent-id/voice-signal-audit", headers=headers)
    assert res.status_code == 404

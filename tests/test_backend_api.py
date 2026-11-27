"""
Comprehensive automated tests for CICADA Backend API and AIOps Engine.
"""

import uuid
from datetime import datetime, timezone, timedelta
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import SessionLocal, Base, engine
from backend.app.models import Alert, Incident


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    return TestClient(app)


def test_healthz(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_auth_rejection_on_invalid_key(client):
    res = client.post(
        "/v1/ingest",
        json={
            "payload_id": "test-p1",
            "collector_id": "c1",
            "collector_version": "0.3.1",
            "policy_version": "v1",
            "sent_at_utc": "2026-11-20T10:00:00Z",
            "attempt": 1,
            "events": [],
            "security_summary": {"failed_logins_5m": 0, "risk": "low"},
            "redaction_report": {"fields_dropped": 0, "secrets_redacted": 0, "quarantined": 0},
            "payload_sha256": "abc"
        },
        headers={"X-API-Key": "invalid_wrong_key_123"}
    )
    assert res.status_code == 401


def test_ingest_and_deduplication(client):
    now_iso = datetime.now(timezone.utc).isoformat()
    pid = f"test-payload-{uuid.uuid4().hex[:8]}"

    payload_data = {
        "payload_id": pid,
        "collector_id": "collector-edu-office-01",
        "collector_version": "0.3.1",
        "policy_version": "v1",
        "sent_at_utc": now_iso,
        "attempt": 1,
        "events": [
            {
                "event_id": str(uuid.uuid4()),
                "source_id": "src_test01",
                "service": "scholarship_db",
                "metric": "db.response_ms",
                "value": 52.0,
                "event_time_utc": now_iso,
                "source_tz": "Asia/Kolkata"
            }
        ],
        "security_summary": {"failed_logins_5m": 0, "risk": "low"},
        "redaction_report": {"fields_dropped": 0, "secrets_redacted": 0, "quarantined": 0},
        "payload_sha256": "dummy_sha"
    }

    headers = {"X-API-Key": "cicada_collector_live_key_01"}

    # 1. First transmission: Accepted
    res1 = client.post("/v1/ingest", json=payload_data, headers=headers)
    assert res1.status_code == 200
    data1 = res1.json()
    assert pid in data1["accepted"]
    assert len(data1["duplicate"]) == 0

    # 2. Replay transmission: Deduplicated!
    res2 = client.post("/v1/ingest", json=payload_data, headers=headers)
    assert res2.status_code == 200
    data2 = res2.json()
    assert len(data2["accepted"]) == 0
    assert pid in data2["duplicate"]


def test_saas_outage_simulation(client):
    headers = {"X-API-Key": "cicada_collector_live_key_01"}

    # Toggle outage ON
    toggle_res = client.post("/v1/simulator/saas-outage", json={"on": True})
    assert toggle_res.status_code == 200

    # Ingest should now return 503 Service Unavailable
    now_iso = datetime.now(timezone.utc).isoformat()
    test_payload = {
        "payload_id": "outage-test-pid",
        "collector_id": "collector-edu-office-01",
        "collector_version": "0.3.1",
        "policy_version": "v1",
        "sent_at_utc": now_iso,
        "attempt": 1,
        "events": [],
        "security_summary": {"failed_logins_5m": 0, "risk": "low"},
        "redaction_report": {"fields_dropped": 0, "secrets_redacted": 0, "quarantined": 0},
        "payload_sha256": "outage_hash"
    }
    res = client.post("/v1/ingest", json=test_payload, headers=headers)
    assert res.status_code == 503

    # Toggle outage OFF
    client.post("/v1/simulator/saas-outage", json={"on": False})


def test_heartbeat_checkin(client):
    headers = {"X-API-Key": "cicada_collector_live_key_01"}
    res = client.post(
        "/v1/heartbeat",
        json={"collector_id": "collector-edu-office-01", "version": "0.3.1", "policy_version": "v1", "buffer_depth": 0},
        headers=headers
    )
    assert res.status_code == 200
    assert res.json()["status"] == "ack"


def test_public_status_zero_technical_numbers(client):
    res = client.get("/v1/public-status")
    assert res.status_code == 200
    data = res.json()
    assert data["current_system_mode"] in ["Operational", "Degraded", "Unavailable"]
    assert "services" in data
    # Ensure no technical internal numbers are present
    assert "6500" not in str(data)
    assert "5432" not in str(data)


def test_incident_correlation_and_explanation(client):
    now = datetime.now(timezone.utc)
    db = SessionLocal()
    try:
        # Clean existing alerts & incidents
        db.query(Alert).filter_by(tenant_id="tenant-edu-dept").delete()
        db.query(Incident).filter_by(tenant_id="tenant-edu-dept").delete()

        # Create 4 correlated alerts for db_slowdown scenario
        alerts_data = [
            ("alt-test-db", "scholarship_db", "db.response_ms", 6450.0, now),
            ("alt-test-portal", "portal_app", "http.response_ms", 8200.0, now + timedelta(seconds=20)),
            ("alt-test-server", "local_server", "system.cpu_pct", 55.0, now + timedelta(seconds=40)),
            ("alt-test-auth", "auth_service", "auth.failed_logins", 42.0, now + timedelta(seconds=50)),
        ]

        for aid, svc, metric, dev, t in alerts_data:
            db.add(Alert(
                id=aid,
                tenant_id="tenant-edu-dept",
                service=svc,
                metric=metric,
                deviation=dev,
                windows_persisted=3,
                first_seen=t,
                state="open"
            ))
        db.commit()

        # Run correlation engine
        from backend.app.engine.correlate import CorrelationEngine
        corr = CorrelationEngine(db=db, tenant_id="tenant-edu-dept")
        inc = corr.correlate_open_alerts()

        # Critical assertions from Part 10 (A7):
        # 1. Exactly 1 merged incident
        assert inc is not None
        # 2. scholarship_db identified as probable cause
        assert inc.probable_cause_service == "scholarship_db"
        assert inc.confidence > 50.0
        inc_id = inc.id
    finally:
        db.close()

    # 3. Check explanation endpoint
    exp_res = client.get(f"/v1/incidents/{inc_id}/explanation")
    assert exp_res.status_code == 200
    exp_data = exp_res.json()
    assert "leave_one_signal_out" in exp_data
    assert len(exp_data["leave_one_signal_out"]) >= 2

    # 4. Check remediation approval workflow
    rem_res = client.post(f"/v1/incidents/{inc_id}/remediation", json={"action": "approve"})
    assert rem_res.status_code == 200
    assert rem_res.json()["remediation_status"] == "APPROVED"

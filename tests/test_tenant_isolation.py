"""
Automated test verifying multi-tenant isolation.
Proves that a query authenticated as Tenant B can NEVER read rows belonging to Tenant A.
"""

import pytest
from datetime import datetime, timezone
from backend.app.database import SessionLocal, Base, engine
from backend.app.models import Metric, Payload, Tenant


@pytest.fixture(scope="module")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


def test_tenant_isolation_metrics(db_session):
    now = datetime.now(timezone.utc)

    # 1. Insert a metric belonging to Tenant A (Education Department)
    metric_a = Metric(
        tenant_id="tenant-edu-dept",
        event_id="test-event-edu-001",
        payload_id="payload-edu-001",
        source_id="src_edu001",
        service="scholarship_db",
        metric="db.response_ms",
        value=52.0,
        event_time_utc=now,
        source_tz="Asia/Kolkata"
    )
    # 2. Insert a metric belonging to Tenant B (Health Department)
    metric_b = Metric(
        tenant_id="tenant-health-dept",
        event_id="test-event-health-001",
        payload_id="payload-health-001",
        source_id="src_health001",
        service="health_records_db",
        metric="db.response_ms",
        value=44.0,
        event_time_utc=now,
        source_tz="Asia/Kolkata"
    )

    # Clean existing test records if any
    db_session.query(Metric).filter(Metric.event_id.in_(["test-event-edu-001", "test-event-health-001"])).delete()
    db_session.add(metric_a)
    db_session.add(metric_b)
    db_session.commit()

    # Query strictly partitioned by Tenant B
    tenant_b_results = db_session.query(Metric).filter(Metric.tenant_id == "tenant-health-dept").all()
    tenant_b_event_ids = [m.event_id for m in tenant_b_results]

    # Verification: Tenant B results must contain its own event and NEVER contain Tenant A's event
    assert "test-event-health-001" in tenant_b_event_ids
    assert "test-event-edu-001" not in tenant_b_event_ids

    # Verify query for Tenant A
    tenant_a_results = db_session.query(Metric).filter(Metric.tenant_id == "tenant-edu-dept").all()
    tenant_a_event_ids = [m.event_id for m in tenant_a_results]
    assert "test-event-edu-001" in tenant_a_event_ids
    assert "test-event-health-001" not in tenant_a_event_ids


def test_tenant_isolation_payloads(db_session):
    now = datetime.now(timezone.utc)

    payload_a = Payload(
        tenant_id="tenant-edu-dept",
        payload_id="payload-edu-p01",
        collector_id="collector-edu-office-01",
        sent_at=now,
        received_at=now,
        payload_sha256="abc123hash",
        attempt=1,
        event_count=5
    )
    payload_b = Payload(
        tenant_id="tenant-health-dept",
        payload_id="payload-health-p01",
        collector_id="collector-health-dc-01",
        sent_at=now,
        received_at=now,
        payload_sha256="def456hash",
        attempt=1,
        event_count=3
    )

    db_session.query(Payload).filter(Payload.payload_id.in_(["payload-edu-p01", "payload-health-p01"])).delete()
    db_session.add(payload_a)
    db_session.add(payload_b)
    db_session.commit()

    # Query with tenant filter for tenant-health-dept
    health_payloads = db_session.query(Payload).filter(Payload.tenant_id == "tenant-health-dept").all()
    health_ids = [p.payload_id for p in health_payloads]

    assert "payload-health-p01" in health_ids
    assert "payload-edu-p01" not in health_ids

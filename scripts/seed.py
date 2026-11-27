"""
Database seed script for CICADA.
Creates tenants, collectors, hashed API keys, dependency edges, baseline stats, and initial health states.
"""

import sys
import os
import hashlib
from datetime import datetime, timedelta, timezone

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.database import engine, Base, SessionLocal
from backend.app.models import (
    Tenant,
    ApiKey,
    Collector,
    DependencyEdge,
    Baseline,
    HealthState,
    ScenarioState
)


def hash_key(plain_key: str) -> str:
    return hashlib.sha256(plain_key.encode("utf-8")).hexdigest()


def seed_database():
    print("--- Initializing database tables ---")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        deadline = now + timedelta(days=2)

        # 1. Tenants
        edu_tenant = db.query(Tenant).filter_by(id="tenant-edu-dept").first()
        if not edu_tenant:
            edu_tenant = Tenant(
                id="tenant-edu-dept",
                name="State Department of Higher Education",
                region="ap-south",
                deadline_date=deadline,
                created_at=now
            )
            db.add(edu_tenant)
            print("Created tenant: State Department of Higher Education (tenant-edu-dept)")
        else:
            edu_tenant.deadline_date = deadline
            print("Updated deadline for tenant-edu-dept to 2 days ahead")

        dummy_tenant = db.query(Tenant).filter_by(id="tenant-health-dept").first()
        if not dummy_tenant:
            dummy_tenant = Tenant(
                id="tenant-health-dept",
                name="State Health Department",
                region="ap-south",
                deadline_date=now + timedelta(days=30),
                created_at=now
            )
            db.add(dummy_tenant)
            print("Created dummy tenant: State Health Department (tenant-health-dept)")

        db.commit()

        # 2. Collector API Keys (stored only as SHA-256 hash)
        plain_key_edu_1 = "cicada_collector_live_key_01"
        hash_edu_1 = hash_key(plain_key_edu_1)
        plain_key_dummy = "cicada_collector_health_key_99"
        hash_dummy = hash_key(plain_key_dummy)

        for kh, tid, cid in [
            (hash_edu_1, "tenant-edu-dept", "collector-edu-office-01"),
            (hash_key("cicada_collector_live_key_02"), "tenant-edu-dept", "collector-edu-cloud-01"),
            (hash_key("cicada_collector_live_key_03"), "tenant-edu-dept", "collector-edu-office-02"),
            (hash_dummy, "tenant-health-dept", "collector-health-dc-01"),
        ]:
            if not db.query(ApiKey).filter_by(key_hash=kh).first():
                db.add(ApiKey(key_hash=kh, tenant_id=tid, collector_id=cid, revoked=False, created_at=now))

        # 3. Collectors
        collectors_data = [
            ("collector-edu-office-01", "tenant-edu-dept", "online", 0, "0.3.1", "v1"),
            ("collector-edu-cloud-01", "tenant-edu-dept", "online", 0, "0.3.1", "v1"),
            ("collector-edu-office-02", "tenant-edu-dept", "buffering", 12, "0.3.1", "v1"),
            ("collector-health-dc-01", "tenant-health-dept", "online", 0, "0.3.1", "v1"),
        ]
        for cid, tid, status, buf, ver, pol in collectors_data:
            c = db.query(Collector).filter_by(collector_id=cid).first()
            if not c:
                db.add(Collector(
                    collector_id=cid,
                    tenant_id=tid,
                    status=status,
                    last_seen=now,
                    version=ver,
                    policy_version=pol,
                    buffer_depth=buf
                ))

        db.commit()

        # 4. Dependency Edges (database is upstream of portal_app and auth_service)
        db.query(DependencyEdge).filter_by(tenant_id="tenant-edu-dept").delete()
        edges = [
            ("tenant-edu-dept", "scholarship_db", "portal_app"),
            ("tenant-edu-dept", "scholarship_db", "auth_service"),
            ("tenant-edu-dept", "portal_app", "portal"),
            ("tenant-edu-dept", "office_network", "portal_app"),
            ("tenant-edu-dept", "local_server", "portal_app"),
        ]
        for tid, up, down in edges:
            db.add(DependencyEdge(tenant_id=tid, upstream=up, downstream=down))

        # 5. Baselines for normal operations
        baseline_configs = [
            ("tenant-edu-dept", "scholarship_db", "db.response_ms", 50.0, 5.0, 30),
            ("tenant-edu-dept", "portal_app", "http.response_ms", 300.0, 25.0, 30),
            ("tenant-edu-dept", "local_server", "system.cpu_pct", 40.0, 4.0, 30),
            ("tenant-edu-dept", "local_server", "system.memory_pct", 52.0, 3.0, 30),
            ("tenant-edu-dept", "office_network", "network.latency_ms", 38.0, 3.0, 30),
            ("tenant-edu-dept", "office_network", "network.packet_loss_pct", 0.2, 0.05, 30),
            ("tenant-edu-dept", "auth_service", "auth.failed_logins", 2.0, 1.0, 30),
        ]
        for tid, svc, metric, med, mad, wc in baseline_configs:
            b = db.query(Baseline).filter_by(tenant_id=tid, service=svc, metric=metric).first()
            if not b:
                db.add(Baseline(
                    tenant_id=tid,
                    service=svc,
                    metric=metric,
                    median=med,
                    mad=mad,
                    window_count=wc,
                    updated_at=now
                ))

        # 6. Initial Health States
        initial_health = [
            ("tenant-edu-dept", "Department office network", "Good", "Latency 38 ms, loss 0.2%"),
            ("tenant-edu-dept", "Local department server", "Excellent", "CPU 41%, memory 52%"),
            ("tenant-edu-dept", "Portal application server", "Excellent", "Response 312 ms (within baseline)"),
            ("tenant-edu-dept", "Scholarship database", "Excellent", "Response 48 ms (baseline 50 ms)"),
            ("tenant-edu-dept", "Authentication service", "Excellent", "0 login timeouts (nominal)"),
        ]
        for tid, svc, st, reason in initial_health:
            h = db.query(HealthState).filter_by(tenant_id=tid, service=svc).first()
            if not h:
                db.add(HealthState(tenant_id=tid, service=svc, state=st, reason=reason, computed_at=now))
            else:
                h.state = st
                h.reason = reason
                h.computed_at = now

        # 7. Scenario State
        for tid in ["tenant-edu-dept", "tenant-health-dept"]:
            sc = db.query(ScenarioState).filter_by(tenant_id=tid).first()
            if not sc:
                db.add(ScenarioState(tenant_id=tid, scenario="normal", active=False, started_at=now, saas_outage=False))
            else:
                sc.scenario = "normal"
                sc.active = False
                sc.saas_outage = False

        db.commit()
        print("\n=======================================================")
        print("SEEDING COMPLETE. Collector API Keys (Generated Once):")
        print(f"  Tenant Edu Dept Key:     {plain_key_edu_1}")
        print(f"  Tenant Health Dept Key:  {plain_key_dummy}")
        print("=======================================================\n")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

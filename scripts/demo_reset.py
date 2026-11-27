"""
Demo reset script for CICADA.
Restores normal baseline operations:
1. Resets scenario_state to 'normal' with saas_outage = False.
2. Closes all active alerts and incidents (status = 'Resolved').
3. Restores health states for all 5 services to 'Excellent'.
4. Generates 5 minutes of normal Gaussian baseline metrics.
5. Emits reset signal to local collector if reachable.
"""

import sys
import os
import random
import uuid
import requests
from datetime import datetime, timezone, timedelta

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.database import engine, Base, SessionLocal
from backend.app.models import (
    Tenant,
    ApiKey,
    Collector,
    HealthState,
    Alert,
    Incident,
    Metric,
    ScenarioState,
    RemediationAction
)


def reset_demo():
    print("==================================================")
    print("CICADA Hackathon Demo State Reset")
    print("==================================================")

    db = SessionLocal()
    tenant_id = "tenant-edu-dept"
    now = datetime.now(timezone.utc)

    try:
        # 1. Reset Scenario State
        sc = db.query(ScenarioState).filter_by(tenant_id=tenant_id).first()
        if not sc:
            sc = ScenarioState(tenant_id=tenant_id, scenario="normal", active=False, started_at=now, saas_outage=False)
            db.add(sc)
        else:
            sc.scenario = "normal"
            sc.active = False
            sc.saas_outage = False
            sc.started_at = now
        print("[1/5] Scenario state reset to 'normal' (saas_outage=False)")

        # 2. Close active alerts & incidents
        db.query(Alert).filter_by(tenant_id=tenant_id).update({"state": "resolved"})
        db.query(Incident).filter_by(tenant_id=tenant_id).update({
            "status": "Resolved",
            "resolved_at": now
        })
        print("[2/5] Open alerts and incidents marked as Resolved")

        # 3. Reset Remediation Actions
        remeds = db.query(RemediationAction).filter_by(tenant_id=tenant_id).all()
        for r in remeds:
            r.status = "READY"
            r.approved_by = None
            r.approved_at = None
        print("[3/5] Simulated remediation actions reset to READY")

        # 4. Restore Health States to Excellent
        services = [
            ("Department office network", "Enterprise", "Good", "Latency 38 ms, loss 0.2%"),
            ("Local department server", "Enterprise", "Excellent", "CPU 41%, memory 52%"),
            ("Portal application server", "Cloud", "Excellent", "Response 312 ms (within baseline)"),
            ("Scholarship database", "Cloud", "Excellent", "Response 48 ms (baseline 50 ms)"),
            ("Authentication service", "Cloud", "Excellent", "0 login timeouts (nominal)"),
        ]
        for svc_name, env, state, reason in services:
            h = db.query(HealthState).filter_by(tenant_id=tenant_id, service=svc_name).first()
            if not h:
                h = HealthState(
                    tenant_id=tenant_id,
                    service=svc_name,
                    state=state,
                    reason=reason,
                    computed_at=now
                )
                db.add(h)
            else:
                h.state = state
                h.reason = reason
                h.computed_at = now
        print("[4/5] Service health states restored to Excellent / Nominal baselines")

        # 5. Populate 5 minutes of normal baseline history
        print("[5/5] Synthesizing 5 minutes of normal baseline telemetry points...")
        for i in range(15):
            point_time = now - timedelta(minutes=(15 - i))
            # Normal DB response: ~50 ms
            db.add(Metric(
                tenant_id=tenant_id,
                event_id=f"reset-metric-db-{uuid.uuid4().hex[:8]}",
                payload_id=f"reset-payload-{i:03d}",
                source_id="src_a91f4b2c",
                service="scholarship_db",
                metric="db.response_ms",
                value=round(max(20.0, random.gauss(50.0, 4.0)), 1),
                event_time_utc=point_time,
                source_tz="Asia/Kolkata"
            ))
            # Normal Portal response: ~300 ms
            db.add(Metric(
                tenant_id=tenant_id,
                event_id=f"reset-metric-portal-{uuid.uuid4().hex[:8]}",
                payload_id=f"reset-payload-{i:03d}",
                source_id="src_b82e1c3d",
                service="portal_app",
                metric="http.response_ms",
                value=round(max(150.0, random.gauss(300.0, 15.0)), 1),
                event_time_utc=point_time,
                source_tz="Asia/Kolkata"
            ))

        db.commit()

        # 6. Notify collector if running
        try:
            requests.post("http://localhost:9100/local/scenario", json={"scenario": "normal"}, timeout=0.5)
            print("Successfully notified local collector at :9100")
        except Exception:
            pass

        print("==================================================")
        print("Demo Reset Complete! System ready for demonstration.")
        print("==================================================")

    finally:
        db.close()


if __name__ == "__main__":
    reset_demo()


"""
SaaS Ingestion and Heartbeat API routes.
"""

import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from contracts.models import EgressPayload
from backend.app.database import get_db
from backend.app.auth import authenticate_collector
from backend.app.models import Payload, Metric, Collector, ScenarioState
from backend.app.engine.detect import DetectionEngine
from backend.app.engine.correlate import CorrelationEngine

router = APIRouter(prefix="/v1", tags=["Ingest & Heartbeat"])


@router.post("/ingest")
def ingest_payload(
    payload: EgressPayload,
    auth_data: dict = Depends(authenticate_collector),
    db: Session = Depends(get_db)
):
    total_start = time.perf_counter()

    tenant_id = auth_data["tenant_id"]
    collector_id = auth_data["collector_id"]

    # 1. Check active simulator scenario and SaaS outage
    stage_start = time.perf_counter()

    sc_state = db.query(ScenarioState).filter_by(
        tenant_id=tenant_id
    ).first()

    if sc_state and sc_state.saas_outage:
        raise HTTPException(
            status_code=503,
            detail="SaaS Ingestion Service Outage (Simulated Fallback Active)"
        )

    active_scenario = (
        sc_state.scenario.lower()
        if sc_state and sc_state.active and sc_state.scenario
        else "normal"
    )

    print(
        "[INGEST TIMING] Scenario check:",
        round(time.perf_counter() - stage_start, 3), "seconds"
    )

    # 2. Check for duplicate payload
    stage_start = time.perf_counter()

    existing = db.query(Payload).filter_by(
        tenant_id=tenant_id,
        payload_id=payload.payload_id
    ).first()

    if existing:
        print(
            "[INGEST TIMING] Duplicate payload:",
            round(time.perf_counter() - total_start, 3), "seconds"
        )
        return {
            "accepted": [],
            "duplicate": [payload.payload_id]
        }

    print(
        "[INGEST TIMING] Duplicate check:",
        round(time.perf_counter() - stage_start, 3), "seconds"
    )

    now = datetime.now(timezone.utc)

    sent_at_dt = datetime.fromisoformat(
        payload.sent_at_utc.replace("Z", "+00:00")
    )

    # 3. Insert payload record
    stage_start = time.perf_counter()

    payload_record = Payload(
        tenant_id=tenant_id,
        payload_id=payload.payload_id,
        collector_id=collector_id,
        sent_at=sent_at_dt,
        received_at=now,
        payload_sha256=payload.payload_sha256,
        attempt=payload.attempt,
        event_count=len(payload.events)
    )

    db.add(payload_record)

    # 4. Check existing event IDs in ONE query
    event_ids = [ev.event_id for ev in payload.events]

    existing_event_ids = set()

    if event_ids:
        existing_event_ids = {
            row[0]
            for row in db.query(Metric.event_id).filter(
                Metric.tenant_id == tenant_id,
                Metric.event_id.in_(event_ids)
            ).all()
        }

    # 5. Insert only new metrics and apply simulator effects
    for ev in payload.events:
        if ev.event_id not in existing_event_ids:
            ev_time_dt = datetime.fromisoformat(
                ev.event_time_utc.replace("Z", "+00:00")
            )

            metric_value = ev.value

            # Simulate CPU overload
            if (
                "cpu" in active_scenario
                and ev.metric == "system.cpu_pct"
            ):
                metric_value = max(float(ev.value), 95.0)

            # Simulate database overload
            elif (
                ("database" in active_scenario or "db" in active_scenario)
                and ev.metric == "db.response_ms"
            ):
                metric_value = max(float(ev.value), 5000.0)

            metric_record = Metric(
                tenant_id=tenant_id,
                event_id=ev.event_id,
                payload_id=payload.payload_id,
                source_id=ev.source_id,
                service=ev.service,
                metric=ev.metric,
                value=metric_value,
                event_time_utc=ev_time_dt,
                source_tz=ev.source_tz
            )

            db.add(metric_record)

    # Save payload and metrics
    db.commit()

    print(
        "[INGEST TIMING] Database insert and commit:",
        round(time.perf_counter() - stage_start, 3), "seconds"
    )

    # 6. Run detection
    stage_start = time.perf_counter()

    det_engine = DetectionEngine(
        db=db,
        tenant_id=tenant_id
    )

    det_engine.evaluate_recent_window()
    det_engine.update_health_states()

    print(
        "[INGEST TIMING] Detection:",
        round(time.perf_counter() - stage_start, 3), "seconds"
    )

    # 7. Run correlation
    stage_start = time.perf_counter()

    corr_engine = CorrelationEngine(
        db=db,
        tenant_id=tenant_id
    )

    corr_engine.correlate_open_alerts()

    print(
        "[INGEST TIMING] Correlation:",
        round(time.perf_counter() - stage_start, 3), "seconds"
    )

    print(
        "[INGEST TIMING] TOTAL:",
        round(time.perf_counter() - total_start, 3), "seconds"
    )

    return {
        "accepted": [payload.payload_id],
        "duplicate": []
    }


@router.post("/heartbeat")
def collector_heartbeat(
    heartbeat_data: dict,
    auth_data: dict = Depends(authenticate_collector),
    db: Session = Depends(get_db)
):
    tenant_id = auth_data["tenant_id"]
    collector_id = auth_data["collector_id"]
    now = datetime.now(timezone.utc)

    # Upsert collector
    c = db.query(Collector).filter_by(
        collector_id=collector_id
    ).first()

    if not c:
        c = Collector(
            collector_id=collector_id,
            tenant_id=tenant_id,
            status="online",
            last_seen=now,
            version=heartbeat_data.get("version", "0.3.1"),
            policy_version=heartbeat_data.get("policy_version", "v1"),
            buffer_depth=heartbeat_data.get("buffer_depth", 0)
        )
        db.add(c)

    else:
        c.last_seen = now

        c.status = (
            "buffering"
            if heartbeat_data.get("buffer_depth", 0) > 0
            else "online"
        )

        c.version = heartbeat_data.get("version", c.version)
        c.policy_version = heartbeat_data.get(
            "policy_version", c.policy_version
        )
        c.buffer_depth = heartbeat_data.get(
            "buffer_depth", c.buffer_depth
        )

    db.commit()

    # Return active scenario commands
    sc = db.query(ScenarioState).filter_by(
        tenant_id=tenant_id
    ).first()

    active_sc = sc.scenario if sc and sc.active else "normal"
    outage = sc.saas_outage if sc else False

    return {
        "status": "ack",
        "active_scenario": active_sc,
        "saas_outage": outage
    }

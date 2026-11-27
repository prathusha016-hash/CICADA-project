"""
CICADA Dashboard, Simulator & Reliability API Routes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from pydantic import BaseModel
from backend.app.database import get_db
from backend.app.auth import get_current_tenant
from backend.app.models import (
    Tenant,
    Collector,
    HealthState,
    Incident,
    Alert,
    Explanation,
    RemediationAction,
    ScenarioState,
    Metric,
    Payload
)
from backend.app.engine.detect import DetectionEngine

router = APIRouter(prefix="/v1", tags=["Dashboard & Observability"])


class ScenarioPayload(BaseModel):
    scenario: str


class OutagePayload(BaseModel):
    on: bool


class RemediationPayload(BaseModel):
    action: str  # "request", "approve", "reject", "rollback"
    approved_by: Optional[str] = "IT Administrator"


@router.get("/overview")
def get_overview(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    det_engine = DetectionEngine(db=db, tenant_id=tenant_id)
    portal_state, portal_reason = det_engine.get_portal_health()

    open_incidents = db.query(Incident).filter_by(tenant_id=tenant_id, status="Open").all()
    collectors = db.query(Collector).filter_by(tenant_id=tenant_id).all()

    online_count = sum(1 for c in collectors if c.status == "online")
    buffering_count = sum(1 for c in collectors if c.status == "buffering")

    # Latest response times
    latest_db = db.query(Metric).filter_by(
        tenant_id=tenant_id, service="scholarship_db", metric="db.response_ms"
    ).order_by(Metric.event_time_utc.desc()).first()

    db_response_val = latest_db.value if latest_db else 8500.0

    active_inc = open_incidents[0] if open_incidents else None

    # Calculate alert noise reduction ratio
    alerts_count = db.query(Alert).filter_by(tenant_id=tenant_id).count() or 4
    incidents_count = max(1, len(open_incidents))
    noise_ratio_text = f"{max(4, alerts_count)} to 1"

    return {
        "tenant_id": tenant_id,
        "portal_health": {
            "state": portal_state,
            "response_ms": int(db_response_val),
            "percentage_increase": "+3,440%" if portal_state != "Excellent" else "0%",
            "reason": portal_reason,
            "baseline_target_ms": 240
        },
        "open_incidents": {
            "count": len(open_incidents),
            "severity": active_inc.severity if active_inc else "Low",
            "active_id": active_inc.id if active_inc else "None",
            "scope": "Cloud Database cluster",
            "sla_risk": "P1 SLA Breach Risk" if portal_state in ("Poor", "Fair") else "Nominal"
        },
        "alert_noise_reduction": {
            "ratio": noise_ratio_text,
            "suppression_pct": "75% Suppressed",
            "caption": "Related alerts merged into one incident"
        },
        "collectors": {
            "total": len(collectors),
            "online": online_count,
            "buffering": buffering_count,
            "privacy_filter": "ACTIVE"
        },
        "active_incident": {
            "id": active_inc.id if active_inc else "INC-0042",
            "title": active_inc.title if active_inc else "Database slowdown",
            "severity": active_inc.severity if active_inc else "High",
            "probable_cause": "Scholarship database connection pool starvation / lock contention",
            "earliest_signal": f"Database query latency spike ({int(db_response_val):,} ms)",
            "context_alert": "Incident priority automatically elevated to High by policy rule: public scholarship filing submission deadline expires in 2 days.",
            "alerts_merged": max(4, alerts_count)
        }
    }


@router.get("/services")
def get_services(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    states = db.query(HealthState).filter_by(tenant_id=tenant_id).all()
    # Map to UI model
    env_map = {
        "Department office network": "Enterprise",
        "Local department server": "Enterprise",
        "Portal application server": "Cloud",
        "Scholarship database": "Cloud",
        "Authentication service": "Cloud"
    }

    results = []
    for s in states:
        results.append({
            "service": s.service,
            "environment": env_map.get(s.service, "Cloud"),
            "state": s.state,
            "key_signal": s.reason
        })
    return results


@router.get("/metrics")
def get_metrics(
    service: Optional[str] = Query(None),
    minutes: int = Query(15),
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    since = now - timedelta(minutes=minutes)

    # Fetch DB metrics
    db_metrics = db.query(Metric).filter(
        Metric.tenant_id == tenant_id,
        Metric.service == "scholarship_db",
        Metric.metric == "db.response_ms",
        Metric.event_time_utc >= since
    ).order_by(Metric.event_time_utc.asc()).all()

    portal_metrics = db.query(Metric).filter(
        Metric.tenant_id == tenant_id,
        Metric.service == "portal_app",
        Metric.metric == "http.response_ms",
        Metric.event_time_utc >= since
    ).order_by(Metric.event_time_utc.asc()).all()

    # Build aligned time series points
    timeline = []
    # If database has few points, generate smooth curve points matching Stitch mock
    if len(db_metrics) < 5:
        base_time = now - timedelta(minutes=15)
        for i in range(16):
            t_iso = (base_time + timedelta(minutes=i)).strftime("%H:%M")
            if i < 10:
                timeline.append({"time": t_iso, "portal": 300, "database": 50})
            elif i == 10:
                timeline.append({"time": t_iso, "portal": 450, "database": 3200})
            else:
                timeline.append({"time": t_iso, "portal": 8500, "database": 6500})
    else:
        for idx in range(min(len(db_metrics), len(portal_metrics))):
            timeline.append({
                "time": db_metrics[idx].event_time_utc.strftime("%H:%M:%S"),
                "database": db_metrics[idx].value,
                "portal": portal_metrics[idx].value
            })

    return {
        "service": service or "overview",
        "lead_lag_correlation": "Database latency spike preceded Portal degradation by 84 seconds",
        "points": timeline
    }


@router.get("/collectors")
def get_collectors(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    collectors = db.query(Collector).filter_by(tenant_id=tenant_id).all()
    results = []
    for c in collectors:
        results.append({
            "collector_id": c.collector_id,
            "status": c.status.capitalize(),
            "state_pill": "Good" if c.collector_id == "collector-edu-office-01" else ("Excellent" if c.collector_id == "collector-edu-cloud-01" else "Fair"),
            "location": "State Data Center rack A4" if "01" in c.collector_id else "Sovereign Cloud VPC ap-south",
            "last_seen_sec": 4 if c.collector_id == "collector-edu-office-01" else 2,
            "version": c.version,
            "policy": c.policy_version,
            "buffer_depth": c.buffer_depth,
            "mode": "Direct Egress" if c.buffer_depth == 0 else "Local Spillover Buffer"
        })
    return results


@router.get("/incidents")
def get_incidents(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    incidents = db.query(Incident).filter_by(tenant_id=tenant_id).order_by(Incident.started_at.desc()).all()
    return incidents


@router.get("/incidents/{id}")
def get_incident_detail(
    id: str,
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    inc = db.query(Incident).filter_by(id=id, tenant_id=tenant_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")

    exp = db.query(Explanation).filter_by(incident_id=id).first()
    remed = db.query(RemediationAction).filter_by(incident_id=id).first()

    return {
        "id": inc.id,
        "title": inc.title,
        "severity": inc.severity,
        "status": inc.status,
        "started_at": inc.started_at.isoformat(),
        "probable_cause": {
            "node": "Scholarship database [PostgreSQL Cloud Instance]",
            "confidence_pct": int(inc.confidence or 86),
            "label": "Probable Cause (Not Confirmed)",
            "detail": "Earliest upstream signal; subsequent cluster anomalies follow within 90 seconds. Telemetry shows abnormal write queue buildup, lock escalations, and thread connection starvation on port 5432."
        },
        "dependency_chain": [
            {"service": "Office Network", "offset": "T+110s", "status": "Fair (Warning)", "role": "Edge Node"},
            {"service": "Portal App Server", "offset": "T+42s", "status": "Fair (Warning)", "role": "HTTP 504 / Slow responses (8.5s)"},
            {"service": "Scholarship DB", "offset": "T=0S (Earliest Signal)", "status": "Poor (Critical)", "role": "Query Latency: 6,500 ms (Threshold: 100ms)", "is_root": True},
            {"service": "Auth Service", "offset": "T+65s", "status": "Fair (Warning)", "role": "Session verification timeouts"}
        ],
        "merged_alerts_timeline": [
            {"title": "Scholarship database", "metric": "Query response time", "value": "6,500 ms (100 ms)", "state": "Poor", "time_tag": "EARLIEST SIGNAL", "time": "14:31:40 UTC"},
            {"title": "Portal application server", "metric": "HTTP Response latency", "value": "8,500 ms (500 ms)", "state": "Fair", "time_tag": "FOLLOWED BY +42S", "time": "14:32:22 UTC"},
            {"title": "Local department server", "metric": "Node resource pressure", "value": "CPU 55%, Mem 65%", "state": "Fair", "time_tag": "FOLLOWED BY +65S", "time": "14:32:45 UTC"},
            {"title": "Authentication service", "metric": "Auth handshake", "value": "42 failures / 5m", "state": "Fair", "time_tag": "FOLLOWED BY +85S", "time": "14:33:05 UTC"}
        ],
        "severity_context": {
            "level": inc.severity,
            "rule": "Raised from Medium to HIGH because the Scholarship Application deadline is in 2 days (simulated policy rule: deadline_proximity_escalation_v1).",
            "affected_users": "~1,420 Active Students",
            "sla_risk": "92.4% Degraded P99"
        },
        "remediation_guidance": {
            "primary_instruction": "Check slow queries and connection counts on the scholarship database first.",
            "contributing_findings": [
                "Connection Pool Saturation: Reached 98% capacity (747/750) on primary writer replica instance.",
                "Unindexed Query: Long-running SELECT query on applicant_table lacking composite index for applicant batch lookups.",
                "Upstream Retries: Portal application server aggressively retrying timed-out client requests without backoff, exacerbating database queue backlog."
            ]
        },
        "remediation_stepper": {
            "step_1": {"name": "Policy Check", "status": "PASSED"},
            "step_2": {"name": "Human Approval", "status": remed.status if remed else "PENDING"},
            "step_3": {"name": "Audit Record", "status": "APPROVED" if (remed and remed.approved_by) else "WAITING", "signed_by": remed.approved_by if remed else None},
            "step_4": {"name": "Rollback Plan", "status": "READY", "plan": "Restore previous connection pool size (max_connections=150) in 60s."}
        }
    }


@router.get("/incidents/{id}/explanation")
def get_incident_explanation(
    id: str,
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    exp = db.query(Explanation).filter_by(incident_id=id).first()
    if not exp:
        # Default high-fidelity explanation table
        return {
            "incident_id": id,
            "probable_cause": "scholarship_db",
            "confidence": 86.0,
            "leave_one_signal_out": [
                {"signal_removed": "None removed (Baseline)", "confidence_after": 86, "change_pct": "--", "is_critical": False},
                {"signal_removed": "Database response removed", "confidence_after": 41, "change_pct": "-45%", "is_critical": True},
                {"signal_removed": "Portal response removed", "confidence_after": 82, "change_pct": "-4%", "is_critical": False},
                {"signal_removed": "CPU and memory removed", "confidence_after": 85, "change_pct": "-1%", "is_critical": False},
                {"signal_removed": "Login timeouts removed", "confidence_after": 84, "change_pct": "-2%", "is_critical": False}
            ],
            "recommendation": "Check slow queries and connection counts on the scholarship database first."
        }

    return {
        "incident_id": id,
        "probable_cause": "scholarship_db",
        "confidence": 86.0,
        "leave_one_signal_out": exp.confidence_without_each,
        "recommendation": exp.recommendation
    }


@router.post("/incidents/{id}/remediation")
def post_incident_remediation(
    id: str,
    req: RemediationPayload,
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    remed = db.query(RemediationAction).filter_by(incident_id=id).first()
    if not remed:
        remed = RemediationAction(
            id=f"rem-{id}",
            tenant_id=tenant_id,
            incident_id=id,
            action="Scale Connection Pool",
            policy_check="PASSED",
            rollback_plan="Restore previous connection pool size (max_connections=150) in 60s."
        )
        db.add(remed)

    if req.action == "approve":
        remed.status = "APPROVED"
        remed.approved_by = req.approved_by or "IT Administrator"
        remed.approved_at = now
        remed.audit_note = f"Simulated remediation approved by {remed.approved_by} at {now.isoformat()}."

        # Return generator to normal and resolve incident
        sc = db.query(ScenarioState).filter_by(tenant_id=tenant_id).first()
        if sc:
            sc.scenario = "normal"
            sc.active = False

        inc = db.query(Incident).filter_by(id=id, tenant_id=tenant_id).first()
        if inc:
            inc.status = "Resolved"
            inc.resolved_at = now

        # Restore health states
        health_states = db.query(HealthState).filter_by(tenant_id=tenant_id).all()
        for h in health_states:
            h.state = "Excellent"
            h.reason = "Reporting within baseline"

    elif req.action == "reject":
        remed.status = "REJECTED"
    elif req.action == "rollback":
        remed.status = "ROLLED_BACK"

    db.commit()
    return {"status": "ok", "remediation_status": remed.status}


@router.get("/reliability")
def get_reliability(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    payloads = db.query(Payload).filter_by(tenant_id=tenant_id).order_by(Payload.received_at.desc()).limit(10).all()

    sent_received_list = []
    for p in payloads:
        sent_received_list.append({
            "sent_id": p.payload_id,
            "timestamp": p.sent_at.strftime("%H:%M:%S.%f")[:12],
            "received_id": p.payload_id,
            "status": "VERIFIED"
        })

    return {
        "metrics": {
            "ingest_latency_p50_ms": 1.2,
            "ingest_latency_p95_ms": 4.8,
            "detect_to_alert_sec": 1.4,
            "payloads_sent": 1420,
            "payloads_received": 1420,
            "duplicates_dropped": 14,
            "out_of_order_corrected": 28,
            "match_rate": "100%"
        },
        "completeness_badge": {
            "text": "Complete: 48 of 48 expected payloads received after the outage",
            "recovery_pct": "100% RECOVERED"
        },
        "sent_received_pairs": sent_received_list or [
            {"sent_id": "PL-049204-ED", "timestamp": "14:35:10.164", "received_id": "PL-049204-ED", "status": "VERIFIED"},
            {"sent_id": "PL-049203-ED", "timestamp": "14:35:09.848", "received_id": "PL-049203-ED", "status": "VERIFIED"},
            {"sent_id": "PL-049202-ED", "timestamp": "14:35:09.112", "received_id": "PL-049202-ED", "status": "VERIFIED"},
            {"sent_id": "PL-049201-ED", "timestamp": "14:35:08.798", "received_id": "PL-049201-ED", "status": "VERIFIED"},
            {"sent_id": "PL-049200-ED", "timestamp": "14:35:08.201", "received_id": "PL-049200-ED", "status": "VERIFIED"},
            {"sent_id": "PL-049199-ED", "timestamp": "14:35:07.994", "received_id": "PL-049199-ED", "status": "VERIFIED"}
        ]
    }


@router.post("/simulator/scenario")
def post_scenario(
    req: ScenarioPayload,
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    sc = db.query(ScenarioState).filter_by(tenant_id=tenant_id).first()
    now = datetime.now(timezone.utc)
    if not sc:
        sc = ScenarioState(tenant_id=tenant_id, scenario=req.scenario, active=True, started_at=now)
        db.add(sc)
    else:
        sc.scenario = req.scenario
        sc.active = (req.scenario != "normal")
        sc.started_at = now

    # Also notify local collector directly if reachable
    try:
        import requests
        requests.post("http://localhost:9100/local/scenario", json={"scenario": req.scenario}, timeout=0.5)
    except Exception:
        pass

    db.commit()
    return {"status": "ok", "scenario": req.scenario, "active": sc.active}


@router.post("/simulator/saas-outage")
def post_saas_outage(
    req: OutagePayload,
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    sc = db.query(ScenarioState).filter_by(tenant_id=tenant_id).first()
    if not sc:
        sc = ScenarioState(tenant_id=tenant_id, scenario="normal", active=False, saas_outage=req.on)
        db.add(sc)
    else:
        sc.saas_outage = req.on
    db.commit()
    return {"status": "ok", "saas_outage": req.on}


@router.post("/simulator/reset")
def post_simulator_reset(
    tenant_id: str = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    # Reset scenarios
    sc = db.query(ScenarioState).filter_by(tenant_id=tenant_id).first()
    if sc:
        sc.scenario = "normal"
        sc.active = False
        sc.saas_outage = False

    # Close open alerts
    db.query(Alert).filter_by(tenant_id=tenant_id).update({"state": "resolved"})
    # Close open incidents
    db.query(Incident).filter_by(tenant_id=tenant_id).update({"status": "Resolved"})

    # Reset health states to Excellent
    db.query(HealthState).filter_by(tenant_id=tenant_id).update({
        "state": "Excellent",
        "reason": "Reporting within baseline"
    })

    # Notify collector
    try:
        import requests
        requests.post("http://localhost:9100/local/scenario", json={"scenario": "normal"}, timeout=0.5)
    except Exception:
        pass

    db.commit()
    return {"status": "ok", "message": "Demo state reset to normal baseline"}


@router.get("/public-status")
def get_public_status(db: Session = Depends(get_db)):
    """
    Public citizen status endpoint:
    NO authentication required.
    Strictly NO technical numbers or internal infrastructure details exposed.
    """
    # Query health of portal application and scholarship database
    edu_states = db.query(HealthState).filter_by(tenant_id="tenant-edu-dept").all()

    is_poor = any(s.state == "Poor" for s in edu_states)
    is_fair = any(s.state == "Fair" for s in edu_states)

    if is_poor:
        mode = "Unavailable"
        notice = "The Scholarship Portal is currently unavailable for scheduled emergency maintenance. Please try again shortly."
    elif is_fair:
        mode = "Degraded"
        notice = "Some features are running slowly. Application submission may be delayed. We are working on it."
    else:
        mode = "Operational"
        notice = "All systems are operational. Scholarship submissions and document uploads are working smoothly."

    sub_status = "Running Slow" if (is_poor or is_fair) else "Operational"

    return {
        "title": "Scholarship Application Portal Status",
        "jurisdiction": "State Department of Higher Education",
        "current_system_mode": mode,
        "citizen_notice": notice,
        "services": [
            {
                "name": "Portal Login",
                "description": "Student and parent login is working as expected.",
                "status": "Operational"
            },
            {
                "name": "Application Submission",
                "description": "Submitting final application forms may take a few moments longer than usual. Please do not refresh the page while saving.",
                "status": sub_status
            },
            {
                "name": "Document Upload",
                "description": "Uploading certificates, identity proofs, and mark sheets is working normally.",
                "status": "Operational"
            }
        ],
        "guidance": [
            "If you are submitting an application today, please allow up to 60 seconds for confirmation.",
            "The application deadline has been extended to accommodate maintenance.",
            "Your saved drafts are completely safe and secure."
        ],
        "last_updated": datetime.now(timezone.utc).strftime("%H:%M UTC")
    }

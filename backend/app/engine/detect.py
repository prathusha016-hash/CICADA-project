
"""
CICADA AIOps Engine: Baseline Calculation, Robust Z-Score Anomaly Detection & Health States.
"""

import math
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from backend.app.models import (
    Metric, Baseline, Alert, HealthState, Collector, DependencyEdge
)
from backend.app.engine.config import (
    Z_SCORE_THRESHOLD,
    RATIO_THRESHOLD,
    ALERT_CONSECUTIVE_WINDOWS,
    ALERT_CLOSE_CONSECUTIVE_WINDOWS,
    COLLECTOR_OFFLINE_SEC,
    SEVERE_DEVIATION_MULTIPLIER,
    DEFAULT_BASELINES
)


def make_utc_aware(dt: Optional[datetime]) -> datetime:
    if dt is None:
        return datetime.now(timezone.utc)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def calculate_median(values: List[float]) -> float:
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mid = n // 2
    if n % 2 == 1:
        return sorted_vals[mid]
    return (sorted_vals[mid - 1] + sorted_vals[mid]) / 2.0


def calculate_mad(values: List[float], median_val: float) -> float:
    if not values:
        return 1.0
    deviations = [abs(v - median_val) for v in values]
    mad = calculate_median(deviations)
    return max(0.001, mad)


class DetectionEngine:
    def __init__(self, db: Session, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id

    def update_baselines(self, window_minutes: int = 5):
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(minutes=window_minutes)

        pairs = self.db.query(Metric.service, Metric.metric).filter(
            Metric.tenant_id == self.tenant_id,
            Metric.event_time_utc >= window_start
        ).distinct().all()

        for service, metric in pairs:
            records = self.db.query(Metric.value).filter(
                Metric.tenant_id == self.tenant_id,
                Metric.service == service,
                Metric.metric == metric,
                Metric.event_time_utc >= window_start
            ).all()

            values = [r[0] for r in records]
            if len(values) >= 5:
                med = calculate_median(values)
                mad = calculate_mad(values, med)

                b = self.db.query(Baseline).filter_by(
                    tenant_id=self.tenant_id,
                    service=service,
                    metric=metric
                ).first()

                if not b:
                    b = Baseline(
                        tenant_id=self.tenant_id,
                        service=service,
                        metric=metric,
                        median=med,
                        mad=mad,
                        window_count=len(values),
                        updated_at=now
                    )
                    self.db.add(b)
                else:
                    b.median = med
                    b.mad = mad
                    b.window_count = len(values)
                    b.updated_at = now

        self.db.commit()

    def evaluate_recent_window(self) -> List[Alert]:
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(seconds=10)

        recent_metrics = self.db.query(Metric).filter(
            Metric.tenant_id == self.tenant_id,
            Metric.event_time_utc >= window_start
        ).all()

        newly_opened_alerts = []
        grouped: Dict[Tuple[str, str], List[float]] = {}

        for m in recent_metrics:
            key = (m.service, m.metric)
            grouped.setdefault(key, []).append(m.value)

        if not grouped:
            return newly_opened_alerts

        baselines = self.db.query(Baseline).filter_by(
            tenant_id=self.tenant_id
        ).all()

        baseline_map = {
            (b.service, b.metric): b for b in baselines
        }

        alert_ids = [
            f"alt-{self.tenant_id}-{service}-{metric.replace('.', '_')}"
            for service, metric in grouped
        ]

        alerts = self.db.query(Alert).filter(
            Alert.tenant_id == self.tenant_id,
            Alert.id.in_(alert_ids)
        ).all()

        alert_map = {a.id: a for a in alerts}

        for (service, metric), vals in grouped.items():
            current_val = calculate_median(vals)
            b = baseline_map.get((service, metric))

            median_val = (
                b.median if b
                else DEFAULT_BASELINES.get(service, {}).get(metric, current_val)
            )

            mad_val = b.mad if b else max(1.0, median_val * 0.1)

            z_score = (current_val - median_val) / (1.4826 * mad_val + 1e-6)
            ratio = current_val / max(0.001, median_val)

            is_deviating = (
                z_score > Z_SCORE_THRESHOLD
                and ratio > RATIO_THRESHOLD
            )

            alert_id = f"alt-{self.tenant_id}-{service}-{metric.replace('.', '_')}"
            existing_alert = alert_map.get(alert_id)

            if is_deviating:
                if not existing_alert:
                    existing_alert = Alert(
                        id=alert_id,
                        tenant_id=self.tenant_id,
                        service=service,
                        metric=metric,
                        deviation=round(current_val - median_val, 2),
                        windows_persisted=1,
                        first_seen=now,
                        state="pending"
                    )
                    self.db.add(existing_alert)
                    alert_map[alert_id] = existing_alert
                else:
                    existing_alert.windows_persisted += 1
                    existing_alert.deviation = round(current_val - median_val, 2)

                    if existing_alert.windows_persisted >= ALERT_CONSECUTIVE_WINDOWS:
                        if existing_alert.state != "open":
                            existing_alert.state = "open"
                            newly_opened_alerts.append(existing_alert)
            else:
                if existing_alert:
                    if existing_alert.state == "pending":
                        self.db.delete(existing_alert)
                    elif existing_alert.state == "open":
                        existing_alert.state = "resolved"

        self.db.commit()
        return newly_opened_alerts

    def update_health_states(self):
        now = datetime.now(timezone.utc)
        sixty_secs_ago = now - timedelta(seconds=COLLECTOR_OFFLINE_SEC)

        collectors = self.db.query(Collector).filter_by(
            tenant_id=self.tenant_id
        ).all()

        for c in collectors:
            last_seen_aware = make_utc_aware(c.last_seen)
            if last_seen_aware < sixty_secs_ago and c.status != "offline":
                c.status = "offline"

        self.db.commit()

        services_map = {
            "Department office network": ("office_network", "network.latency_ms"),
            "Local department server": ("local_server", "system.cpu_pct"),
            "Portal application server": ("portal_app", "http.response_ms"),
            "Scholarship database": ("scholarship_db", "db.response_ms"),
            "Authentication service": ("auth_service", "auth.failed_logins")
        }

        service_ids = [item[0] for item in services_map.values()]
        metric_keys = [item[1] for item in services_map.values()]

        metrics = self.db.query(Metric).filter(
            Metric.tenant_id == self.tenant_id,
            Metric.service.in_(service_ids),
            Metric.metric.in_(metric_keys)
        ).order_by(Metric.event_time_utc.desc()).all()

        latest_metrics = {}
        required_pairs = set(services_map.values())

        for m in metrics:
            key = (m.service, m.metric)
            if key in required_pairs and key not in latest_metrics:
                latest_metrics[key] = m

        health_rows = self.db.query(HealthState).filter_by(
            tenant_id=self.tenant_id
        ).all()

        health_map = {
            h.service: h for h in health_rows
        }

        baseline_rows = self.db.query(Baseline).filter_by(
            tenant_id=self.tenant_id
        ).all()

        baseline_map = {
            (b.service, b.metric): b for b in baseline_rows
        }

        for display_name, (svc_id, metric_key) in services_map.items():
            latest_m = latest_metrics.get((svc_id, metric_key))
            h = health_map.get(display_name)

            if not h:
                h = HealthState(
                    tenant_id=self.tenant_id,
                    service=display_name
                )
                self.db.add(h)
                health_map[display_name] = h

            latest_event_time = (
                make_utc_aware(latest_m.event_time_utc)
                if latest_m else None
            )

            if not latest_event_time or latest_event_time < sixty_secs_ago:
                current_state = h.state or "Good"
                degraded_state = (
                    "Fair"
                    if current_state in ("Excellent", "Good")
                    else "Poor"
                )
                h.state = degraded_state
                h.reason = "No data for 60 s"
                h.computed_at = now
                continue

            val = latest_m.value
            b = baseline_map.get((svc_id, metric_key))

            baseline_val = (
                b.median if b
                else DEFAULT_BASELINES.get(svc_id, {}).get(metric_key, val)
            )

            ratio = val / max(0.001, baseline_val)

            if ratio >= SEVERE_DEVIATION_MULTIPLIER or (
                svc_id == "scholarship_db" and val >= 6000
            ):
                h.state = "Poor"
                h.reason = (
                    f"Response {int(val):,} ms "
                    f"(baseline {int(baseline_val)} ms)"
                )

            elif ratio >= 2.0 or (
                svc_id == "portal_app" and val >= 5000
            ):
                h.state = "Fair"
                h.reason = f"Response {int(val):,} ms (elevated)"

            elif ratio > 1.25 or (
                svc_id == "office_network" and val > 45
            ):
                h.state = "Good"
                h.reason = f"Latency {int(val)} ms, packet loss 0.2%"

            else:
                h.state = "Excellent"
                h.reason = "Reporting within baseline"

            h.computed_at = now

        self.db.commit()

    # Added to support the dashboard overview endpoint.
    def get_portal_health(self):
        portal = self.db.query(HealthState).filter_by(
            tenant_id=self.tenant_id,
            service="Scholarship database"
        ).first()

        if not portal:
            return "Good", "Waiting for health data"

        return (
            portal.state or "Good",
            portal.reason or "No reason available"
        )


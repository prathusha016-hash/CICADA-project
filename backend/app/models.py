"""
SQLAlchemy 2 models for CICADA Central SaaS Database.
Enforces multi-tenancy, SHA-256 key hashing, UTC timestamptz, and unique constraints.
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    UniqueConstraint,
    Index
)
from backend.app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(String, primary_key=True)  # e.g. "tenant-edu-dept"
    name = Column(String, nullable=False)
    region = Column(String, default="ap-south")
    deadline_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class ApiKey(Base):
    __tablename__ = "api_keys"

    key_hash = Column(String, primary_key=True)  # SHA-256 of plain API key
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    collector_id = Column(String, nullable=False)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        Index("idx_api_keys_tenant", "tenant_id"),
    )


class Collector(Base):
    __tablename__ = "collectors"

    collector_id = Column(String, primary_key=True)  # e.g. "collector-edu-office-01"
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    status = Column(String, default="online")  # "online", "buffering", "offline"
    last_seen = Column(DateTime(timezone=True), default=utc_now)
    version = Column(String, default="0.3.1")
    policy_version = Column(String, default="v1")
    buffer_depth = Column(Integer, default=0)

    __table_args__ = (
        Index("idx_collectors_tenant", "tenant_id"),
    )


class Payload(Base):
    __tablename__ = "payloads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    payload_id = Column(String, nullable=False)
    collector_id = Column(String, nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=False)
    received_at = Column(DateTime(timezone=True), default=utc_now)
    payload_sha256 = Column(String, nullable=False)
    attempt = Column(Integer, default=1)
    event_count = Column(Integer, default=0)

    __table_args__ = (
        UniqueConstraint("tenant_id", "payload_id", name="uq_tenant_payload"),
        Index("idx_payloads_tenant_received", "tenant_id", "received_at"),
    )


class Metric(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    event_id = Column(String, nullable=False)
    payload_id = Column(String, nullable=False)
    source_id = Column(String, nullable=False)
    service = Column(String, nullable=False)
    metric = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    event_time_utc = Column(DateTime(timezone=True), nullable=False)
    source_tz = Column(String, default="Asia/Kolkata")

    __table_args__ = (
        UniqueConstraint("tenant_id", "event_id", name="uq_tenant_event"),
        Index("idx_metrics_service_time", "tenant_id", "service", "event_time_utc"),
    )


class DependencyEdge(Base):
    __tablename__ = "dependency_edges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    upstream = Column(String, nullable=False)
    downstream = Column(String, nullable=False)

    __table_args__ = (
        Index("idx_dependency_tenant", "tenant_id"),
    )


class Baseline(Base):
    __tablename__ = "baselines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    service = Column(String, nullable=False)
    metric = Column(String, nullable=False)
    median = Column(Float, nullable=False)
    mad = Column(Float, nullable=False)
    window_count = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        Index("idx_baselines_tenant_svc_metric", "tenant_id", "service", "metric"),
    )


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String, primary_key=True)  # UUID or deterministic alert ID
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    service = Column(String, nullable=False)
    metric = Column(String, nullable=False)
    deviation = Column(Float, nullable=False)
    windows_persisted = Column(Integer, default=1)
    first_seen = Column(DateTime(timezone=True), default=utc_now)
    state = Column(String, default="open")  # "open", "resolved"

    __table_args__ = (
        Index("idx_alerts_tenant_state", "tenant_id", "state"),
    )


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String, primary_key=True)  # e.g. "INC-0042"
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    title = Column(String, nullable=False)
    severity = Column(String, default="Medium")  # "Low", "Medium", "High"
    probable_cause_service = Column(String, nullable=False)
    confidence = Column(Float, default=0.0)
    started_at = Column(DateTime(timezone=True), default=utc_now)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    alert_count = Column(Integer, default=1)
    deadline_boost = Column(Boolean, default=False)
    status = Column(String, default="Open")  # "Open", "Investigating", "Resolved"

    __table_args__ = (
        Index("idx_incidents_tenant_status", "tenant_id", "status"),
    )


class IncidentAlert(Base):
    __tablename__ = "incident_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(String, ForeignKey("incidents.id"), nullable=False)
    alert_id = Column(String, ForeignKey("alerts.id"), nullable=False)


class Explanation(Base):
    __tablename__ = "explanations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(String, ForeignKey("incidents.id"), nullable=False)
    contributing_signals = Column(JSON, nullable=False)
    confidence_without_each = Column(JSON, nullable=False)
    recommendation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class HealthState(Base):
    __tablename__ = "health_states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    service = Column(String, nullable=False)
    state = Column(String, default="Excellent")  # "Excellent", "Good", "Fair", "Poor"
    reason = Column(String, default="Within baseline")
    computed_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        Index("idx_health_tenant_service", "tenant_id", "service"),
    )


class RemediationAction(Base):
    __tablename__ = "remediation_actions"

    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    incident_id = Column(String, ForeignKey("incidents.id"), nullable=False)
    action = Column(String, nullable=False)
    policy_check = Column(String, default="PASSED")
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    audit_note = Column(Text, nullable=True)
    rollback_plan = Column(Text, nullable=False)
    status = Column(String, default="READY")  # "READY", "PENDING", "APPROVED", "REJECTED", "ROLLED_BACK"


class ScenarioState(Base):
    __tablename__ = "scenario_state"

    tenant_id = Column(String, ForeignKey("tenants.id"), primary_key=True)
    scenario = Column(String, default="normal")
    active = Column(Boolean, default=False)
    started_at = Column(DateTime(timezone=True), default=utc_now)
    saas_outage = Column(Boolean, default=False)


class QuarantineLog(Base):
    """
    Leak Guard local audit log.
    NOTE: Actual secret / PII string is strictly NEVER stored.
    """
    __tablename__ = "quarantine_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    collector_id = Column(String, nullable=False)
    pattern_type = Column(String, nullable=False)  # "Password", "Aadhaar / 12-digit ID", "Bank account / IFSC", "Private key header"
    detected_at = Column(DateTime(timezone=True), default=utc_now)
    action = Column(String, default="Quarantined")

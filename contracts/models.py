"""
Data contracts for CICADA (Pydantic v2).
Single source of truth matching SPEC.md.
"""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class NormalisedEvent(BaseModel):
    """
    Tier 1 internal normalized event.
    Stays inside the departmental sovereign enclave.
    """
    event_id: str = Field(..., description="Unique UUID for this telemetry event")
    source_host: str = Field(..., description="Internal hostname (e.g. db-prod-01)")
    service: str = Field(..., description="Service identifier (e.g. scholarship_db)")
    metric: str = Field(..., description="Metric key (e.g. db.response_ms)")
    value: float = Field(..., description="Metric numeric value")
    event_time_utc: str = Field(..., description="ISO 8601 UTC timestamp")
    source_tz: str = Field(default="Asia/Kolkata", description="Source timezone identifier")
    raw_message: Optional[str] = Field(default=None, description="Optional raw log string - NEVER leaves department")


class EgressEvent(BaseModel):
    """
    Sanitized event included within an EgressPayload.
    Contains pseudonymous source_id instead of internal hostname.
    """
    event_id: str = Field(..., description="Unique event UUID")
    source_id: str = Field(..., description="Pseudonymous host identifier (e.g. src_a91f4b2c)")
    service: str = Field(..., description="Service name from allow-list")
    metric: str = Field(..., description="Metric name from allow-list")
    value: float = Field(..., description="Numeric metric value")
    event_time_utc: str = Field(..., description="ISO 8601 UTC timestamp")
    source_tz: str = Field(default="Asia/Kolkata", description="Source timezone identifier")


class SecuritySummary(BaseModel):
    """
    Aggregated security metrics over a 5-minute sliding window.
    No usernames, IP addresses, or raw credentials leave the department.
    """
    failed_logins_5m: int = Field(default=0, description="Count of failed logins in past 5m")
    risk: Literal["low", "medium", "high"] = Field(default="low", description="Evaluated risk tier")


class RedactionReport(BaseModel):
    """
    Audited statistics of local privacy scrubbing performed on this batch.
    """
    fields_dropped: int = Field(default=0, description="Count of unapproved fields purged by allow-list")
    secrets_redacted: int = Field(default=0, description="Count of credentials masked by redactor")
    quarantined: int = Field(default=0, description="Count of sensitive PII records quarantined locally")


class EgressPayload(BaseModel):
    """
    Tier 1 -> Tier 2 egress contract.
    The ONLY data structure permitted to cross the departmental trust boundary.
    """
    payload_id: str = Field(..., description="Deterministic immutable payload ID (collector_id + sequence)")
    collector_id: str = Field(..., description="ID of sovereign collector node")
    collector_version: str = Field(default="0.3.1", description="Agent release version")
    policy_version: str = Field(default="v1", description="Active privacy policy version")
    sent_at_utc: str = Field(..., description="ISO 8601 UTC timestamp when payload left collector")
    attempt: int = Field(default=1, description="Delivery attempt counter")
    events: List[EgressEvent] = Field(default_factory=list, description="Sanitized telemetry events")
    security_summary: SecuritySummary = Field(default_factory=SecuritySummary, description="Aggregated security summary")
    redaction_report: RedactionReport = Field(default_factory=RedactionReport, description="Privacy scrub audit statistics")
    payload_sha256: str = Field(..., description="SHA-256 digest of payload content before transmission")

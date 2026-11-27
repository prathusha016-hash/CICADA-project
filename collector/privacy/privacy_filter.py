"""
Privacy Filter Engine.
Enforces:
1. Default-deny allow-list policy (v1)
2. Pseudonymous source_id using HMAC-SHA256
3. Deep content inspection and quarantine via LeakGuard
4. Strict redaction and exclusion of sensitive fields
5. 5-minute sliding window failed login aggregation
"""

import hmac
import hashlib
import os
import yaml
from typing import List, Dict, Any, Tuple
from datetime import datetime, timezone, timedelta
from contracts.models import NormalisedEvent, EgressEvent, SecuritySummary, RedactionReport
from collector.privacy.leak_guard import LeakGuard, SECRET_PATTERNS


class PrivacyFilter:
    def __init__(self, policy_path: str = None, hmac_key: str = None, db_path: str = "collector_quarantine.db"):
        if policy_path is None:
            policy_path = os.path.join(os.path.dirname(__file__), "policy.yaml")

        self.policy_path = policy_path
        self.hmac_key = (hmac_key or os.getenv("SOURCE_ID_HMAC_KEY", "cicada_hmac_secret_key_change_in_production")).encode("utf-8")
        self.leak_guard = LeakGuard(db_path=db_path)
        self.load_policy()
        self.failed_login_timestamps = []

    def load_policy(self):
        with open(self.policy_path, "r", encoding="utf-8") as f:
            self.policy = yaml.safe_load(f)

        self.allowed_metrics = set(self.policy.get("allowed_metrics", []))
        self.allowed_services = set(self.policy.get("allowed_services", []))
        self.allowed_fields = set(self.policy.get("allowed_fields", []))

    def generate_source_id(self, host_name: str) -> str:
        """
        Creates a pseudonymous source ID using HMAC-SHA256:
        8 hex characters prefixed with 'src_'
        """
        mac = hmac.new(self.hmac_key, host_name.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"src_{mac[:8]}"

    def record_failed_login(self, timestamp: datetime = None):
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        self.failed_login_timestamps.append(timestamp)

    def get_security_summary(self) -> SecuritySummary:
        now = datetime.now(timezone.utc)
        five_mins_ago = now - timedelta(minutes=5)
        # Keep only timestamps within 5 minutes
        self.failed_login_timestamps = [t for t in self.failed_login_timestamps if t >= five_mins_ago]
        count = len(self.failed_login_timestamps)

        if count >= 30:
            risk = "high"
        elif count >= 10:
            risk = "medium"
        else:
            risk = "low"

        return SecuritySummary(failed_logins_5m=count, risk=risk)

    def redact_string(self, text: str) -> Tuple[str, int]:
        """Redacts sensitive strings with [REDACTED]. Returns (clean_text, count_redacted)."""
        if not text:
            return text, 0

        redacted_count = 0
        clean_text = text
        for p_name, pattern in SECRET_PATTERNS:
            matches = list(pattern.finditer(clean_text))
            if matches:
                redacted_count += len(matches)
                clean_text = pattern.sub(f"[REDACTED_{p_name.upper().replace(' ', '_')}]", clean_text)
        return clean_text, redacted_count

    def process_events(
        self,
        events: List[NormalisedEvent],
        collector_id: str = "collector-edu-office-01"
    ) -> Tuple[List[EgressEvent], RedactionReport]:
        """
        Processes normalized events through the privacy pipeline:
        1. Leak inspection & quarantine (drops quarantined events)
        2. Allow-list filtering (drops unapproved services/metrics/fields)
        3. Host pseudonymization
        """
        sanitized_events: List[EgressEvent] = []
        fields_dropped = 0
        secrets_redacted = 0
        quarantined = 0

        for ev in events:
            # 1. Leak Guard inspection on raw_message or other text fields
            if ev.raw_message:
                is_leak, leak_type = self.leak_guard.inspect_text(ev.raw_message, collector_id=collector_id)
                if is_leak:
                    quarantined += 1
                    # Quarantined event is dropped locally; never crosses boundary
                    continue

                # If not quarantined, raw_message is still purged by default-deny allow-list
                fields_dropped += 1

            # 2. Allow-list policy check for service and metric
            if ev.service not in self.allowed_services:
                fields_dropped += 1
                continue
            if ev.metric not in self.allowed_metrics:
                fields_dropped += 1
                continue

            # 3. Create pseudonymous source_id
            pseudonymous_source_id = self.generate_source_id(ev.source_host)

            # 4. Construct strictly compliant EgressEvent
            egress_ev = EgressEvent(
                event_id=ev.event_id,
                source_id=pseudonymous_source_id,
                service=ev.service,
                metric=ev.metric,
                value=ev.value,
                event_time_utc=ev.event_time_utc,
                source_tz=ev.source_tz
            )
            sanitized_events.append(egress_ev)

        report = RedactionReport(
            fields_dropped=fields_dropped,
            secrets_redacted=secrets_redacted,
            quarantined=quarantined
        )
        return sanitized_events, report

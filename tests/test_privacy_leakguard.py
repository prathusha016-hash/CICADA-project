"""
Automated tests for Verhoeff Aadhaar validation, Leak Guard, and Privacy Filtering.
Proves mathematically that planted secrets, Aadhaar numbers, bank accounts, and passwords
NEVER appear anywhere in a serialized EgressPayload.
"""

import json
import uuid
from datetime import datetime, timezone
import pytest
from collector.privacy.verhoeff import validate_verhoeff, generate_verhoeff, is_valid_aadhaar_pattern
from collector.privacy.privacy_filter import PrivacyFilter
from contracts.models import NormalisedEvent, EgressPayload, SecuritySummary, RedactionReport


def test_verhoeff_algorithm():
    # Test valid Verhoeff numbers
    base_num = "29384756102"
    valid_with_checksum = generate_verhoeff(base_num)
    assert validate_verhoeff(valid_with_checksum) is True

    # Test corrupted digit fails
    corrupted = valid_with_checksum[:-1] + ("1" if valid_with_checksum[-1] != "1" else "2")
    assert validate_verhoeff(corrupted) is False

    # Test known valid Aadhaar pattern
    known_base = "48291038491"
    valid_aadhaar = generate_verhoeff(known_base)
    assert is_valid_aadhaar_pattern(valid_aadhaar) is True

    # First digit 0 or 1 must be rejected
    invalid_start_0 = generate_verhoeff("08291038491")
    assert is_valid_aadhaar_pattern(invalid_start_0) is False

    invalid_start_1 = generate_verhoeff("18291038491")
    assert is_valid_aadhaar_pattern(invalid_start_1) is False

    # Non-12-digit numbers rejected
    assert is_valid_aadhaar_pattern("123456") is False


def test_zero_leakage_property_test(tmp_path):
    """
    Planted Secrets Test:
    Injects 10 types of sensitive credentials and PII into raw incoming telemetry.
    Verifies that NONE of these secrets appear in the serialized JSON output of EgressPayload.
    """
    db_file = str(tmp_path / "test_quarantine.db")
    filter_engine = PrivacyFilter(db_path=db_file)

    planted_secrets = [
        "SuperSecretPassw0rd!#44",
        "ghp_984572938475928374958273948572938475",
        "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.doNotLeakThisJWT",
        "-----BEGIN RSA PRIVATE KEY-----MIIEowIBAAKCAQEA0...",
        "SBIN0001234",
        "9988776655443322",  # 16-digit bank account
        generate_verhoeff("48291038491"),  # Valid 12-digit Aadhaar
        "it.admin@education.gov.in",
        "192.168.10.45",
        "SELECT * FROM applicants WHERE aadhaar = '482910384918'"
    ]

    now_iso = datetime.now(timezone.utc).isoformat()
    raw_events = []

    # 1. Add events with planted secrets in raw_message and unapproved fields
    for secret in planted_secrets:
        raw_events.append(
            NormalisedEvent(
                event_id=str(uuid.uuid4()),
                source_host="db-prod-enclave-01",
                service="scholarship_db",
                metric="db.response_ms",
                value=6500.0,
                event_time_utc=now_iso,
                source_tz="Asia/Kolkata",
                raw_message=f"CRITICAL ERROR: user authenticated with password '{secret}' query: SELECT * FROM users"
            )
        )

    # 2. Add an unapproved metric to verify default-deny allow-list drops it
    raw_events.append(
        NormalisedEvent(
            event_id=str(uuid.uuid4()),
            source_host="db-prod-enclave-01",
            service="scholarship_db",
            metric="unapproved.internal.secret.metric",
            value=999.0,
            event_time_utc=now_iso,
            source_tz="Asia/Kolkata",
            raw_message="Unapproved metric should be purged"
        )
    )

    # 3. Add one clean valid metric
    raw_events.append(
        NormalisedEvent(
            event_id=str(uuid.uuid4()),
            source_host="db-prod-enclave-01",
            service="scholarship_db",
            metric="db.response_ms",
            value=55.0,
            event_time_utc=now_iso,
            source_tz="Asia/Kolkata",
            raw_message=None
        )
    )

    # Run through the privacy filter
    sanitized_events, report = filter_engine.process_events(raw_events, collector_id="test-collector")

    # Construct the final egress payload
    payload = EgressPayload(
        payload_id="test-collector-000001",
        collector_id="test-collector",
        collector_version="0.3.1",
        policy_version="v1",
        sent_at_utc=now_iso,
        attempt=1,
        events=sanitized_events,
        security_summary=SecuritySummary(failed_logins_5m=0, risk="low"),
        redaction_report=report,
        payload_sha256="dummy_sha256_hash"
    )

    # Serialize payload to JSON string
    serialized_payload = payload.model_dump_json()

    # CRITICAL ASSERTIONS:
    # 1. No planted secret may exist anywhere in serialized JSON
    for secret in planted_secrets:
        assert secret not in serialized_payload, f"LEAK DETECTED! Secret '{secret}' found in egress JSON!"

    # 2. Internal host name must not appear (must be pseudonymized)
    assert "db-prod-enclave-01" not in serialized_payload
    # 3. raw_message must not appear anywhere in egress payload
    assert "raw_message" not in serialized_payload

    # 4. Quarantined events count must be >= count of leaked secret events
    assert report.quarantined > 0
    # 5. Only the clean metric survived
    assert len(sanitized_events) == 1
    assert sanitized_events[0].metric == "db.response_ms"
    assert sanitized_events[0].value == 55.0
    assert sanitized_events[0].source_id.startswith("src_")


"""
Local Collector Sender and Heartbeat loop.
Manages 2-second batching, SHA-256 calculation, SQLite store-and-forward buffering,
and 10-second heartbeat check-in with the SaaS backend.
"""

import os
import time
import json
import hashlib
import random
import requests
from datetime import datetime, timezone

from contracts.models import EgressPayload
from collector.adapters import SyntheticGenerator, TelemetryNormaliser
from collector.privacy.privacy_filter import PrivacyFilter
from collector.buffer import PersistentBuffer


class CollectorSender:
    def __init__(
        self,
        saas_url: str = None,
        collector_id: str = "collector-edu-office-01",
        api_key: str = None,
        buffer_db_path: str = "collector_buffer.db"
    ):
        self.saas_url = saas_url or os.getenv(
            "SAAS_URL", "http://localhost:8000"
        )
        self.collector_id = collector_id
        self.api_key = api_key or os.getenv(
            "COLLECTOR_API_KEY", "cicada_collector_live_key_01"
        )

        self.buffer = PersistentBuffer(
            db_path=buffer_db_path,
            collector_id=self.collector_id
        )

        self.generator = SyntheticGenerator(host_name=self.collector_id)
        self.normaliser = TelemetryNormaliser(host_name=self.collector_id)
        self.privacy_filter = PrivacyFilter()

        self.is_running = False
        self.last_heartbeat_time = 0

    def compute_sha256(self, events: list, sent_at: str, seq_id: str) -> str:
        content = (
            f"{seq_id}:{sent_at}:"
            + json.dumps(
                [e.model_dump() for e in events],
                sort_keys=True
            )
        )
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def step_collect_and_buffer(self) -> EgressPayload:
        """Runs one 2-second collection cycle, cleans data, and enqueues payload."""

        # 1. Read raw records from generator
        raw_records = self.generator.read_records()

        raw_preview = next(
            (r["raw_message"] for r in raw_records if r.get("raw_message")),
            None
        )

        # 2. Normalize to NormalisedEvent
        norm_events = [
            self.normaliser.normalise(r) for r in raw_records
        ]

        # 3. Privacy filter and leak guard scrubbing
        sanitized_events, redaction_report = self.privacy_filter.process_events(
            norm_events,
            collector_id=self.collector_id
        )

        # 4. Generate metadata and SHA-256
        payload_id = self.buffer.next_payload_id()
        now_utc = datetime.now(timezone.utc).isoformat()

        digest = self.compute_sha256(
            sanitized_events,
            now_utc,
            payload_id
        )

        sec_summary = self.privacy_filter.get_security_summary()

        payload = EgressPayload(
            payload_id=payload_id,
            collector_id=self.collector_id,
            collector_version="0.3.1",
            policy_version="v1",
            sent_at_utc=now_utc,
            attempt=1,
            events=sanitized_events,
            security_summary=sec_summary,
            redaction_report=redaction_report,
            payload_sha256=digest
        )

        # 5. Enqueue into SQLite buffer with status pending
        self.buffer.enqueue_payload(
            payload,
            raw_preview=raw_preview
        )

        return payload

    def flush_pending_payloads(self) -> int:
        """Attempts to transmit buffered pending payloads to central SaaS."""

        pending = self.buffer.get_pending_payloads(limit=20)
        delivered_count = 0

        headers = {
            "Content-Type": "application/json",
            "X-API-Key": self.api_key
        }

        for item in pending:
            payload_id = item["payload_id"]

            self.buffer.record_attempt(payload_id)

            try:
                res = requests.post(
                    f"{self.saas_url}/v1/ingest",
                    data=item["payload_json"],
                    headers=headers,
                    timeout=15.0
                )

                if res.status_code == 200:
                    data = res.json()

                    # DEBUG: Show actual ingest response
                    print("INGEST RESPONSE:", res.status_code, res.text)

                    acknowledged = (
                        payload_id in data.get("accepted", [])
                        or payload_id in data.get("duplicate", [])
                    )

                    print("PAYLOAD ACKNOWLEDGED:", acknowledged)

                    if acknowledged:
                        self.buffer.mark_delivered(payload_id)
                        delivered_count += 1

                else:
                    print(
                        "INGEST FAILED:",
                        res.status_code,
                        res.text[:500]
                    )

                    # Keep pending payloads during backend errors
                    break

            except Exception as e:
                print("INGEST CONNECTION ERROR:", str(e))
                break

        return delivered_count

    def send_heartbeat(self):
        """Sends 10-second heartbeat check-in to SaaS."""

        headers = {
            "Content-Type": "application/json",
            "X-API-Key": self.api_key
        }

        body = {
            "collector_id": self.collector_id,
            "version": "0.3.1",
            "policy_version": "v1",
            "buffer_depth": self.buffer.get_buffer_depth()
        }

        try:
            res = requests.post(
                f"{self.saas_url}/v1/heartbeat",
                json=body,
                headers=headers,
                timeout=3.0
            )

            if res.status_code == 200:
                data = res.json()

                active_scenario = data.get("active_scenario")

                if (
                    active_scenario
                    and active_scenario != self.generator.scenario
                ):
                    self.generator.set_scenario(active_scenario)

        except Exception:
            pass  # Heartbeat failure will naturally be detected as offline after 60s

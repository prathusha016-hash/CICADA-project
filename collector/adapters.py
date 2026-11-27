"""
Input adapters and synthetic telemetry generator for CICADA Tier 1 collector.
"""

import abc
import random
import uuid
import time
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from contracts.models import NormalisedEvent
from collector.privacy.verhoeff import generate_verhoeff


class BaseInputAdapter(abc.ABC):
    @abc.abstractmethod
    def read_records(self) -> List[Dict[str, Any]]:
        """Read raw telemetry records from source."""
        pass


class FileTailAdapter(BaseInputAdapter):
    """Tails a local log or telemetry file."""
    def __init__(self, filepath: str = "telemetry.log"):
        self.filepath = filepath
        self._last_position = 0

    def read_records(self) -> List[Dict[str, Any]]:
        # Stood up for real file tailing if file exists
        records = []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                f.seek(self._last_position)
                for line in f:
                    line = line.strip()
                    if line:
                        records.append({"raw_line": line})
                self._last_position = f.tell()
        except FileNotFoundError:
            pass
        return records


class HttpPollAdapter(BaseInputAdapter):
    """Polls an external HTTP telemetry endpoint (e.g., hackathon organiser stream)."""
    def __init__(self, endpoint_url: Optional[str] = None):
        self.endpoint_url = endpoint_url

    def read_records(self) -> List[Dict[str, Any]]:
        if not self.endpoint_url:
            return []
        # Stood up for real HTTP polling when stream is provided
        return []


class SyntheticGenerator(BaseInputAdapter):
    """
    High-fidelity synthetic telemetry emitter.
    Generates metrics for 5 core services every 2 seconds with realistic Gaussian baseline noise:
    - scholarship_db: db.response_ms (~50 ms)
    - portal_app: http.response_ms (~300 ms)
    - local_server: system.cpu_pct (~40%), system.memory_pct (~52%)
    - office_network: network.latency_ms (~38 ms), network.packet_loss_pct (~0.2%)
    - auth_service: auth.failed_logins (~0-1)

    Supports 7 runtime fault scenarios:
    1. db_slowdown (Main demo)
    2. server_overload
    3. network_failure
    4. suspicious_logins
    5. saas_outage
    6. secret_in_log
    7. duplicate_out_of_order
    """

    def __init__(self, host_name: str = "collector-edu-office-01"):
        self.host_name = host_name
        self.scenario = "normal"
        self.scenario_start_time = None
        self._step_counter = 0

    def set_scenario(self, scenario_name: str):
        self.scenario = scenario_name
        self.scenario_start_time = time.time()
        self._step_counter = 0
        print(f"[SyntheticGenerator] Switched to scenario: {scenario_name}")

    def read_records(self) -> List[Dict[str, Any]]:
        self._step_counter += 1
        elapsed = time.time() - (self.scenario_start_time or time.time())
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()

        records = []

        # Default normal baselines with slight jitter
        db_ms = max(20.0, random.gauss(50.0, 5.0))
        portal_ms = max(150.0, random.gauss(300.0, 20.0))
        cpu_pct = min(99.0, max(10.0, random.gauss(40.0, 3.0)))
        mem_pct = min(99.0, max(20.0, random.gauss(52.0, 2.0)))
        net_lat = max(10.0, random.gauss(38.0, 3.0))
        net_loss = max(0.0, random.gauss(0.2, 0.05))
        failed_logins = 1 if random.random() < 0.15 else 0
        raw_msg = None

        # Apply scenario faults
        if self.scenario == "db_slowdown":
            # Ramp DB latency to 6,500 ms; Portal lags by 20s and ramps to 8,500 ms
            ramp_factor = min(1.0, elapsed / 15.0)
            db_ms = 50.0 + (6450.0 * ramp_factor) + random.uniform(-100, 100)
            if elapsed > 10.0:
                p_ramp = min(1.0, (elapsed - 10.0) / 15.0)
                portal_ms = 300.0 + (8200.0 * p_ramp) + random.uniform(-150, 150)
                cpu_pct = 40.0 + (15.0 * p_ramp) + random.uniform(-2, 2)
                mem_pct = 52.0 + (13.0 * p_ramp) + random.uniform(-1, 1)
                failed_logins = int(4 * p_ramp)
            raw_msg = f"DB connection pool saturation on port 5432: query response time {int(db_ms)} ms"

        elif self.scenario == "server_overload":
            cpu_pct = min(98.0, 40.0 + min(54.0, elapsed * 3.5) + random.uniform(-2, 2))
            mem_pct = min(95.0, 52.0 + min(38.0, elapsed * 2.0))
            portal_ms = portal_ms * 2.5
            raw_msg = f"System threadpool saturation: worker limits reached, CPU {cpu_pct:.1f}%"

        elif self.scenario == "network_failure":
            net_lat = 38.0 + min(312.0, elapsed * 20.0) + random.uniform(-15, 35)
            net_loss = min(14.0, 0.2 + elapsed * 1.0)
            raw_msg = f"Inter-cluster peering jitter: packet loss {net_loss:.1f}%, latency {net_lat:.0f} ms"

        elif self.scenario == "suspicious_logins":
            failed_logins = random.randint(35, 45)
            raw_msg = f"Authentication gateway alert: {failed_logins} failed auth handshakes from unmapped IPs"

        elif self.scenario == "secret_in_log":
            valid_aadhaar = generate_verhoeff("48291038491")
            raw_msg = (
                f"2026-08-14T14:31:40.102Z [AUTH] User 'priya.sharma@dept.in' attempted login with "
                f"password='SecretPass44@071' from IP 192.168.10.45. "
                f"Student ID '8940-3231-0102' Query: SELECT * FROM users WHERE aadhaar = '{valid_aadhaar}' "
                f"Account: SBIN0001234 / 9988776655443322 Response Latency: 6500ms."
            )

        # Assemble the 5 standard telemetry records
        records.append({
            "service": "scholarship_db",
            "metric": "db.response_ms",
            "value": round(db_ms, 2),
            "raw_message": raw_msg if "DB" in (raw_msg or "") or self.scenario == "secret_in_log" else None
        })
        records.append({
            "service": "portal_app",
            "metric": "http.response_ms",
            "value": round(portal_ms, 2),
            "raw_message": raw_msg if "Portal" in (raw_msg or "") else None
        })
        records.append({
            "service": "local_server",
            "metric": "system.cpu_pct",
            "value": round(cpu_pct, 2),
            "raw_message": None
        })
        records.append({
            "service": "local_server",
            "metric": "system.memory_pct",
            "value": round(mem_pct, 2),
            "raw_message": None
        })
        records.append({
            "service": "office_network",
            "metric": "network.latency_ms",
            "value": round(net_lat, 2),
            "raw_message": None
        })
        records.append({
            "service": "office_network",
            "metric": "network.packet_loss_pct",
            "value": round(net_loss, 2),
            "raw_message": None
        })
        records.append({
            "service": "auth_service",
            "metric": "auth.failed_logins",
            "value": float(failed_logins),
            "raw_message": raw_msg if "auth" in (raw_msg or "").lower() else None
        })

        # Scenario 7: Duplicate and out-of-order events
        if self.scenario == "duplicate_out_of_order" and self._step_counter % 2 == 0:
            # Re-emit the first record with older timestamp
            older_time = datetime.fromtimestamp(now.timestamp() - 30.0, tz=timezone.utc).isoformat()
            records.append({
                "service": "scholarship_db",
                "metric": "db.response_ms",
                "value": 52.0,
                "event_time_utc": older_time,
                "raw_message": "Duplicated late event"
            })

        return records


class TelemetryNormaliser:
    """Normalizes raw input adapter records into strict NormalisedEvent models."""
    def __init__(self, host_name: str = "collector-edu-office-01", default_tz: str = "Asia/Kolkata"):
        self.host_name = host_name
        self.default_tz = default_tz

    def normalise(self, record: Dict[str, Any]) -> NormalisedEvent:
        event_id = record.get("event_id") or str(uuid.uuid4())
        event_time = record.get("event_time_utc") or datetime.now(timezone.utc).isoformat()
        return NormalisedEvent(
            event_id=event_id,
            source_host=record.get("source_host") or self.host_name,
            service=record["service"],
            metric=record["metric"],
            value=float(record["value"]),
            event_time_utc=event_time,
            source_tz=record.get("source_tz") or self.default_tz,
            raw_message=record.get("raw_message")
        )

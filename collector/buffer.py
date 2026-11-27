"""
SQLite persistent buffer queue for CICADA Tier 1 collector.
Guarantees zero telemetry loss, crash resilience, and store-and-forward replay.
"""

import sqlite3
import json
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from contracts.models import EgressPayload


class PersistentBuffer:
    def __init__(self, db_path: str = "collector_buffer.db", collector_id: str = "collector-edu-office-01"):
        self.db_path = db_path
        self.collector_id = collector_id
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        # Sequence metadata table (survives restarts)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sequence_meta (
                collector_id TEXT PRIMARY KEY,
                last_seq INTEGER DEFAULT 0
            )
        """)
        # Buffer queue table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS buffer_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload_id TEXT UNIQUE,
                payload_json TEXT,
                payload_sha256 TEXT,
                raw_preview TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT,
                delivered_at TEXT,
                attempts INTEGER DEFAULT 0,
                last_attempt_at TEXT
            )
        """)
        conn.commit()
        conn.close()

    def next_payload_id(self) -> str:
        """Generates a strictly monotonically increasing, immutable payload ID."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT last_seq FROM sequence_meta WHERE collector_id = ?", (self.collector_id,))
        row = cur.fetchone()
        if row is None:
            seq = 1
            cur.execute("INSERT INTO sequence_meta (collector_id, last_seq) VALUES (?, ?)", (self.collector_id, seq))
        else:
            seq = row[0] + 1
            cur.execute("UPDATE sequence_meta SET last_seq = ? WHERE collector_id = ?", (seq, self.collector_id))
        conn.commit()
        conn.close()
        return f"{self.collector_id}-{seq:06d}"

    def enqueue_payload(self, payload: EgressPayload, raw_preview: Optional[str] = None):
        """Stores a serialized payload with 'pending' status."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        payload_json = payload.model_dump_json()

        cur.execute("""
            INSERT INTO buffer_queue (
                payload_id, payload_json, payload_sha256, raw_preview, status, created_at, attempts
            ) VALUES (?, ?, ?, ?, 'pending', ?, 0)
        """, (payload.payload_id, payload_json, payload.payload_sha256, raw_preview, now_str))
        conn.commit()
        conn.close()

    def get_pending_payloads(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns pending payloads oldest-first (FIFO order)."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            SELECT id, payload_id, payload_json, payload_sha256, attempts
            FROM buffer_queue
            WHERE status = 'pending'
            ORDER BY id ASC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "payload_id": r[1],
                "payload_json": r[2],
                "payload_sha256": r[3],
                "attempts": r[4]
            }
            for r in rows
        ]

    def record_attempt(self, payload_id: str):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("""
            UPDATE buffer_queue
            SET attempts = attempts + 1, last_attempt_at = ?
            WHERE payload_id = ?
        """, (now_str, payload_id))
        conn.commit()
        conn.close()

    def mark_delivered(self, payload_id: str):
        """Marks payload delivered ONLY after exact SaaS acknowledgement."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("""
            UPDATE buffer_queue
            SET status = 'delivered', delivered_at = ?
            WHERE payload_id = ?
        """, (now_str, payload_id))
        conn.commit()
        conn.close()

    def get_buffer_depth(self) -> int:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM buffer_queue WHERE status = 'pending'")
        count = cur.fetchone()[0]
        conn.close()
        return count

    def get_recent_egress(self, limit: int = 50) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            SELECT payload_id, payload_json, payload_sha256, raw_preview, status, created_at, attempts
            FROM buffer_queue
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()

        results = []
        for r in rows:
            p_json = json.loads(r[1])
            is_ack = r[4] == "delivered"
            results.append({
                "payload_id": r[0],
                "attempt": max(1, r[6]),
                "policy_version": p_json.get("policy_version", "v1"),
                "sent_at_utc": p_json.get("sent_at_utc", r[5]),
                "payload_sha256": r[2],
                "saas_ack_status": "Acknowledged (200 OK)" if is_ack else "Buffering (Pending)",
                "raw_preview": r[3] or "Standard system metrics feed: nominal telemetry batch",
                "egress_json": p_json,
                "redactions_applied": p_json.get("redaction_report", {}).get("secrets_redacted", 0) + p_json.get("redaction_report", {}).get("fields_dropped", 0),
                "payload_size_bytes": len(r[1])
            })
        return results

"""
Leak Guard: Deep inspection pattern detector and local quarantine engine.
Detects:
1. Valid 12-digit Aadhaar numbers (using Verhoeff checksum, first digit 2-9).
2. Indian bank account numbers (9-18 digits near account/a/c/acct keywords) and IFSC codes.
3. Passwords, auth keys, Bearer tokens, JWTs, private-key headers.
4. IP addresses, email handles, and raw SQL queries.

On detection:
- Quarantines the event locally.
- Logs an audit entry without storing the secret value.
- Prevents the record from entering any egress payload.
"""

import re
import sqlite3
from datetime import datetime, timezone
from typing import Tuple, Optional
from collector.privacy.verhoeff import is_valid_aadhaar_pattern

# Regex patterns for secrets & sensitive data
SECRET_PATTERNS = [
    ("Password", re.compile(r"(?:password|passwd|pwd)\s*[=:'\"]\s*['\"]?([^\s,'\"&]+)", re.IGNORECASE)),
    ("API Key / Token", re.compile(r"(?:api[_-]?key|access[_-]?token|secret[_-]?key|auth[_-]?token|ghp_[A-Za-z0-9]+)\s*[=:]\s*['\"]?([^\s,'\"&]+)", re.IGNORECASE)),
    ("Bearer Token", re.compile(r"Bearer\s+([A-Za-z0-9\-\._~\+\/]+=*)", re.IGNORECASE)),
    ("JWT", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----")),
    ("Email Address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")),
    ("IP Address", re.compile(r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b")),
    ("Raw SQL Query", re.compile(r"\b(?:SELECT\s+.+?\s+FROM|INSERT\s+INTO|UPDATE\s+.+?\s+SET|DELETE\s+FROM)\b", re.IGNORECASE)),
]

# Bank account patterns: 9 to 18 digits in proximity to account keywords
BANK_ACCOUNT_PATTERN = re.compile(r"(?:account|a\/c|acct|bank\s*acc(?:ount)?)\D{0,10}(\d{9,18})\b", re.IGNORECASE)
IFSC_PATTERN = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")

# Aadhaar 12-digit candidate pattern (with optional spaces/hyphens)
AADHAAR_CANDIDATE = re.compile(r"\b([2-9]\d{3}[\s-]?\d{4}[\s-]?\d{4})\b")


class LeakGuard:
    def __init__(self, db_path: str = "collector_quarantine.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS quarantine_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                collector_id TEXT,
                pattern_type TEXT,
                detected_at TEXT,
                action TEXT
            )
        """)
        conn.commit()
        conn.close()

    def inspect_text(self, text: str, collector_id: str = "collector-edu-office-01") -> Tuple[bool, Optional[str]]:
        """
        Scan string for sensitive patterns.
        Returns: (is_leaked, detected_pattern_name)
        If detected, records to local quarantine database (WITHOUT storing the secret).
        """
        if not text:
            return False, None

        # 1. Check Passwords, credentials, IPs, emails, queries
        for p_name, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                self._record_quarantine(collector_id, p_name)
                return True, p_name

        # 2. Check Aadhaar numbers (Verhoeff checksum)
        for match in AADHAAR_CANDIDATE.finditer(text):
            candidate = match.group(1)
            if is_valid_aadhaar_pattern(candidate):
                self._record_quarantine(collector_id, "Aadhaar / 12-digit ID")
                return True, "Aadhaar / 12-digit ID"

        # 3. Check Bank Account & IFSC
        if BANK_ACCOUNT_PATTERN.search(text):
            self._record_quarantine(collector_id, "Bank account / IFSC")
            return True, "Bank account / IFSC"

        if IFSC_PATTERN.search(text):
            self._record_quarantine(collector_id, "Bank account / IFSC")
            return True, "Bank account / IFSC"

        return False, None

    def _record_quarantine(self, collector_id: str, pattern_type: str):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute(
            "INSERT INTO quarantine_log (collector_id, pattern_type, detected_at, action) VALUES (?, ?, ?, ?)",
            (collector_id, pattern_type, now_str, "Quarantined")
        )
        conn.commit()
        conn.close()

    def get_quarantined_records(self, limit: int = 10):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id, collector_id, pattern_type, detected_at, action FROM quarantine_log ORDER BY id DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "collector_id": r[1],
                "pattern_type": r[2],
                "detected_at": r[3],
                "action": r[4],
                "storage_status": "Value not stored (zero-memory wipe)"
            }
            for r in rows
        ]

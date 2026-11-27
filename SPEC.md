# CICADA: Technical Specification (SPEC.md)

**Single Source of Truth**  
Version: 1.0  
Date: November 20, 2026  
Status: Frozen (No field names or data contracts may be changed without updating this document and all dependent components)

---

## 1. System Overview & Two-Tier Architecture

CICADA is a privacy-aware AIOps observability platform tailored for government and public-sector infrastructure (modeled around the State Education Department's Scholarship Portal).

```
+-----------------------------------------------------------------------------------+
| TIER 1: INSIDE DEPARTMENT SOVEREIGN ENCLAVE (Local / On-Premise / VPC)            |
|                                                                                   |
|  [Input Adapters]                                                                 |
|   - FileTailAdapter                                                               |
|   - HttpPollAdapter                                                               |
|   - SyntheticGenerator (7 scenarios)                                              |
|            |                                                                      |
|            v                                                                      |
|  [Normaliser] -----> NormalisedEvent (stays local, never leaves enclave)          |
|            |                                                                      |
|            v                                                                      |
|  [Privacy Engine & Leak Guard]                                                    |
|   - Policy v1: Default-deny allow-list (only approved metrics & metadata)        |
|   - Secret Redactor (regex for password, token, api_key, jwt, private keys)      |
|   - Leak Guard (Verhoeff 12-digit Aadhaar validator, bank a/c, IFSC)             |
|   - Pseudonymous source_id: HMAC-SHA256(host_name, key)[:8], prefixed "src_"     |
|   - Quarantine Log: recorded locally, value NEVER stored                          |
|   - Aggregated Security Summary: failed_logins_5m count & risk level              |
|            |                                                                      |
|            v                                                                      |
|  [Local SQLite Persistent Queue]                                                  |
|   - Immutable payload_id: "{collector_id}-{sequence:06d}"                         |
|   - Status: pending -> delivered (only after exact SaaS ack)                      |
|   - Store-and-forward replay with exponential backoff & jitter (1s - 15s)         |
|            |                                                                      |
|            +----------------------------+                                         |
|            |                            |                                         |
|            v                            v                                         |
|  [Local FastAPI (:9100)]      [Collector Sender]                                  |
|   - GET /local/egress                   |                                         |
|   - GET /local/status                   | (TLS + X-API-Key + SHA-256 Digest)      |
+-----------------------------------------|-----------------------------------------+
                                          |
                      TRUST BOUNDARY (No PII / Secrets)
                                          |
+-----------------------------------------v-----------------------------------------+
| TIER 2: CENTRAL SAAS BACKEND & OBSERVABILITY DASHBOARDS                           |
|                                                                                   |
|  [FastAPI SaaS Ingest Gateway]                                                    |
|   - POST /v1/ingest (Key hash lookup, payload deduplication, SHA-256 match)      |
|   - POST /v1/heartbeat (Health ping, collector status, returns scenario commands) |
|   - Outage simulation (503 response toggle)                                       |
|            |                                                                      |
|            v                                                                      |
|  [Central Database: Supabase PostgreSQL]                                          |
|   - Strict tenant isolation enforced in every query via API key / JWT             |
|   - Tables: tenants, api_keys, collectors, payloads, metrics, dependency_edges,    |
|             baselines, alerts, incidents, incident_alerts, explanations,          |
|             health_states, remediation_actions, scenario_state, quarantine_log    |
|            |                                                                      |
|            v                                                                      |
|  [AIOps Engine]                                                                   |
|   - Baselines: 5-minute rolling median & MAD per (tenant, service, metric)        |
|   - Anomaly Detection: 10s windows, robust z-score > 4 and ratio > 2              |
|   - Persistence Rule: 3 consecutive breaches to alert; 3 normal to resolve        |
|   - Incident Correlation: 120s window + topological dependency merge              |
|   - Probable Cause Attribution: 0.40*upstream + 0.35*earliest + 0.25*magnitude   |
|   - Leave-One-Signal-Out feature importance explanation                           |
|   - Deadline-Aware Severity escalation (deadline <= 3 days -> bump 1 level)       |
|   - Health State Engine: Excellent, Good, Fair, Poor + 60s stale downgrade        |
|            |                                                                      |
|            v                                                                      |
|  [Dashboards & Interfaces]                                                        |
|   - Authenticated Admin Portal: Overview, Incident Detail, Egress Proof,          |
|     Simulator & Reliability, Incident History (React + Vite + Tailwind + shadcn)  |
|   - Public Citizen Status Page: Zero technical jargon, public citizen visibility  |
+-----------------------------------------------------------------------------------+
```

---

## 2. Feature Map & Requirements

### 11 Must Features
1. **Local Collector**: Ingests telemetry via adapter, converts to standard NormalisedEvent.
2. **Privacy Filter**: Default-deny allow-list, secret masking, pseudonymous source IDs.
3. **Egress Proof Panel**: Compares local raw log vs sanitized egress payload with SHA-256 match.
4. **Local Buffer, Retry & Unique IDs**: Crash-resilient SQLite queue with sequential replay.
5. **SaaS Ingest Gateway**: Authenticates API key hash, verifies SHA-256 digest, deduplicates payloads.
6. **Four Health States & Stale Downgrade**: Excellent, Good, Fair, Poor; 60s silence -> "No data for 60 s".
7. **Collector Status & Fleet**: Heartbeat tracking; marks collector offline after 60s silence.
8. **Anomaly Detection & Alerts**: Rolling median/MAD, robust z-score, 3-window persistence filter.
9. **Merged Incident with Probable Cause**: 120s causal dependency merge; weighted root cause scoring.
10. **Problem Simulator Panel**: 7 realistic fault scenarios with runtime trigger & reset.
11. **Reliability Panel**: Ingest latency p50/p95, detection-to-alert latency, sent vs received IDs, completeness.

### 7 Should Features
12. **Deadline-Aware Severity**: Automatically elevates severity from Medium to High if application deadline <= 3 days.
13. **Dependency-Based Merge & Noise Counter**: Graph-based alert correlation; displays 4-to-1 noise reduction.
14. **Leave-One-Signal-Out Explanation**: Recomputes heuristic confidence omitting one signal at a time to prove causality.
15. **Leak Guard**: Quarantines 12-digit Aadhaar numbers (Verhoeff checksum), bank account numbers, IFSC codes.
16. **Failed-Login Summary**: Aggregated 5-minute security window reporting only count and risk level.
17. **Completeness Badge**: Verifies 100% store-and-forward payload delivery post-outage.
18. **Simulated Remediation**: Policy check, human approval, audit record, rollback plan, and recovery.
19. **Citizen Public Status Page**: Plain-language portal status (Operational, Degraded, Unavailable) without technical leakage.

### Optional Features
20. **Silence Classifier**: Categorizes quiet collectors as network link fault, power cut, or agent crash.
21. **Regional Ingest & Residency Labels**: Sovereign boundary indicators (`ap-south` Mumbai).
22. **Incident History Ledger**: Historical incident log with MTTR and noise reduction statistics.

---

## 3. Data Contracts & Schemas

### 3.1 NormalisedEvent (Internal Tier 1 Only)
Stays inside the departmental boundary. Contains raw messages only for local inspection.
```json
{
  "event_id": "7c1e3456-789a-4bc3-9def-0123456789ab",
  "source_host": "db-prod-01",
  "service": "scholarship_db",
  "metric": "db.response_ms",
  "value": 6500.0,
  "event_time_utc": "2026-11-20T09:05:12Z",
  "source_tz": "Asia/Kolkata",
  "raw_message": "optional raw log string, never leaves department"
}
```

### 3.2 EgressPayload (Tier 1 -> Tier 2 Ingestion)
The ONLY data structure transmitted across the trust boundary.
```json
{
  "payload_id": "collector-edu-office-01-000123",
  "collector_id": "collector-edu-office-01",
  "collector_version": "0.3.1",
  "policy_version": "v1",
  "sent_at_utc": "2026-11-20T09:05:13Z",
  "attempt": 1,
  "events": [
    {
      "event_id": "7c1e3456-789a-4bc3-9def-0123456789ab",
      "source_id": "src_a91f4b2c",
      "service": "scholarship_db",
      "metric": "db.response_ms",
      "value": 6500.0,
      "event_time_utc": "2026-11-20T09:05:12Z",
      "source_tz": "Asia/Kolkata"
    }
  ],
  "security_summary": {
    "failed_logins_5m": 42,
    "risk": "high"
  },
  "redaction_report": {
    "fields_dropped": 3,
    "secrets_redacted": 1,
    "quarantined": 0
  },
  "payload_sha256": "4b9fa12d8ec..."
}
```

### 3.3 SecuritySummary & RedactionReport
```json
// SecuritySummary
{
  "failed_logins_5m": 42,
  "risk": "high" // "low" | "medium" | "high"
}

// RedactionReport
{
  "fields_dropped": 3,
  "secrets_redacted": 1,
  "quarantined": 0
}
```

---

## 4. Database Schema (Supabase PostgreSQL)

All tables (except `tenants`) require `tenant_id` for multi-tenant isolation. All timestamps use `timestamptz` stored in UTC.

1. **tenants**:
   - `id`: string (e.g. `"tenant-edu-dept"`, primary key)
   - `name`: string (`"State Department of Higher Education"`)
   - `region`: string (`"ap-south"`)
   - `deadline_date`: timestamptz (e.g. 2 days ahead of current date)
   - `created_at`: timestamptz

2. **api_keys**:
   - `key_hash`: string (SHA-256 of plain key, primary key)
   - `tenant_id`: string (references tenants.id)
   - `collector_id`: string
   - `revoked`: boolean (default false)
   - `created_at`: timestamptz

3. **collectors**:
   - `collector_id`: string (primary key)
   - `tenant_id`: string (references tenants.id)
   - `status`: string (`"online"`, `"buffering"`, `"offline"`)
   - `last_seen`: timestamptz
   - `version`: string (`"0.3.1"`)
   - `policy_version`: string (`"v1"`)
   - `buffer_depth`: integer (default 0)

4. **payloads**:
   - `tenant_id`: string (references tenants.id)
   - `payload_id`: string
   - `collector_id`: string
   - `sent_at`: timestamptz
   - `received_at`: timestamptz
   - `payload_sha256`: string
   - `attempt`: integer
   - `event_count`: integer
   - Constraint: `PRIMARY KEY (tenant_id, payload_id)`

5. **metrics**:
   - `tenant_id`: string (references tenants.id)
   - `event_id`: string
   - `payload_id`: string
   - `source_id`: string
   - `service`: string
   - `metric`: string
   - `value`: double precision
   - `event_time_utc`: timestamptz
   - `source_tz`: string
   - Constraint: `PRIMARY KEY (tenant_id, event_id)`

6. **dependency_edges**:
   - `id`: integer (auto-increment primary key)
   - `tenant_id`: string (references tenants.id)
   - `upstream`: string (e.g. `"scholarship_db"`)
   - `downstream`: string (e.g. `"portal_app"`)

7. **baselines**:
   - `id`: integer (auto-increment primary key)
   - `tenant_id`: string (references tenants.id)
   - `service`: string
   - `metric`: string
   - `median`: double precision
   - `mad`: double precision
   - `window_count`: integer
   - `updated_at`: timestamptz

8. **alerts**:
   - `id`: string (primary key)
   - `tenant_id`: string (references tenants.id)
   - `service`: string
   - `metric`: string
   - `deviation`: double precision
   - `windows_persisted`: integer
   - `first_seen`: timestamptz
   - `state`: string (`"open"`, `"resolved"`)

9. **incidents**:
   - `id`: string (primary key, e.g. `"INC-0042"`)
   - `tenant_id`: string (references tenants.id)
   - `title`: string
   - `severity`: string (`"Low"`, `"Medium"`, `"High"`)
   - `probable_cause_service`: string
   - `confidence`: double precision
   - `started_at`: timestamptz
   - `resolved_at`: timestamptz (nullable)
   - `alert_count`: integer
   - `deadline_boost`: boolean (default false)
   - `status`: string (`"Open"`, `"Investigating"`, `"Resolved"`)

10. **incident_alerts**:
    - `id`: integer (auto-increment primary key)
    - `incident_id`: string (references incidents.id)
    - `alert_id`: string (references alerts.id)

11. **explanations**:
    - `id`: integer (auto-increment primary key)
    - `incident_id`: string (references incidents.id)
    - `contributing_signals`: JSON (list of signals and metrics)
    - `confidence_without_each`: JSON (leave-one-signal-out table)
    - `recommendation`: text
    - `created_at`: timestamptz

12. **health_states**:
    - `id`: integer (auto-increment primary key)
    - `tenant_id`: string (references tenants.id)
    - `service`: string
    - `state`: string (`"Excellent"`, `"Good"`, `"Fair"`, `"Poor"`)
    - `reason`: string
    - `computed_at`: timestamptz

13. **remediation_actions**:
    - `id`: string (primary key)
    - `tenant_id`: string (references tenants.id)
    - `incident_id`: string (references incidents.id)
    - `action`: string
    - `policy_check`: string (`"PASSED"`, `"FAILED"`)
    - `approved_by`: string (nullable)
    - `approved_at`: timestamptz (nullable)
    - `audit_note`: text (nullable)
    - `rollback_plan`: text
    - `status`: string (`"READY"`, `"PENDING"`, `"APPROVED"`, `"REJECTED"`, `"ROLLED_BACK"`)

14. **scenario_state**:
    - `tenant_id`: string (primary key)
    - `scenario`: string (`"normal"`, `"db_slowdown"`, etc.)
    - `active`: boolean
    - `started_at`: timestamptz
    - `saas_outage`: boolean (default false)

15. **quarantine_log** (Stored locally on Tier 1 collector, mirrored as audit metadata only):
    - `id`: integer (auto-increment primary key)
    - `collector_id`: string
    - `pattern_type`: string (`"Password"`, `"Aadhaar / 12-digit ID"`, `"Bank account / IFSC"`, `"Private key header"`)
    - `detected_at`: timestamptz
    - `action`: string (`"Quarantined"`)
    - Note: Actual secret string is NEVER stored.

---

## 5. API Endpoints

### Central SaaS Backend (`http://localhost:8000`)
- `POST /v1/ingest`: Accepts `EgressPayload`. Validates `X-API-Key`, matches SHA-256 hash. Returns `{ accepted: [payload_id], duplicate: [] }` or 503 if SaaS outage active.
- `POST /v1/heartbeat`: Receives collector heartbeat, updates status, returns `{ active_scenario: str, saas_outage: bool }`.
- `GET /v1/overview`: Aggregated stats (portal health, open incidents count, alert noise reduction ratio, collector stats).
- `GET /v1/services`: List of 5 services with environment, health state pill, and key signal reason.
- `GET /v1/metrics?service=&minutes=15`: Time-series points for response time charts.
- `GET /v1/collectors`: Fleet status, last seen, version, policy, buffer depth.
- `GET /v1/incidents` and `GET /v1/incidents/{id}`: Incident details, timeline of merged alerts.
- `GET /v1/incidents/{id}/explanation`: Probable cause score, contributing signals, Leave-One-Signal-Out table.
- `POST /v1/incidents/{id}/remediation`: Actions: `request`, `approve`, `reject`, `rollback`.
- `GET /v1/reliability`: Latency metrics (p50/p95), detection-to-alert seconds, payload counts, sent vs received ID list, completeness percentage.
- `POST /v1/simulator/scenario`: Trigger scenario (`db_slowdown`, etc.).
- `POST /v1/simulator/saas-outage`: Toggle 503 SaaS outage response.
- `POST /v1/simulator/reset`: Resets demo state to normal baseline.
- `GET /v1/public-status`: Public status endpoint (no authentication, no technical metrics).
- `GET /healthz`: Health check endpoint.

### Local Collector API (`http://localhost:9100`)
- `GET /local/egress`: Returns the last 50 payloads sent locally, containing `payload_id`, `attempt`, `policy_version`, `payload_sha256`, `saas_ack_status`, raw vs redacted comparison.
- `GET /local/status`: Current collector status, buffer queue depth, active scenario, leak guard quarantine count.

---

## 6. Tuning Parameters & Algorithmic Rules

All tuning values are defined in `backend/app/engine/config.py`:
- `COLLECTION_INTERVAL_SEC`: 2 seconds
- `ANALYSIS_WINDOW_SEC`: 10 seconds
- `ALERT_CONSECUTIVE_WINDOWS`: 3 windows (must deviate 3 times consecutively)
- `ALERT_CLOSE_CONSECUTIVE_WINDOWS`: 3 normal windows
- `COLLECTOR_OFFLINE_SEC`: 60 seconds
- `INCIDENT_MERGE_WINDOW_SEC`: 120 seconds
- `DEADLINE_THRESHOLD_DAYS`: 3 days (bumps severity 1 level)

### Anomaly Math
- Rolling baseline: 5 minutes of non-anomalous samples.
- Median: $M = \text{median}(X)$
- Median Absolute Deviation (MAD): $\text{MAD} = \text{median}(|X_i - M|)$
- Robust z-score: $Z = \frac{X - M}{1.4826 \times \text{MAD} + \epsilon}$
- Breach condition: $Z > 4.0$ AND $\frac{X}{M} > 2.0$

### Incident Probable Cause Scoring
For each alerted service $s$ in the incident:
$$\text{Score}(s) = 0.40 \times \text{Upstream}(s) + 0.35 \times \text{Earliest}(s) + 0.25 \times \text{Magnitude}(s)$$
- $\text{Upstream}(s)$: proportion of other alerted services reachable downstream from $s$.
- $\text{Earliest}(s)$: $1 - \frac{\text{rank}(\text{first\_seen})}{n-1}$ (or 1.0 if $n=1$).
- $\text{Magnitude}(s)$: $\min(1.0, \frac{\text{deviation\_ratio}}{10.0})$.
- Heuristic Confidence: $\frac{\text{Score}(s)}{\sum_{j} \text{Score}(j)}$. Labeled **"Probable, not confirmed"**.

---

## 7. Real vs. Simulated Boundaries
- **Real**: FastAPI web server, SQLite persistent buffer, SHA-256 cryptographic hashing, privacy allow-list, Verhoeff Aadhaar validation, regex secret redaction, robust z-score anomaly detection, graph dependency traversal, Supabase PostgreSQL persistence and Auth token validation.
- **Simulated**: The infrastructure telemetry faults (e.g. database latency increase) are emitted by the Python `SyntheticGenerator`; the cloud remediation execution (e.g. scaling connection pool) is a safe workflow simulation with human approval and rollback tracking.

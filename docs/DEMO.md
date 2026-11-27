# CICADA: Complete Hackathon Demonstration Script (DEMO.md)

**A Sovereign, Zero-PII AIOps Observability Suite for Government & Public Sector Cloud Infrastructure**

This document provides the exact step-by-step demonstration narrative for judges and evaluators, following the 21-step flow required in the CICADA specification.

---

## 🚀 Pre-Demo Quickstart & Reset

Open three terminal windows inside the `hack/` directory:

1. **Terminal 1 — SaaS Backend Gateway & Engine (:8000)**:
   ```bash
   uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
2. **Terminal 2 — Sovereign Local Collector & Egress API (:9100)**:
   ```bash
   python collector/main.py
   ```
3. **Terminal 3 — React Dashboard (:5173)**:
   ```bash
   cd frontend
   npm run dev
   ```

To ensure a pristine baseline state before presenting to judges:
```bash
python scripts/demo_reset.py
```

---

## 🎬 The 21-Step Hackathon Demonstration Script

### Act 1: Sovereign Telemetry & Normal Baselines (Steps 1–3)

- **Step 1: Open CICADA Overview**  
  Navigate to `http://localhost:5173/`.  
  *Talking Point:* "Welcome to CICADA, built specifically for the State Education Department's National Scholarship Application Portal. Notice the clean, calm enterprise interface adhering to government accessibility standards."

- **Step 2: Show Normal System Health**  
  Point to the top row cards:
  - **Portal Health**: Shows `Excellent` with nominal response time (~50 ms for DB, ~300 ms for portal).
  - **Open Incidents**: `0` open incidents.
  - **Telemetry Signals**: All 5 services (Department Office Network, Local Department Server, Portal Application Server, Scholarship Database, Authentication Service) reporting within normal baselines.

- **Step 3: Show the Collector Fleet**  
  Scroll to the **Telemetry Collectors Fleet** section:
  - 3 collectors reporting in the sovereign enclave.
  - Highlight the cryptographic verification badge: **Policy v1 (Default-Deny)** active.
  - Point to the region: `ap-south (Mumbai)` sovereign data residency.

---

### Act 2: Fault Injection, Anomaly Detection & Incident Correlation (Steps 4–7)

- **Step 4: Trigger Scholarship Database Slowdown**  
  Click on **Simulator & Reliability** in the sidebar (or navigate to `/simulator`).  
  Click the **1. Database Slowdown (Main Demo)** button.  
  *Talking Point:* "We are now injecting a realistic database lock contention on the primary writer replica."

- **Step 5: Show Response Time & Service Metrics Changing**  
  Return to the **Overview Dashboard** (`/`).  
  Watch the live 2-second polling:
  - Database latency spikes to **6,500 ms**.
  - Portal application server response elevates to **8,500 ms**.
  - Portal health transitions to **Fair / Poor**.

- **Step 6: Anomaly Detection Engine Triggers**  
  *Talking Point:* "Unlike simple threshold alerts, CICADA's Python anomaly engine calculates a 5-minute rolling median and Median Absolute Deviation (MAD). It evaluates 10-second windows and requires 3 consecutive breaches with robust z-score > 4.0 before firing an alert, eliminating transient false positives."

- **Step 7: Correlate Multiple Alerts into One Actionable Incident**  
  Point to the **Alert Noise Reduction Card**:
  - Displays: **4 to 1 Alert Reduction (75% Suppressed)**.
  - *Talking Point:* "Rather than spamming on-call engineers with 4 separate alerts for DB, Web, Server, and Auth, CICADA merges all correlated alerts within a 120-second dependency window into single incident **INC-0042**."

---

### Act 3: Explainable Incident Intelligence & Root Cause Attribution (Steps 8–11)

- **Step 8: Open Incident Detail (INC-0042)**  
  Click on the active incident **INC-0042** or navigate to `/incident/INC-0042`.

- **Step 9: Explain Why Database Slowdown was Attributed as Probable Cause**  
  Point to the **Probable Cause Card**:
  - Node: `Scholarship database (PostgreSQL Cloud Instance)`.
  - Heuristic Confidence: **86%**.
  - Label: *"Probable Cause (Not Confirmed)"*.
  - *Talking Point:* "We do not claim black-box AI magic. CICADA uses a transparent, legally defensible heuristic formula: $0.40 \times \text{Upstream} + 0.35 \times \text{Earliest} + 0.25 \times \text{Magnitude}$. The database was the earliest signal (T=0s) and sits at the root of the dependency graph."

- **Step 10: Show the Causal Dependency Propagation Chain**  
  Point to the visual topology graph:
  - `Scholarship DB (T=0s, Earliest Signal)` → Cascades into → `Portal App Server (T+42s)` → Backlog into → `Office Network (T+110s)` and Timeouts into `Auth Service (T+65s)`.

- **Step 11: Show Leave-One-Signal-Out Analysis & Severity Context**  
  - Scroll to the **Leave-One-Signal-Out Table**:
    - Show how removing the Database signal causes confidence to drop from **86% to 41% (-45%)**, mathematically proving it is the causal driver.
  - Point to the **Severity Context Card**:
    - Severity elevated to **HIGH** because the Scholarship submission deadline is in **2 days** (`deadline_proximity_escalation_v1` policy rule).

---

### Act 4: Sovereign Egress Proof & Privacy Verification (Steps 12–14)

- **Step 12: Open Egress Proof & Privacy Page**  
  Click **Egress Proof & Privacy** in the sidebar (`/egress`).

- **Step 13: Demonstrate Sensitive Information Blocked Locally**  
  Inspect the left card: **What the Collector Saw Locally**:
  - Show the raw log containing student email, password `'SecretPass44@071'`, student ID, raw SQL query, and 12-digit Aadhaar `'482910384918'`.
  - Point to the red **BLOCKED FROM EGRESS** badge and Leak Guard Quarantine ledger.
  - *Talking Point:* "Under the DPDP Act 2023, sending this raw log to a cloud APM is a severe violation. Our Verhoeff Aadhaar scanner and regex engine quarantine the sensitive tokens right on the collector in volatile memory. The actual secret is NEVER stored."

- **Step 14: Show the Exact Approved Outgoing JSON Payload**  
  Inspect the right card: **What Was Sent to SaaS Central**:
  - Show that only scalar metrics (`db.response_ms`), timestamp, and HMAC-SHA256 pseudonymous host ID (`src_a91f4b2c`) are sent.
  - Point to the **Cryptographic Integrity Banner**: SHA-256 hash matches 100% between Tier 1 collector and Tier 2 SaaS.

---

### Act 5: Edge Resilience, SQLite Buffering & Store-and-Forward Replay (Steps 15–18)

- **Step 15: Trigger SaaS Outage**  
  Navigate back to **Simulator & Reliability** (`/simulator`).  
  Click **Cut SaaS Link (503)** under Store-and-Forward Collector Resilience.

- **Step 16: Show Local SQLite Buffering**  
  - The collector status badge flips to **LOCAL BUFFER SPILLOVER ACTIVE**.
  - Show the buffer queue depth incrementing in real time in SQLite (`collector_buffer.db`).
  - No telemetry packets are dropped. Monotonic payload IDs are preserved.

- **Step 17: Restore Connectivity**  
  Click **Restore & Replay**.  
  - The collector immediately initiates sequential FIFO store-and-forward replay.

- **Step 18: Verify Completeness & Duplicate Protection**  
  - Point to the green **Completeness Badge: 100% Verified Delivery Post-Outage (Zero Loss · Zero Duplicates)**.
  - Point to the **Sent vs Received Verification Table**: all payload IDs match with status `VERIFIED`, and duplicate replay packets are discarded idempotently.

---

### Act 6: Human-in-the-Loop Remediation & Return to Normal (Steps 19–20)

- **Step 19: Apply Simulated Remediation with Human Approval**  
  Return to **Incident Detail** (`/incident/INC-0042`).  
  Scroll to the **Simulated Remediation Stepper**:
  - Step 1: Policy Check → `PASSED`.
  - Step 2: Human Approval → Click **Approve Simulated Action**.
  - Step 3: Audit Record → Status updates to `APPROVED` signed by `IT Administrator`.
  - Step 4: Rollback Plan → Verified (`max_connections=150`).

- **Step 20: Show Service Returning to Normal**  
  Return to the **Overview Dashboard** (`/`).  
  The database response latency drops back to **48 ms**, the portal recovers, and incident INC-0042 resolves.

---

### Act 7: Zero-Leak Citizen Public Status Page (Step 21)

- **Step 21: Open the Citizen-Friendly Public Status Page**  
  Click **Public Status Page** in the sidebar (or navigate directly to `/status`).  
  *Talking Point:* "Notice what is absent: NO administrator sidebar, NO tenant internal labels, and NO technical metrics (no millisecond latencies, no database port numbers). Students and parents see clean, reassuring status: 'All Systems Operational' with clear instructions regarding saved drafts and deadlines."

---

## 🏆 Summary of Tested Features for Judges

| # | Feature | Status | Verification Path |
|---|---|---|---|
| 1 | Local Collector Agent | ✅ Complete | `collector/main.py` (:9100) |
| 2 | Verhoeff Aadhaar & Regex Leak Guard | ✅ Complete | `test_privacy_leakguard.py` (Passes) |
| 3 | Default-Deny Allow-List Policy v1 | ✅ Complete | `/egress` side-by-side comparison |
| 4 | SQLite Crash-Resilient Buffer & Replay | ✅ Complete | `test_buffer_outage_replay.py` (Passes) |
| 5 | SaaS Ingestion Gateway & Deduplication | ✅ Complete | `test_backend_api.py` (Passes) |
| 6 | 4 Health States & 60s Stale Downgrade | ✅ Complete | `backend/app/engine/detect.py` |
| 7 | Anomaly Detection (Median/MAD z > 4) | ✅ Complete | `backend/app/engine/detect.py` |
| 8 | 120s Dependency Merge (4-to-1 noise cut) | ✅ Complete | `/` & `/incident/INC-0042` |
| 9 | Probable Root Cause Heuristic Attribution | ✅ Complete | `/incident/INC-0042` (86% confidence) |
| 10 | Leave-One-Signal-Out Verification | ✅ Complete | `/incident/INC-0042` table |
| 11 | Deadline-Aware Severity Escalation | ✅ Complete | `/incident/INC-0042` context card |
| 12 | 7 Synthetic Fault Scenarios | ✅ Complete | `/simulator` interactive triggers |
| 13 | Simulated Remediation & Rollback | ✅ Complete | `/incident/INC-0042` approval stepper |
| 14 | Citizen Public Status Page | ✅ Complete | `/status` zero-leakage public page |
| 15 | Multi-Tenant Data Isolation | ✅ Complete | `test_tenant_isolation.py` (Passes) |

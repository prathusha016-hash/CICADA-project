# CICADA: Privacy-Aware AIOps Observability Platform

**A Sovereign, Zero-PII AIOps Observability Suite for Government & Public Sector Cloud Infrastructure**

Built for the Hackathon · State Department of Higher Education (National & State Scholarship Application Portal)

---

## 🏛️ Architecture Overview

CICADA employs a strict **Two-Tier Architecture** separated by an audited **Trust Boundary**:

```
+------------------------------------+          TLS + X-API-Key         +-------------------------------------+
| TIER 1: Sovereign Local Enclave    |   ---------------------------->  | TIER 2: Central SaaS Backend        |
| - FileTail / HttpPoll / Synthetic  |        (Sanitized Egress         | - FastAPI Ingestion Gateway (:8000) |
| - Local Leak Guard & Regex Redactor|             Payload)             | - Statistical Anomaly Engine (MAD)  |
| - SQLite Crash-Resilient Buffer    |                                  | - 120s Dependency Merge Graph       |
| - Local Egress Proof API (:9100)   |                                  | - Supabase PostgreSQL Database      |
+------------------------------------+                                  +-------------------------------------+
```

1. **Tier 1 (Inside the Department)**:
   - Evaluates telemetry against the **Default-Deny Allow-List (Policy v1)**.
   - Scrubs Aadhaar numbers (Verhoeff checksum), bank account numbers, IFSC codes, passwords, API keys, and JWTs before storage or transmission.
   - Buffers records in local SQLite with deterministic payload IDs (`{collector_id}-{seq:06d}`).
   - Runs local audit API at `http://localhost:9100/local/egress` to mathematically prove what left the department.
2. **Tier 2 (Central SaaS & Citizen Portal)**:
   - Validates collector API key hashes and verifies payload SHA-256 digests.
   - Detects anomalies using 5-minute rolling median & MAD (robust z-score > 4).
   - Correlates multi-service alert storms into a single incident with explainable probable cause.
   - Escalates severity based on proximity to citizen application deadlines.
   - Exposes clean, zero-leak citizen status at `/status`.

---

## 📂 Project Structure

```
hack/
├── contracts/          # Pydantic v2 & JSON Schema contracts (NormalisedEvent, EgressPayload, etc.)
├── collector/          # Tier 1 Python Agent, Privacy Filter, SQLite Buffer, Local API (:9100)
├── backend/            # Tier 2 FastAPI SaaS Ingestion, AIOps Engine, Supabase Models (:8000)
├── frontend/           # React 18 + Vite + Tailwind CSS + shadcn/ui Dashboard (:5173)
├── scripts/            # Database seed, demo reset, replay validation scripts
├── design/             # Original Stitch design exports and visual specifications
├── docs/               # Problem statement, specification, and demo walkthrough guides
├── docker-compose.yml  # Local multi-container deployment
├── Makefile            # Developer automation commands
└── SPEC.md             # Single Source of Truth technical specification
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- A Supabase project (PostgreSQL database & Auth)

### 2. Environment Setup
Copy the environment template files and fill in your Supabase credentials:
```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp collector/.env.example collector/.env
cp frontend/.env.example frontend/.env
```

### 3. Database Initialization & Seed
```bash
python scripts/seed.py
```

### 4. Running the Stack
You can start all components using the Makefile:
- Start SaaS Backend: `make dev-backend` (Runs on `http://localhost:8000`)
- Start Local Collector: `make dev-collector` (Runs on `http://localhost:9100`)
- Start Dashboard: `make dev-frontend` (Runs on `http://localhost:5173`)

### 5. Running Tests
```bash
make test
```

### 6. Resetting the Hackathon Demo
```bash
make reset-demo
```
This restores 5 minutes of normal baseline history, clears active incidents, and resets all scenario injection flags.

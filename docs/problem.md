# CICADA: Privacy-Aware AIOps Observability for Public Sector Infrastructure

## Problem Statement

Public sector citizen services—such as the State Education Department's **National & State Scholarship Application Portal**—face massive spikes in citizen traffic as application deadlines approach. During peak hours, subtle infrastructure bottlenecks (such as database connection pool exhaustion or query contention) cascade rapidly into application server timeouts, network retry storms, authentication handshake failures, and complete portal degradation for hundreds of thousands of students and parents.

Operational IT teams in government face three critical dilemmas that existing commercial Application Performance Monitoring (APM) and AIOps tools fail to address:

### 1. Privacy, Data Sovereignty, and Regulatory Compliance (DPDP Act 2023 & CERT-In)
Commercial SaaS observability tools (such as Datadog, Dynatrace, or New Relic) ingest raw application logs, error traces, and SQL queries directly into multi-tenant cloud backends. In government deployments, application logs frequently contain highly sensitive Citizen Identifiable Information (PII) and credentials, including:
- 12-digit Aadhaar numbers and demographic identifiers
- Citizen bank account numbers and IFSC codes
- Raw SQL queries containing student names, phone numbers, and caste/income certificates
- Passwords, session tokens, JWTs, and private keys

Under India's **Digital Personal Data Protection (DPDP) Act 2023**, **CERT-In Directions**, and **MeitY Cloud Security Guidelines**, sending raw citizen PII or un-redacted credentials to central SaaS or third-party cloud analytics is a severe regulatory violation. Existing tools place the burden of scrubbing on developers, which inevitably leaks sensitive data.

### 2. Alert Fatigue, Cascading Failures, and Black-Box AIOps
When a downstream service degrades (e.g., `scholarship_db` connection pool starvation), every dependent service starts alerting simultaneously:
- Database response time breaches SLAs (6,500 ms)
- Portal application server threads exhaust, throwing HTTP 504 / slow responses (8,500 ms)
- Local servers experience memory and CPU saturation
- Authentication services timeout on session validations

This creates an alert storm where on-call engineers are inundated with dozens of uncoordinated alerts. Moreover, standard "AI" black-box machine learning models cannot provide transparent, legally defensible justifications for why an incident was triggered or what caused it. Government IT administrators require transparent, deterministic, explainable correlation:
- Grouping related alerts along service dependency topology within a temporal window (e.g., 120 seconds).
- Reducing noise (e.g., 4 correlated alerts merged into 1 actionable incident).
- Attributing probable root cause using transparent heuristic scoring (considering topological upstream position, earliest anomaly timestamp, and signal magnitude).
- Providing **Leave-One-Signal-Out** feature importance verification so operators can see exactly how each metric contributes to the root cause determination.
- Automatically elevating severity when an application deadline is near (e.g., within 3 days).

### 3. Edge Resilience, Sovereign Enclaves, and Store-and-Forward Assurance
Government departmental servers often operate in isolated VPCs, on-premise state data centers, or district branch offices with transient or restricted Internet uplinks.
- If the central SaaS platform experiences an outage or network peering fails, traditional monitoring collectors drop telemetry packets or crash.
- CICADA requires a **two-tier architecture**: a sovereign Tier 1 local collector running inside the departmental boundary with a persistent, crash-resilient SQLite buffer.
- Telemetry must be stored locally with deterministic, immutable payload IDs.
- When uplink connectivity is restored, the collector must replay payloads sequentially with **zero telemetry loss**, **zero payload regeneration**, and backend cryptographic deduplication and out-of-order reassembly.

---

## The CICADA Solution

CICADA delivers a **Privacy-First, Resilient AIOps Observability Platform**:
1. **Tier 1 (Inside Department Enclave)**:
   - Local Collector with Input Adapters and Synthetic Generator
   - Local Leak Guard & Regex/Verhoeff privacy engine (quarantining Aadhaar, bank accounts, credentials at the source)
   - Default-Deny Allow-List Policy (v1) ensuring only approved telemetry metadata crosses the network boundary
   - Local Egress Proof Log & API (`http://localhost:9100/local/egress`) cryptographically proving that only sanitized metrics leave the department
   - SQLite Persistent Queue with exponential backoff and store-and-forward replay
2. **Tier 2 (Central SaaS Backend & Citizen Portal)**:
   - FastAPI Ingestion Gateway with SHA-256 payload verification and deduplication
   - Tenant isolation via SHA-256 API Key hashes and Supabase Auth JWT
   - Statistical anomaly detection (5-minute rolling median & MAD baseline, 10-second analysis windows, robust z-score > 4)
   - Causal graph correlation & Leave-One-Signal-Out explanation engine
   - Human-in-the-loop simulated remediation with automated guardrails, policy validation, approval workflows, and rollback plans
   - Zero-leak Public Citizen Status Page communicating transparent portal health to students and families without exposing internal infrastructure telemetry.

"""
Tuning parameters and thresholds for CICADA AIOps Engine.
Centralized configuration file matching SPEC.md.
"""

COLLECTION_INTERVAL_SEC = 2.0
ANALYSIS_WINDOW_SEC = 10.0
ALERT_CONSECUTIVE_WINDOWS = 3
ALERT_CLOSE_CONSECUTIVE_WINDOWS = 3
COLLECTOR_OFFLINE_SEC = 60.0
INCIDENT_MERGE_WINDOW_SEC = 120.0
DEADLINE_THRESHOLD_DAYS = 3

# Statistical Anomaly Detection Thresholds
Z_SCORE_THRESHOLD = 4.0
RATIO_THRESHOLD = 2.0
SEVERE_DEVIATION_MULTIPLIER = 10.0  # 10x baseline causes 'Poor' state

# Known normal baselines for bootstrap
DEFAULT_BASELINES = {
    "scholarship_db": {"db.response_ms": 50.0},
    "portal_app": {"http.response_ms": 300.0},
    "local_server": {"system.cpu_pct": 40.0, "system.memory_pct": 52.0},
    "office_network": {"network.latency_ms": 38.0, "network.packet_loss_pct": 0.2},
    "auth_service": {"auth.failed_logins": 1.0},
}

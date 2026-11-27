"""
Automated test verifying SQLite persistent buffer resilience during a SaaS outage.
Requirement from Part 7 (A4):
1. Produces 20 payloads while SaaS is offline / returning 503.
2. Verifies local buffer queue grows to 20.
3. Restores SaaS connection.
4. Asserts all 20 payloads arrive exactly once, oldest first, with zero loss and zero duplicates.
"""

import os
from unittest.mock import MagicMock, patch
import pytest
from collector.sender import CollectorSender


def test_buffer_outage_and_store_and_forward_replay(tmp_path):
    db_file = str(tmp_path / "test_buffer.db")
    sender = CollectorSender(
        saas_url="http://fake-saas.local",
        collector_id="collector-test-replay",
        api_key="test_key_abc",
        buffer_db_path=db_file
    )

    # STEP 1: Generate 20 payloads during SaaS outage (SaaS unreachable)
    received_at_saas = []
    generated_payload_ids = []

    for _ in range(20):
        payload = sender.step_collect_and_buffer()
        generated_payload_ids.append(payload.payload_id)

    # Verify that exactly 20 payloads are queued in the local SQLite buffer
    buffer_depth = sender.buffer.get_buffer_depth()
    assert buffer_depth == 20, f"Expected 20 queued payloads, got {buffer_depth}"

    # STEP 2: Attempt flush while SaaS is failing (returns 503 Service Unavailable)
    mock_outage_response = MagicMock()
    mock_outage_response.status_code = 503

    with patch("requests.post", return_value=mock_outage_response):
        delivered = sender.flush_pending_payloads()
        assert delivered == 0, "No payloads should be delivered during outage"
        # Buffer depth remains exactly 20
        assert sender.buffer.get_buffer_depth() == 20

    # STEP 3: Restore SaaS connection.
    # SaaS mock tracks received IDs and returns 200 OK with accepted list
    def mock_saas_ingest(url, data=None, headers=None, timeout=None):
        import json
        payload_dict = json.loads(data)
        pid = payload_dict["payload_id"]
        received_at_saas.append(pid)
        res = MagicMock()
        res.status_code = 200
        res.json.return_value = {"accepted": [pid], "duplicate": []}
        return res

    with patch("requests.post", side_effect=mock_saas_ingest):
        delivered = sender.flush_pending_payloads()
        assert delivered == 20, f"Expected 20 delivered payloads, got {delivered}"

    # STEP 4: Assertions on Store-and-Forward Replay:
    # 1. Local buffer is now empty (0 pending payloads)
    assert sender.buffer.get_buffer_depth() == 0

    # 2. All 20 generated payloads arrived at SaaS
    assert len(received_at_saas) == 20
    assert received_at_saas == generated_payload_ids, "Payloads must arrive in exact chronological FIFO sequence"

    # 3. No duplicates
    assert len(set(received_at_saas)) == 20

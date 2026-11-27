"""
Entrypoint for CICADA Local Collector agent & Local Egress API.
Runs the 2-second collection & buffer replay loop alongside the FastAPI server on port 9100.
"""

import sys
import os
import time
import threading
import uvicorn
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# Add root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from collector.sender import CollectorSender
from collector.api import app, set_sender


def run_collection_loop(sender: CollectorSender):
    print(f"[Collector Agent] Initializing collection loop for {sender.collector_id}...")
    sender.is_running = True
    last_heartbeat = 0

    while sender.is_running:
        try:
            # 1. Collect telemetry, filter locally, enqueue in SQLite buffer
            sender.step_collect_and_buffer()

            # 2. Flush pending payloads to SaaS backend
            sender.flush_pending_payloads()

            # 3. Heartbeat check-in every 10 seconds
            now = time.time()
            if now - last_heartbeat >= 10.0:
                sender.send_heartbeat()
                last_heartbeat = now

        except Exception as e:
            print(f"[Collector Loop Error] {e}")

        # Sleep for 2 seconds (batching interval)
        time.sleep(2.0)


def main():
    saas_url = os.getenv("SAAS_URL", "http://localhost:8000")
    collector_id = os.getenv("COLLECTOR_ID", "collector-edu-office-01")
    api_key = os.getenv("COLLECTOR_API_KEY", "cicada_collector_live_key_01")

    sender = CollectorSender(saas_url=saas_url, collector_id=collector_id, api_key=api_key)
    set_sender(sender)

    # Start collection thread
    thread = threading.Thread(target=run_collection_loop, args=(sender,), daemon=True)
    thread.start()

    print(f"[Collector Egress API] Starting on http://0.0.0.0:9100")
    uvicorn.run(app, host="0.0.0.0", port=9100, log_level="warning")


if __name__ == "__main__":
    main()

"""
Entry point for the laptop agent.
Collects metrics, POSTs to the backend, prints recommendations.
"""

import json
import signal
import sys
import time

import requests

from collector import collect
from config import API_TOKEN, API_URL, INTERVAL_SECONDS

_running = True


def _handle_sigint(sig, frame):
    global _running
    print("\nShutting down laptop agent…")
    _running = False


signal.signal(signal.SIGINT, _handle_sigint)


def run() -> None:
    print(f"Laptop agent started. Reporting to {API_URL} every {INTERVAL_SECONDS}s.")
    while _running:
        try:
            payload = collect()
            resp = requests.post(
                API_URL,
                json=payload,
                headers={"X-API-Token": API_TOKEN},
                timeout=15,
            )
            if resp.status_code in (200, 201):
                recs = resp.json()
                print(f"\n[{time.strftime('%H:%M:%S')}] Metrics submitted. Recommendations:")
                for rec in recs:
                    sev = rec.get("severity", "info").upper()
                    print(f"  [{sev}] {rec.get('title')} — {rec.get('description', '')[:80]}…")
            else:
                print(f"[WARN] Backend responded {resp.status_code}: {resp.text[:120]}")
        except requests.exceptions.ConnectionError:
            print("[ERROR] Cannot connect to backend. Is it running?")
        except Exception as exc:  # noqa: BLE001
            print(f"[ERROR] Unexpected error: {exc}")

        if _running:
            time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    run()

"""
Laptop agent configuration.
"""

import hashlib
import os
import socket
import uuid as _uuid

from dotenv import load_dotenv

load_dotenv()

API_URL: str = os.getenv("API_URL", "http://localhost:8000/api/metrics")
API_TOKEN: str = os.getenv("API_TOKEN", "changeme-secret")
INTERVAL_SECONDS: int = int(os.getenv("INTERVAL_SECONDS", "60"))


def _generate_device_id() -> str:
    """Generate a stable device ID from hostname + MAC address."""
    hostname = socket.gethostname()
    try:
        mac = hex(_uuid.getnode())[2:]
    except Exception:
        mac = "000000000000"
    raw = f"{hostname}-{mac}"
    return "laptop-" + hashlib.sha256(raw.encode()).hexdigest()[:16]


DEVICE_ID: str = os.getenv("DEVICE_ID", _generate_device_id())

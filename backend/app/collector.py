"""
Shared collector utilities — payload validation and device-type detection.
"""

from typing import Any, Dict

from .schemas import MetricPayload


VALID_DEVICE_TYPES = {"laptop", "mobile", "desktop"}


def normalize_payload(data: Dict[str, Any]) -> MetricPayload:
    """Validate and normalize a raw incoming dict into a MetricPayload."""
    payload = MetricPayload(**data)

    # clamp percentages to 0-100
    for field in (
        "cpu_percent",
        "memory_percent",
        "disk_percent",
        "battery_percent",
        "gpu_percent",
        "gpu_memory_percent",
    ):
        value = getattr(payload, field)
        if value is not None:
            setattr(payload, field, max(0.0, min(100.0, float(value))))

    # clamp sizes to non-negative
    for field in ("memory_total_gb", "disk_total_gb"):
        value = getattr(payload, field)
        if value is not None:
            setattr(payload, field, max(0.0, float(value)))

    # normalize device_type
    if payload.device_type not in VALID_DEVICE_TYPES:
        payload.device_type = "laptop"

    return payload


def detect_device_type(payload: MetricPayload) -> str:
    """Return the device type from the payload, falling back to 'laptop'."""
    if payload.device_type in VALID_DEVICE_TYPES:
        return payload.device_type
    return "laptop"

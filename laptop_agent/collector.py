"""
Laptop metric collector using psutil (and optionally GPUtil).
"""

import platform
import socket
from typing import Any, Dict, Optional

import psutil

try:
    import GPUtil  # type: ignore

    _GPUTIL_AVAILABLE = True
except ImportError:
    _GPUTIL_AVAILABLE = False

from config import DEVICE_ID


def _get_gpu_stats() -> Dict[str, Optional[float]]:
    if not _GPUTIL_AVAILABLE:
        return {"gpu_percent": None, "gpu_memory_percent": None, "gpu_temp": None}
    try:
        gpus = GPUtil.getGPUs()
        if not gpus:
            return {"gpu_percent": None, "gpu_memory_percent": None, "gpu_temp": None}
        gpu = gpus[0]
        mem_percent = (gpu.memoryUsed / gpu.memoryTotal * 100.0) if gpu.memoryTotal else None
        return {
            "gpu_percent": float(gpu.load * 100),
            "gpu_memory_percent": mem_percent,
            "gpu_temp": float(gpu.temperature),
        }
    except Exception:
        return {"gpu_percent": None, "gpu_memory_percent": None, "gpu_temp": None}


def collect() -> Dict[str, Any]:
    """Collect current system metrics and return the payload dict."""
    cpu_percent = psutil.cpu_percent(interval=1)

    mem = psutil.virtual_memory()
    memory_percent = mem.percent
    memory_total_gb = mem.total / (1024 ** 3)

    disk = psutil.disk_usage("/")
    disk_percent = disk.percent
    disk_total_gb = disk.total / (1024 ** 3)

    battery_percent: Optional[float] = None
    battery_plugged: Optional[bool] = None
    batt = psutil.sensors_battery()
    if batt is not None:
        battery_percent = batt.percent
        battery_plugged = batt.power_plugged

    net = psutil.net_io_counters()
    network_bytes_sent = float(net.bytes_sent)
    network_bytes_recv = float(net.bytes_recv)

    gpu_stats = _get_gpu_stats()

    return {
        "device_id": DEVICE_ID,
        "device_type": "laptop",
        "os": platform.system(),
        "os_version": platform.version(),
        "hostname": socket.gethostname(),
        "cpu_percent": cpu_percent,
        "memory_percent": memory_percent,
        "memory_total_gb": round(memory_total_gb, 2),
        "disk_percent": disk_percent,
        "disk_total_gb": round(disk_total_gb, 2),
        "battery_percent": battery_percent,
        "battery_plugged": battery_plugged,
        "network_bytes_sent": network_bytes_sent,
        "network_bytes_recv": network_bytes_recv,
        **gpu_stats,
    }

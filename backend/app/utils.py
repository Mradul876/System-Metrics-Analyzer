"""
Helper utilities — health score and status calculation.
"""

from typing import Optional

from .schemas import MetricPayload


def calculate_health_score(metric: MetricPayload) -> float:
    """
    Return a 0-100 health score where 100 is perfect health.
    Weights: CPU 30%, Memory 25%, Disk 20%, Battery 15%, GPU 10%.
    Metrics that are absent are excluded from the weighted average.
    """
    weights = {
        "cpu": 0.30,
        "memory": 0.25,
        "disk": 0.20,
        "battery": 0.15,
        "gpu": 0.10,
    }

    scores = {}

    if metric.cpu_percent is not None:
        scores["cpu"] = 100.0 - metric.cpu_percent

    if metric.memory_percent is not None:
        scores["memory"] = 100.0 - metric.memory_percent

    if metric.disk_percent is not None:
        scores["disk"] = 100.0 - metric.disk_percent

    if metric.battery_percent is not None:
        scores["battery"] = metric.battery_percent  # higher battery = better

    if metric.gpu_percent is not None:
        scores["gpu"] = 100.0 - metric.gpu_percent

    if not scores:
        return 100.0

    total_weight = sum(weights[k] for k in scores)
    weighted_sum = sum(scores[k] * weights[k] for k in scores)
    health = weighted_sum / total_weight

    return round(max(0.0, min(100.0, health)), 1)


def get_health_status(score: float) -> str:
    """Return 'healthy', 'warning', or 'critical' based on health score."""
    if score >= 70:
        return "healthy"
    if score >= 40:
        return "warning"
    return "critical"

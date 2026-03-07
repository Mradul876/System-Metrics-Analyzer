"""
Rule-based recommendation engine.
Takes a MetricPayload (latest snapshot) and returns a list of recommendations.
"""

from typing import List

from .schemas import MetricPayload, RecommendationResponse


def generate_recommendations(payload: MetricPayload) -> List[RecommendationResponse]:
    recs: List[RecommendationResponse] = []

    # ── CPU ──────────────────────────────────────────────────────────────────
    if payload.cpu_percent is not None:
        if payload.cpu_percent > 85:
            recs.append(
                RecommendationResponse(
                    category="cpu",
                    severity="critical",
                    title="High CPU Usage Detected",
                    description=(
                        f"CPU usage is at {payload.cpu_percent:.1f}%. "
                        "Consider closing resource-heavy applications or background processes. "
                        "If this persists, an upgrade to a faster processor may be warranted."
                    ),
                )
            )
        elif payload.cpu_percent > 70:
            recs.append(
                RecommendationResponse(
                    category="cpu",
                    severity="warning",
                    title="Elevated CPU Usage",
                    description=(
                        f"CPU usage is at {payload.cpu_percent:.1f}%. "
                        "Monitor running processes and consider closing unnecessary applications."
                    ),
                )
            )

    # ── Memory ───────────────────────────────────────────────────────────────
    if payload.memory_percent is not None:
        if payload.memory_percent > 90:
            recs.append(
                RecommendationResponse(
                    category="memory",
                    severity="critical",
                    title="Critical Memory Usage",
                    description=(
                        f"Memory usage is at {payload.memory_percent:.1f}%. "
                        "Close applications immediately to prevent system instability. "
                        "Consider adding more RAM to your device."
                    ),
                )
            )
        elif payload.memory_percent > 80:
            recs.append(
                RecommendationResponse(
                    category="memory",
                    severity="warning",
                    title="High Memory Usage",
                    description=(
                        f"Memory usage is at {payload.memory_percent:.1f}%. "
                        "Close unused applications or browser tabs to free memory. "
                        "Adding more RAM could improve performance."
                    ),
                )
            )

    # ── Disk ─────────────────────────────────────────────────────────────────
    if payload.disk_percent is not None:
        if payload.disk_percent > 95:
            recs.append(
                RecommendationResponse(
                    category="disk",
                    severity="critical",
                    title="Disk Almost Full",
                    description=(
                        f"Disk usage is at {payload.disk_percent:.1f}%. "
                        "Delete unnecessary files, empty the trash, and uninstall unused applications "
                        "immediately to avoid system failures."
                    ),
                )
            )
        elif payload.disk_percent > 90:
            recs.append(
                RecommendationResponse(
                    category="disk",
                    severity="warning",
                    title="High Disk Usage",
                    description=(
                        f"Disk usage is at {payload.disk_percent:.1f}%. "
                        "Run disk cleanup utilities, remove temporary files, and consider "
                        "moving data to external storage or cloud."
                    ),
                )
            )

    # ── Battery ──────────────────────────────────────────────────────────────
    if payload.battery_percent is not None and payload.battery_plugged is not None:
        if payload.battery_percent < 10 and not payload.battery_plugged:
            recs.append(
                RecommendationResponse(
                    category="battery",
                    severity="critical",
                    title="Battery Critically Low",
                    description=(
                        f"Battery is at {payload.battery_percent:.1f}% and not charging. "
                        "Connect your charger immediately to avoid sudden shutdown and data loss."
                    ),
                )
            )
        elif payload.battery_percent < 20 and not payload.battery_plugged:
            recs.append(
                RecommendationResponse(
                    category="battery",
                    severity="warning",
                    title="Low Battery",
                    description=(
                        f"Battery is at {payload.battery_percent:.1f}% and not charging. "
                        "Connect your charger soon to keep working without interruption."
                    ),
                )
            )

    # ── GPU Temperature ───────────────────────────────────────────────────────
    if payload.gpu_temp is not None:
        if payload.gpu_temp > 90:
            recs.append(
                RecommendationResponse(
                    category="gpu",
                    severity="critical",
                    title="GPU Temperature Critical",
                    description=(
                        f"GPU temperature is {payload.gpu_temp:.1f}°C. "
                        "Reduce GPU load immediately. Check cooling, clean fans, and ensure "
                        "adequate airflow to prevent hardware damage."
                    ),
                )
            )
        elif payload.gpu_temp > 80:
            recs.append(
                RecommendationResponse(
                    category="gpu",
                    severity="warning",
                    title="High GPU Temperature",
                    description=(
                        f"GPU temperature is {payload.gpu_temp:.1f}°C. "
                        "Consider reducing GPU-intensive workloads and improving system cooling."
                    ),
                )
            )

    # ── GPU Memory ───────────────────────────────────────────────────────────
    if payload.gpu_memory_percent is not None:
        if payload.gpu_memory_percent > 95:
            recs.append(
                RecommendationResponse(
                    category="gpu",
                    severity="critical",
                    title="GPU Memory Almost Full",
                    description=(
                        f"GPU memory usage is at {payload.gpu_memory_percent:.1f}%. "
                        "Close GPU-intensive applications (games, 3D rendering, ML training) "
                        "to prevent out-of-memory errors."
                    ),
                )
            )
        elif payload.gpu_memory_percent > 85:
            recs.append(
                RecommendationResponse(
                    category="gpu",
                    severity="warning",
                    title="High GPU Memory Usage",
                    description=(
                        f"GPU memory usage is at {payload.gpu_memory_percent:.1f}%. "
                        "Consider closing GPU-heavy applications or reducing texture/resolution settings."
                    ),
                )
            )

    # ── Network ───────────────────────────────────────────────────────────────
    if payload.network_bytes_sent is not None and payload.network_bytes_recv is not None:
        total_mb = (payload.network_bytes_sent + payload.network_bytes_recv) / (1024 * 1024)
        if total_mb > 500:
            recs.append(
                RecommendationResponse(
                    category="network",
                    severity="warning",
                    title="High Network Usage",
                    description=(
                        f"Network throughput is {total_mb:.1f} MB in this interval. "
                        "Check for background downloads, updates, or unexpected data transfers."
                    ),
                )
            )

    # ── General health tip ────────────────────────────────────────────────────
    if not recs:
        recs.append(
            RecommendationResponse(
                category="general",
                severity="info",
                title="System Running Smoothly",
                description="All monitored metrics are within normal ranges. Keep up the good work!",
            )
        )

    return recs

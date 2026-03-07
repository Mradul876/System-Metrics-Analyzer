from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Incoming payload from agents
# ---------------------------------------------------------------------------

class MetricPayload(BaseModel):
    device_id: str
    device_type: str = "laptop"  # laptop / mobile / desktop
    os: Optional[str] = None
    os_version: Optional[str] = None
    hostname: Optional[str] = None

    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    memory_total_gb: Optional[float] = None
    disk_percent: Optional[float] = None
    disk_total_gb: Optional[float] = None
    battery_percent: Optional[float] = None
    battery_plugged: Optional[bool] = None
    network_bytes_sent: Optional[float] = None
    network_bytes_recv: Optional[float] = None
    gpu_percent: Optional[float] = None
    gpu_memory_percent: Optional[float] = None
    gpu_temp: Optional[float] = None

    extra: Optional[Dict[str, Any]] = Field(default=None)


# ---------------------------------------------------------------------------
# API responses
# ---------------------------------------------------------------------------

class RecommendationResponse(BaseModel):
    id: Optional[UUID] = None
    timestamp: Optional[datetime] = None
    category: str
    severity: str
    title: str
    description: str
    resolved: bool = False

    model_config = {"from_attributes": True}


class MetricResponse(BaseModel):
    id: UUID
    timestamp: datetime
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    memory_total_gb: Optional[float] = None
    disk_percent: Optional[float] = None
    disk_total_gb: Optional[float] = None
    battery_percent: Optional[float] = None
    battery_plugged: Optional[bool] = None
    network_bytes_sent: Optional[float] = None
    network_bytes_recv: Optional[float] = None
    gpu_percent: Optional[float] = None
    gpu_memory_percent: Optional[float] = None
    gpu_temp: Optional[float] = None
    health_score: Optional[float] = None
    health_status: Optional[str] = None

    model_config = {"from_attributes": True}


class DeviceResponse(BaseModel):
    id: UUID
    device_id: str
    device_type: str
    os: Optional[str] = None
    os_version: Optional[str] = None
    hostname: Optional[str] = None
    first_seen: datetime
    last_seen: datetime
    latest_metric: Optional[MetricResponse] = None

    model_config = {"from_attributes": True}


class DeviceDetailResponse(DeviceResponse):
    metrics: List[MetricResponse] = []
    recommendations: List[RecommendationResponse] = []

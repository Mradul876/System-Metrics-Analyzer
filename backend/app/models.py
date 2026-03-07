import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Device(Base):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(String, unique=True, nullable=False, index=True)
    device_type = Column(String, nullable=False)  # laptop / mobile / desktop
    os = Column(String, nullable=True)
    os_version = Column(String, nullable=True)
    hostname = Column(String, nullable=True)
    first_seen = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    last_seen = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    snapshots = relationship("MetricSnapshot", back_populates="device", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="device", cascade="all, delete-orphan")


class MetricSnapshot(Base):
    __tablename__ = "metric_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)

    cpu_percent = Column(Float, nullable=True)
    memory_percent = Column(Float, nullable=True)
    memory_total_gb = Column(Float, nullable=True)
    disk_percent = Column(Float, nullable=True)
    disk_total_gb = Column(Float, nullable=True)
    battery_percent = Column(Float, nullable=True)
    battery_plugged = Column(Boolean, nullable=True)
    network_bytes_sent = Column(Float, nullable=True)
    network_bytes_recv = Column(Float, nullable=True)
    gpu_percent = Column(Float, nullable=True)
    gpu_memory_percent = Column(Float, nullable=True)
    gpu_temp = Column(Float, nullable=True)
    raw_json = Column(JSONB, nullable=True)

    device = relationship("Device", back_populates="snapshots")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)
    category = Column(String, nullable=False)  # cpu/memory/disk/battery/network/gpu/general
    severity = Column(String, nullable=False)  # info/warning/critical
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    resolved = Column(Boolean, default=False, nullable=False)

    device = relationship("Device", back_populates="recommendations")

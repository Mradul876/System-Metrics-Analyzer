"""
FastAPI entry point for the Universal Performance Recommender backend.
"""

import logging
from contextlib import asynccontextmanager
from typing import List
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Security, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from .collector import normalize_payload
from .config import API_SECRET_TOKEN, DATABASE_URL
from .models import Base, Device, MetricSnapshot, Recommendation
from .recommendation import generate_recommendations
from .scheduler import start_scheduler, stop_scheduler
from .schemas import (
    DeviceDetailResponse,
    DeviceResponse,
    MetricPayload,
    MetricResponse,
    RecommendationResponse,
)
from .utils import calculate_health_score, get_health_status

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Database ─────────────────────────────────────────────────────────────────
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Auth ─────────────────────────────────────────────────────────────────────
api_key_header = APIKeyHeader(name="X-API-Token", auto_error=False)


def verify_token(token: str = Security(api_key_header)):
    if token != API_SECRET_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API token.",
        )
    return token


# ── Lifespan ──────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created / verified.")
    scheduler = start_scheduler(SessionLocal)
    yield
    stop_scheduler()


# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Universal Performance Recommender",
    description="Collects device performance metrics and provides recommendations.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Helper ────────────────────────────────────────────────────────────────────
def _metric_to_response(snapshot: MetricSnapshot, payload_like=None) -> MetricResponse:
    """Convert ORM snapshot to MetricResponse, adding health score."""
    if payload_like is None:
        payload_like = MetricPayload(
            device_id="",
            cpu_percent=snapshot.cpu_percent,
            memory_percent=snapshot.memory_percent,
            disk_percent=snapshot.disk_percent,
            battery_percent=snapshot.battery_percent,
            gpu_percent=snapshot.gpu_percent,
        )
    score = calculate_health_score(payload_like)
    return MetricResponse(
        id=snapshot.id,
        timestamp=snapshot.timestamp,
        cpu_percent=snapshot.cpu_percent,
        memory_percent=snapshot.memory_percent,
        memory_total_gb=snapshot.memory_total_gb,
        disk_percent=snapshot.disk_percent,
        disk_total_gb=snapshot.disk_total_gb,
        battery_percent=snapshot.battery_percent,
        battery_plugged=snapshot.battery_plugged,
        network_bytes_sent=snapshot.network_bytes_sent,
        network_bytes_recv=snapshot.network_bytes_recv,
        gpu_percent=snapshot.gpu_percent,
        gpu_memory_percent=snapshot.gpu_memory_percent,
        gpu_temp=snapshot.gpu_temp,
        health_score=score,
        health_status=get_health_status(score),
    )


# ── Endpoints ─────────────────────────────────────────────────────────────────
@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post(
    "/api/metrics",
    response_model=List[RecommendationResponse],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_token)],
)
def submit_metrics(raw_payload: MetricPayload, db: Session = Depends(get_db)):
    payload = normalize_payload(raw_payload.model_dump())

    # Upsert device
    device = db.query(Device).filter(Device.device_id == payload.device_id).first()
    if device is None:
        device = Device(
            device_id=payload.device_id,
            device_type=payload.device_type,
            os=payload.os,
            os_version=payload.os_version,
            hostname=payload.hostname,
        )
        db.add(device)
        db.flush()
    else:
        device.device_type = payload.device_type
        device.os = payload.os or device.os
        device.os_version = payload.os_version or device.os_version
        device.hostname = payload.hostname or device.hostname
        from datetime import datetime, timezone
        device.last_seen = datetime.now(timezone.utc)

    # Store snapshot
    snapshot = MetricSnapshot(
        device_id=device.id,
        cpu_percent=payload.cpu_percent,
        memory_percent=payload.memory_percent,
        memory_total_gb=payload.memory_total_gb,
        disk_percent=payload.disk_percent,
        disk_total_gb=payload.disk_total_gb,
        battery_percent=payload.battery_percent,
        battery_plugged=payload.battery_plugged,
        network_bytes_sent=payload.network_bytes_sent,
        network_bytes_recv=payload.network_bytes_recv,
        gpu_percent=payload.gpu_percent,
        gpu_memory_percent=payload.gpu_memory_percent,
        gpu_temp=payload.gpu_temp,
        raw_json=payload.model_dump(),
    )
    db.add(snapshot)

    # Generate & store recommendations
    recs = generate_recommendations(payload)
    db_recs = []
    for rec in recs:
        db_rec = Recommendation(
            device_id=device.id,
            category=rec.category,
            severity=rec.severity,
            title=rec.title,
            description=rec.description,
        )
        db.add(db_rec)
        db_recs.append(db_rec)

    db.commit()

    # Refresh to get generated IDs/timestamps
    for r in db_recs:
        db.refresh(r)

    return [
        RecommendationResponse(
            id=r.id,
            timestamp=r.timestamp,
            category=r.category,
            severity=r.severity,
            title=r.title,
            description=r.description,
            resolved=r.resolved,
        )
        for r in db_recs
    ]


@app.get(
    "/api/devices",
    response_model=List[DeviceResponse],
    dependencies=[Depends(verify_token)],
)
def list_devices(db: Session = Depends(get_db)):
    devices = db.query(Device).order_by(Device.last_seen.desc()).all()
    result = []
    for dev in devices:
        latest = (
            db.query(MetricSnapshot)
            .filter(MetricSnapshot.device_id == dev.id)
            .order_by(MetricSnapshot.timestamp.desc())
            .first()
        )
        latest_metric = _metric_to_response(latest) if latest else None
        result.append(
            DeviceResponse(
                id=dev.id,
                device_id=dev.device_id,
                device_type=dev.device_type,
                os=dev.os,
                os_version=dev.os_version,
                hostname=dev.hostname,
                first_seen=dev.first_seen,
                last_seen=dev.last_seen,
                latest_metric=latest_metric,
            )
        )
    return result


@app.get(
    "/api/devices/{device_id}",
    response_model=DeviceDetailResponse,
    dependencies=[Depends(verify_token)],
)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found.")

    snapshots = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.device_id == device.id)
        .order_by(MetricSnapshot.timestamp.desc())
        .limit(100)
        .all()
    )
    metrics = [_metric_to_response(s) for s in snapshots]

    recs = (
        db.query(Recommendation)
        .filter(Recommendation.device_id == device.id)
        .order_by(Recommendation.timestamp.desc())
        .limit(50)
        .all()
    )
    recommendations = [
        RecommendationResponse(
            id=r.id,
            timestamp=r.timestamp,
            category=r.category,
            severity=r.severity,
            title=r.title,
            description=r.description,
            resolved=r.resolved,
        )
        for r in recs
    ]

    latest_metric = metrics[0] if metrics else None

    return DeviceDetailResponse(
        id=device.id,
        device_id=device.device_id,
        device_type=device.device_type,
        os=device.os,
        os_version=device.os_version,
        hostname=device.hostname,
        first_seen=device.first_seen,
        last_seen=device.last_seen,
        latest_metric=latest_metric,
        metrics=metrics,
        recommendations=recommendations,
    )


@app.get(
    "/api/devices/{device_id}/recommendations",
    response_model=List[RecommendationResponse],
    dependencies=[Depends(verify_token)],
)
def get_device_recommendations(device_id: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found.")

    recs = (
        db.query(Recommendation)
        .filter(Recommendation.device_id == device.id)
        .order_by(Recommendation.timestamp.desc())
        .limit(50)
        .all()
    )
    return [
        RecommendationResponse(
            id=r.id,
            timestamp=r.timestamp,
            category=r.category,
            severity=r.severity,
            title=r.title,
            description=r.description,
            resolved=r.resolved,
        )
        for r in recs
    ]

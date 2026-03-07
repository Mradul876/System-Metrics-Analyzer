# Universal Performance Recommender

A full-stack application that collects device performance metrics from laptops and mobile devices, stores them in PostgreSQL, runs a rule-based recommendation engine, and visualises results on a React dashboard.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                      Docker Compose                              │
│                                                                  │
│  ┌──────────────┐    ┌──────────────────────┐    ┌───────────┐  │
│  │  PostgreSQL  │◄───│  Backend (FastAPI)   │◄───│ Dashboard │  │
│  │    :5432     │    │       :8000          │    │  :3000    │  │
│  └──────────────┘    └──────────────────────┘    └───────────┘  │
│                               ▲                                  │
└───────────────────────────────┼──────────────────────────────────┘
                                │  POST /api/metrics
                    ┌───────────┴───────────┐
                    │                       │
             ┌──────┴──────┐        ┌───────┴──────┐
             │ Laptop Agent │        │  Mobile App  │
             │  (psutil)    │        │  (Flutter)   │
             └─────────────┘        └──────────────┘
```

## Quick Start

```bash
# Clone the repo
git clone https://github.com/Mradul876/System-Metrics-Analyzer.git
cd System-Metrics-Analyzer

# Start all services
docker-compose up --build

# Dashboard → http://localhost:3000
# API docs  → http://localhost:8000/docs
```

## Running Components Individually

### Backend

```bash
cd backend
pip install -r requirements.txt
# Set env vars (or create .env)
export DATABASE_URL=postgresql://perf:perf@localhost:5432/perfdb
export API_SECRET_TOKEN=changeme-secret
uvicorn app.main:app --reload --port 8000
```

### Laptop Agent

```bash
cd laptop_agent
pip install -r requirements.txt
# Optionally create .env with API_URL and API_TOKEN
python run.py
```

### Dashboard (dev)

```bash
cd dashboard
npm install
REACT_APP_API_URL=http://localhost:8000 npm start
```

### Mobile App

```bash
cd mobile_app
flutter pub get
flutter run --dart-define=API_URL=http://<backend-ip>:8000 \
             --dart-define=API_TOKEN=changeme-secret
```

## API Documentation

Interactive Swagger UI is available at `http://localhost:8000/docs`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/metrics` | Submit device metrics; returns recommendations |
| `GET` | `/api/devices` | List all registered devices with latest metric summary |
| `GET` | `/api/devices/{device_id}` | Full metric history for a device |
| `GET` | `/api/devices/{device_id}/recommendations` | Latest recommendations for a device |
| `GET` | `/api/health` | Health check |

All endpoints (except `/api/health`) require the `X-API-Token` header.

## Environment Variables

### Backend

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://perf:perf@db:5432/perfdb` | PostgreSQL connection string |
| `API_SECRET_TOKEN` | `changeme-secret` | Bearer token for API auth |
| `CLEANUP_DAYS` | `30` | Retain metrics for this many days |

### Laptop Agent

| Variable | Default | Description |
|----------|---------|-------------|
| `API_URL` | `http://localhost:8000/api/metrics` | Backend endpoint |
| `API_TOKEN` | `changeme-secret` | Must match backend token |
| `DEVICE_ID` | Auto-generated | Unique identifier for this laptop |
| `INTERVAL_SECONDS` | `60` | Collection interval |

### Dashboard

| Variable | Default | Description |
|----------|---------|-------------|
| `REACT_APP_API_URL` | `http://localhost:8000` | Backend base URL |
| `REACT_APP_API_TOKEN` | `changeme-secret` | API token |

## Recommendation Rules

| Category | Condition | Severity |
|----------|-----------|----------|
| CPU | > 85% | critical |
| CPU | > 70% | warning |
| Memory | > 90% | critical |
| Memory | > 80% | warning |
| Disk | > 95% | critical |
| Disk | > 90% | warning |
| Battery | < 10%, not plugged | critical |
| Battery | < 20%, not plugged | warning |
| GPU Temp | > 90°C | critical |
| GPU Temp | > 80°C | warning |
| GPU Memory | > 95% | critical |
| GPU Memory | > 85% | warning |
| Network | > 500 MB/interval | warning |

## Health Score Formula

```
score = weighted_average(100 - cpu%, 100 - memory%, 100 - disk%, battery%, 100 - gpu%)
weights = cpu:30%, memory:25%, disk:20%, battery:15%, gpu:10%
```

| Score | Status |
|-------|--------|
| ≥ 70 | healthy 🟢 |
| 40–69 | warning 🟡 |
| < 40 | critical 🔴 |

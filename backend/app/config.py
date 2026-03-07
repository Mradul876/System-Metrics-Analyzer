import os

DATABASE_URL: str = os.getenv(
    "DATABASE_URL", "postgresql://perf:perf@db:5432/perfdb"
)

API_SECRET_TOKEN: str = os.getenv("API_SECRET_TOKEN", "changeme-secret")

CLEANUP_DAYS: int = int(os.getenv("CLEANUP_DAYS", "30"))

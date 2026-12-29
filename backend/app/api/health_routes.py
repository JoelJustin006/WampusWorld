"""Health-check API blueprint."""

from datetime import datetime, timezone
from flask import Blueprint, jsonify
from app.db.database import check_db_connection

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.get("/health")
def health_check():
    """Return backend and SQLite connectivity status."""
    db_ok = check_db_connection()
    payload = {
        "status": "ok" if db_ok else "degraded",
        "service": "wumpus-world-ai-lab-backend",
        "database": "connected" if db_ok else "disconnected",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return jsonify(payload), (200 if db_ok else 503)

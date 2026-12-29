"""Tests for the backend health-check endpoint and SQLite connectivity."""

from app.db.database import get_db


def test_health_endpoint_returns_ok(client):
    """GET /api/health returns 200 with connected database status."""
    response = client.get("/api/health")
    assert response.status_code == 200

    data = response.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "wumpus-world-ai-lab-backend"
    assert data["database"] == "connected"
    assert "timestamp" in data


def test_sqlite_schema_initialized(app):
    """All core tables and default user_settings row exist after app startup."""
    with app.app_context():
        db = get_db()
        tables = {
            row["name"]
            for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table';"
            ).fetchall()
        }
        expected_tables = {
            "game_sessions",
            "decision_steps",
            "experiments",
            "experiment_runs",
            "user_settings",
        }
        assert expected_tables.issubset(tables)

        settings_row = db.execute("SELECT * FROM user_settings WHERE id = 1;").fetchone()
        assert settings_row is not None
        assert settings_row["default_grid_size"] == 4

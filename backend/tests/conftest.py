"""Shared Pytest fixtures for backend tests."""

import pytest
from app import create_app


@pytest.fixture
def app(tmp_path):
    """Create a Flask app configured with an isolated temporary SQLite DB."""
    db_file = tmp_path / "test_wumpus_lab.db"
    flask_app = create_app(
        config_name="testing",
        config_overrides={"DATABASE_PATH": str(db_file)},
    )
    yield flask_app


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()

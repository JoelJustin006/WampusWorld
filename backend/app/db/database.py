"""SQLite database connectivity and schema initialization."""

import sqlite3
from pathlib import Path
from flask import current_app, g

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS game_sessions (
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL,
    algorithm TEXT NOT NULL,
    grid_size INTEGER NOT NULL,
    difficulty TEXT NOT NULL,
    seed INTEGER,
    actual_map_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'in_progress',
    outcome_reason TEXT,
    score INTEGER NOT NULL DEFAULT 0,
    moves_count INTEGER NOT NULL DEFAULT 0,
    arrows_used INTEGER NOT NULL DEFAULT 0,
    gold_collected INTEGER NOT NULL DEFAULT 0,
    wumpus_killed INTEGER NOT NULL DEFAULT 0,
    explored_cells_count INTEGER NOT NULL DEFAULT 1,
    execution_time_ms REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    completed_at TEXT
);

CREATE TABLE IF NOT EXISTS decision_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    step_number INTEGER NOT NULL,
    pos_x INTEGER NOT NULL,
    pos_y INTEGER NOT NULL,
    facing TEXT NOT NULL,
    percepts_json TEXT NOT NULL,
    kb_updates_json TEXT NOT NULL,
    inference_json TEXT NOT NULL,
    selected_action TEXT NOT NULL,
    action_reason TEXT NOT NULL,
    score_after INTEGER NOT NULL,
    timestamp_ms REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY (session_id) REFERENCES game_sessions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS experiments (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    grid_size INTEGER NOT NULL,
    difficulty TEXT NOT NULL,
    num_trials INTEGER NOT NULL,
    algorithms_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS experiment_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    algorithm TEXT NOT NULL,
    trial_index INTEGER NOT NULL,
    seed INTEGER NOT NULL,
    won INTEGER NOT NULL DEFAULT 0,
    gold_collected INTEGER NOT NULL DEFAULT 0,
    score INTEGER NOT NULL DEFAULT 0,
    moves_count INTEGER NOT NULL DEFAULT 0,
    nodes_expanded INTEGER NOT NULL DEFAULT 0,
    execution_time_ms REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY (experiment_id) REFERENCES experiments(id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES game_sessions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    sound_enabled INTEGER NOT NULL DEFAULT 1,
    sound_volume REAL NOT NULL DEFAULT 0.6,
    default_grid_size INTEGER NOT NULL DEFAULT 4,
    default_difficulty TEXT NOT NULL DEFAULT 'normal',
    simulation_speed_ms INTEGER NOT NULL DEFAULT 500,
    show_fog_of_war INTEGER NOT NULL DEFAULT 1,
    show_torchlight INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

INSERT OR IGNORE INTO user_settings (id) VALUES (1);
"""


def get_db() -> sqlite3.Connection:
    """Return a request-scoped SQLite connection with Row factory enabled."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE_PATH"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(exception=None) -> None:
    """Close the request-scoped SQLite connection if open."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Initialize SQLite tables and default settings row."""
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()


def check_db_connection() -> bool:
    """Verify SQLite database is reachable and responds to a simple query."""
    try:
        db = get_db()
        db.execute("SELECT 1;").fetchone()
        return True
    except sqlite3.Error:
        return False


def init_app(app) -> None:
    """Register teardown handler and initialize database schema on startup."""
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

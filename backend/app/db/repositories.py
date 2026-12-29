"""SQLite repositories for game sessions, decision steps, and user settings."""

import json
from typing import Optional

from app.db.database import get_db


class SessionRepository:
    """Data access layer for `game_sessions` and `decision_steps` tables."""

    @staticmethod
    def create_session(
        session_id: str,
        mode: str,
        algorithm: str,
        grid_size: int,
        difficulty: str,
        seed: Optional[int],
        actual_map: dict,
    ) -> None:
        db = get_db()
        db.execute(
            """
            INSERT INTO game_sessions (
                id, mode, algorithm, grid_size, difficulty, seed, actual_map_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                mode,
                algorithm,
                grid_size,
                difficulty,
                seed,
                json.dumps(actual_map),
            ),
        )
        db.commit()

    @staticmethod
    def get_session(session_id: str) -> Optional[dict]:
        db = get_db()
        row = db.execute(
            "SELECT * FROM game_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_latest_active_session(mode: str = "manual") -> Optional[dict]:
        db = get_db()
        row = db.execute(
            """
            SELECT * FROM game_sessions
            WHERE mode = ? AND status = 'in_progress'
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (mode,),
        ).fetchone()
        return dict(row) if row else None

    @staticmethod
    def update_session_progress(
        session_id: str,
        score: int,
        moves_count: int,
        arrows_used: int,
        gold_collected: bool,
        wumpus_killed: bool,
        explored_cells_count: int,
        status: str,
        outcome_reason: Optional[str],
        execution_time_ms: float = 0.0,
    ) -> None:
        db = get_db()
        completed_clause = (
            "datetime('now')" if status in ("won", "lost") else "NULL"
        )
        db.execute(
            f"""
            UPDATE game_sessions
            SET score = ?,
                moves_count = ?,
                arrows_used = ?,
                gold_collected = ?,
                wumpus_killed = ?,
                explored_cells_count = ?,
                status = ?,
                outcome_reason = ?,
                execution_time_ms = ?,
                completed_at = {completed_clause}
            WHERE id = ?
            """,
            (
                score,
                moves_count,
                arrows_used,
                int(gold_collected),
                int(wumpus_killed),
                explored_cells_count,
                status,
                outcome_reason,
                execution_time_ms,
                session_id,
            ),
        )
        db.commit()

    @staticmethod
    def add_step(
        session_id: str,
        step_number: int,
        pos_x: int,
        pos_y: int,
        facing: str,
        percepts: dict,
        kb_updates: dict | list,
        inference: dict,
        selected_action: str,
        action_reason: str,
        score_after: int,
        timestamp_ms: float = 0.0,
    ) -> None:
        db = get_db()
        db.execute(
            """
            INSERT INTO decision_steps (
                session_id, step_number, pos_x, pos_y, facing,
                percepts_json, kb_updates_json, inference_json,
                selected_action, action_reason, score_after, timestamp_ms
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                step_number,
                pos_x,
                pos_y,
                facing,
                json.dumps(percepts),
                json.dumps(kb_updates),
                json.dumps(inference),
                selected_action,
                action_reason,
                score_after,
                timestamp_ms,
            ),
        )
        db.commit()

    @staticmethod
    def get_steps(session_id: str) -> list[dict]:
        db = get_db()
        rows = db.execute(
            """
            SELECT * FROM decision_steps
            WHERE session_id = ?
            ORDER BY step_number ASC
            """,
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def list_sessions(
        mode: str = "all",
        algorithm: str = "all",
        status: str = "all",
        limit: int = 50,
    ) -> list[dict]:
        db = get_db()
        clauses = ["1=1"]
        params: list = []
        if mode and mode != "all":
            clauses.append("mode = ?")
            params.append(mode)
        if algorithm and algorithm != "all":
            clauses.append("algorithm = ?")
            params.append(algorithm)
        if status and status != "all":
            clauses.append("status = ?")
            params.append(status)

        where_sql = " AND ".join(clauses)
        rows = db.execute(
            f"""
            SELECT id, mode, algorithm, grid_size, difficulty, seed,
                   status, outcome_reason, score, moves_count, arrows_used,
                   gold_collected, wumpus_killed, explored_cells_count,
                   execution_time_ms, created_at, completed_at
            FROM game_sessions
            WHERE {where_sql}
            ORDER BY created_at DESC, rowid DESC
            LIMIT ?
            """,
            [*params, limit],
        ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def delete_session(session_id: str) -> bool:
        db = get_db()
        cur = db.execute("DELETE FROM game_sessions WHERE id = ?", (session_id,))
        db.commit()
        return cur.rowcount > 0


class SettingsRepository:
    """Data access layer for `user_settings` singleton row."""

    @staticmethod
    def get_settings() -> dict:
        db = get_db()
        db.execute("INSERT OR IGNORE INTO user_settings (id) VALUES (1)")
        db.commit()
        row = db.execute("SELECT * FROM user_settings WHERE id = 1").fetchone()
        data = dict(row)
        return {
            "sound_enabled": bool(data["sound_enabled"]),
            "sound_volume": float(data["sound_volume"]),
            "default_grid_size": int(data["default_grid_size"]),
            "default_difficulty": data["default_difficulty"],
            "simulation_speed_ms": int(data["simulation_speed_ms"]),
            "show_fog_of_war": bool(data["show_fog_of_war"]),
            "show_torchlight": bool(data["show_torchlight"]),
        }

    @staticmethod
    def update_settings(payload: dict) -> dict:
        current = SettingsRepository.get_settings()
        updated = {
            "sound_enabled": bool(payload.get("sound_enabled", current["sound_enabled"])),
            "sound_volume": max(0.0, min(1.0, float(payload.get("sound_volume", current["sound_volume"])))),
            "default_grid_size": int(payload.get("default_grid_size", current["default_grid_size"])),
            "default_difficulty": str(payload.get("default_difficulty", current["default_difficulty"])),
            "simulation_speed_ms": max(50, min(3000, int(payload.get("simulation_speed_ms", current["simulation_speed_ms"])))),
            "show_fog_of_war": bool(payload.get("show_fog_of_war", current["show_fog_of_war"])),
            "show_torchlight": bool(payload.get("show_torchlight", current["show_torchlight"])),
        }
        if updated["default_grid_size"] not in (4, 6, 8):
            raise ValueError("default_grid_size must be 4, 6, or 8.")
        if updated["default_difficulty"] not in ("easy", "normal", "hard"):
            raise ValueError("default_difficulty must be easy, normal, or hard.")

        db = get_db()
        db.execute(
            """
            UPDATE user_settings
            SET sound_enabled = ?,
                sound_volume = ?,
                default_grid_size = ?,
                default_difficulty = ?,
                simulation_speed_ms = ?,
                show_fog_of_war = ?,
                show_torchlight = ?,
                updated_at = datetime('now')
            WHERE id = 1
            """,
            (
                int(updated["sound_enabled"]),
                updated["sound_volume"],
                updated["default_grid_size"],
                updated["default_difficulty"],
                updated["simulation_speed_ms"],
                int(updated["show_fog_of_war"]),
                int(updated["show_torchlight"]),
            ),
        )
        db.commit()
        return updated


class ExperimentRepository:
    """Data access layer for `experiments` and `experiment_runs` tables."""

    @staticmethod
    def create_experiment(
        experiment_id: str,
        name: str,
        grid_size: int,
        difficulty: str,
        num_trials: int,
        algorithms: list[str],
    ) -> None:
        db = get_db()
        db.execute(
            """
            INSERT INTO experiments (id, name, grid_size, difficulty, num_trials, algorithms_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (experiment_id, name, grid_size, difficulty, num_trials, json.dumps(algorithms)),
        )
        db.commit()

    @staticmethod
    def add_experiment_run(
        experiment_id: str,
        session_id: str,
        algorithm: str,
        trial_index: int,
        seed: int,
        won: bool,
        gold_collected: bool,
        score: int,
        moves_count: int,
        nodes_expanded: int,
        execution_time_ms: float,
    ) -> None:
        db = get_db()
        db.execute(
            """
            INSERT INTO experiment_runs (
                experiment_id, session_id, algorithm, trial_index, seed,
                won, gold_collected, score, moves_count, nodes_expanded, execution_time_ms
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                experiment_id,
                session_id,
                algorithm,
                trial_index,
                seed,
                int(won),
                int(gold_collected),
                score,
                moves_count,
                nodes_expanded,
                execution_time_ms,
            ),
        )
        db.commit()

    @staticmethod
    def list_experiments(limit: int = 20) -> list[dict]:
        db = get_db()
        rows = db.execute(
            "SELECT * FROM experiments ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        results = []
        for row in rows:
            exp = dict(row)
            runs = db.execute(
                """
                SELECT algorithm,
                       COUNT(*) as trials,
                       SUM(won) as wins,
                       SUM(gold_collected) as golds,
                       AVG(score) as avg_score,
                       AVG(moves_count) as avg_moves,
                       AVG(nodes_expanded) as avg_nodes,
                       AVG(execution_time_ms) as avg_time_ms
                FROM experiment_runs
                WHERE experiment_id = ?
                GROUP BY algorithm
                """,
                (exp["id"],),
            ).fetchall()
            exp["algorithms"] = json.loads(exp.pop("algorithms_json"))
            exp["summary"] = [dict(r) for r in runs]
            results.append(exp)
        return results


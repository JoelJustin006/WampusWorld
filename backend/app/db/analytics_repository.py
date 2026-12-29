"""SQLite-backed Analytics Repository calculating real metrics from game sessions."""

from typing import Any
from app.db.database import get_db


def _build_session_filters(filters: dict[str, Any], table_alias: str = "gs") -> tuple[str, list]:
    """Build parameterized SQL WHERE clause for game_sessions filters."""
    clauses = ["1=1"]
    params: list[Any] = []

    algorithm = filters.get("algorithm")
    if algorithm and algorithm != "all":
        clauses.append(f"{table_alias}.algorithm = ?")
        params.append(algorithm)

    grid_size = filters.get("grid_size")
    if grid_size and str(grid_size) != "all":
        clauses.append(f"{table_alias}.grid_size = ?")
        params.append(int(grid_size))

    difficulty = filters.get("difficulty")
    if difficulty and difficulty != "all":
        clauses.append(f"{table_alias}.difficulty = ?")
        params.append(difficulty)

    experiment_id = filters.get("experiment_id")
    if experiment_id and experiment_id != "all":
        clauses.append(
            f"{table_alias}.id IN (SELECT session_id FROM experiment_runs WHERE experiment_id = ?)"
        )
        params.append(experiment_id)

    date_from = filters.get("date_from")
    if date_from:
        clauses.append(f"date({table_alias}.created_at) >= date(?)")
        params.append(date_from)

    date_to = filters.get("date_to")
    if date_to:
        clauses.append(f"date({table_alias}.created_at) <= date(?)")
        params.append(date_to)

    return " AND ".join(clauses), params


class AnalyticsRepository:
    """Computes real-time analytics directly from SQLite records."""

    @staticmethod
    def get_summary(filters: dict[str, Any]) -> dict:
        db = get_db()
        where_sql, params = _build_session_filters(filters)

        row = db.execute(
            f"""
            SELECT
                COUNT(*) AS total_games,
                SUM(CASE WHEN gs.status = 'won' THEN 1 ELSE 0 END) AS successful_games,
                SUM(CASE WHEN gs.status = 'lost' THEN 1 ELSE 0 END) AS failed_games,
                SUM(CASE WHEN gs.outcome_reason NOT IN ('pit_death', 'wumpus_death')
                         AND gs.status != 'in_progress' THEN 1 ELSE 0 END) AS survived_games,
                SUM(CASE WHEN gs.gold_collected = 1 THEN 1 ELSE 0 END) AS gold_games,
                AVG(gs.moves_count) AS avg_moves,
                AVG(gs.execution_time_ms) AS avg_time_ms,
                AVG(gs.explored_cells_count) AS avg_explored_cells,
                AVG(gs.score) AS avg_score
            FROM game_sessions gs
            WHERE {where_sql}
            """,
            params,
        ).fetchone()

        total = int(row["total_games"] or 0)
        won = int(row["successful_games"] or 0)
        lost = int(row["failed_games"] or 0)
        survived = int(row["survived_games"] or 0)
        golds = int(row["gold_games"] or 0)

        return {
            "total_games": total,
            "successful_games": won,
            "failed_games": lost,
            "success_rate": round((won / total) * 100.0, 1) if total else 0.0,
            "survival_rate": round((survived / total) * 100.0, 1) if total else 0.0,
            "gold_collection_rate": round((golds / total) * 100.0, 1) if total else 0.0,
            "avg_moves": round(float(row["avg_moves"] or 0.0), 2),
            "avg_execution_time_ms": round(float(row["avg_time_ms"] or 0.0), 2),
            "avg_explored_cells": round(float(row["avg_explored_cells"] or 0.0), 2),
            "avg_score": round(float(row["avg_score"] or 0.0), 1),
        }

    @staticmethod
    def get_outcome_distribution(filters: dict[str, Any]) -> list[dict]:
        db = get_db()
        where_sql, params = _build_session_filters(filters)
        rows = db.execute(
            f"""
            SELECT COALESCE(gs.outcome_reason, gs.status) AS outcome,
                   COUNT(*) AS count
            FROM game_sessions gs
            WHERE {where_sql}
            GROUP BY COALESCE(gs.outcome_reason, gs.status)
            ORDER BY count DESC
            """,
            params,
        ).fetchall()
        return [{"name": r["outcome"], "value": int(r["count"])} for r in rows]

    @staticmethod
    def get_algorithm_comparison(filters: dict[str, Any]) -> list[dict]:
        db = get_db()
        where_sql, params = _build_session_filters(filters)
        rows = db.execute(
            f"""
            SELECT
                gs.algorithm,
                COUNT(*) AS games,
                SUM(CASE WHEN gs.status = 'won' THEN 1 ELSE 0 END) AS wins,
                SUM(CASE WHEN gs.gold_collected = 1 THEN 1 ELSE 0 END) AS golds,
                AVG(gs.score) AS avg_score,
                AVG(gs.moves_count) AS avg_moves,
                AVG(gs.execution_time_ms) AS avg_time_ms,
                AVG(gs.explored_cells_count) AS avg_explored
            FROM game_sessions gs
            WHERE {where_sql}
            GROUP BY gs.algorithm
            ORDER BY wins DESC, avg_score DESC
            """,
            params,
        ).fetchall()

        results = []
        for r in rows:
            games = int(r["games"])
            wins = int(r["wins"] or 0)
            golds = int(r["golds"] or 0)
            results.append(
                {
                    "algorithm": r["algorithm"],
                    "games": games,
                    "wins": wins,
                    "win_rate": round((wins / games) * 100.0, 1) if games else 0.0,
                    "gold_rate": round((golds / games) * 100.0, 1) if games else 0.0,
                    "avg_score": round(float(r["avg_score"] or 0.0), 1),
                    "avg_moves": round(float(r["avg_moves"] or 0.0), 2),
                    "avg_time_ms": round(float(r["avg_time_ms"] or 0.0), 2),
                    "avg_explored": round(float(r["avg_explored"] or 0.0), 2),
                }
            )
        return results

    @staticmethod
    def get_trends(filters: dict[str, Any], limit: int = 30) -> list[dict]:
        db = get_db()
        where_sql, params = _build_session_filters(filters)
        rows = db.execute(
            f"""
            SELECT gs.id, gs.algorithm, gs.score, gs.moves_count,
                   gs.execution_time_ms, gs.status, gs.created_at
            FROM game_sessions gs
            WHERE {where_sql}
            ORDER BY gs.created_at DESC, gs.rowid DESC
            LIMIT ?
            """,
            [*params, limit],
        ).fetchall()

        ordered = list(reversed([dict(r) for r in rows]))
        return [
            {
                "index": idx + 1,
                "algorithm": item["algorithm"],
                "score": int(item["score"]),
                "moves": int(item["moves_count"]),
                "time_ms": round(float(item["execution_time_ms"] or 0.0), 2),
                "won": 1 if item["status"] == "won" else 0,
            }
            for idx, item in enumerate(ordered)
        ]

    @staticmethod
    def get_exploration_heatmap(filters: dict[str, Any]) -> dict:
        db = get_db()
        grid_size = (
            int(filters["grid_size"])
            if filters.get("grid_size") and str(filters["grid_size"]) != "all"
            else 4
        )
        scoped_filters = {**filters, "grid_size": grid_size}
        where_sql, params = _build_session_filters(scoped_filters)

        rows = db.execute(
            f"""
            SELECT ds.pos_x, ds.pos_y, COUNT(*) AS visits
            FROM decision_steps ds
            INNER JOIN game_sessions gs ON gs.id = ds.session_id
            WHERE {where_sql}
            GROUP BY ds.pos_x, ds.pos_y
            """,
            params,
        ).fetchall()

        counts = {(int(r["pos_x"]), int(r["pos_y"])): int(r["visits"]) for r in rows}
        max_visits = max(counts.values(), default=0)
        cells = []
        for y in range(grid_size - 1, -1, -1):
            for x in range(grid_size):
                visits = counts.get((x, y), 0)
                intensity = round(visits / max_visits, 3) if max_visits > 0 else 0.0
                cells.append(
                    {"x": x, "y": y, "visits": visits, "intensity": intensity}
                )
        return {"grid_size": grid_size, "max_visits": max_visits, "cells": cells}

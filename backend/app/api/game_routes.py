"""REST API routes for Game Sessions and Manual Exploration."""

import json
import uuid
from flask import Blueprint, jsonify, request

from app.db.repositories import SessionRepository
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import Action, ActualMap, GameStatus, RulesConfig

game_bp = Blueprint("game", __name__, url_prefix="/api/game")

# In-memory engine cache keyed by session_id; falls back to SQLite replay on restart.
_ENGINE_CACHE: dict[str, WumpusGameEngine] = {}


def _get_or_restore_engine(session_id: str) -> tuple[WumpusGameEngine, dict] | tuple[None, None]:
    session = SessionRepository.get_session(session_id)
    if not session:
        return None, None

    engine = _ENGINE_CACHE.get(session_id)
    if engine is None:
        actual_map = ActualMap.from_dict(json.loads(session["actual_map_json"]))
        rules = RulesConfig(
            grid_size=session["grid_size"],
            difficulty=session["difficulty"],
        )
        engine = WumpusGameEngine(actual_map=actual_map, rules=rules)
        for step in SessionRepository.get_steps(session_id):
            if engine.status == GameStatus.IN_PROGRESS:
                engine.step(Action(step["selected_action"]))
        _ENGINE_CACHE[session_id] = engine

    return engine, session


def _build_session_payload(session_id: str, engine: WumpusGameEngine, session: dict) -> dict:
    reveal_map = engine.status != GameStatus.IN_PROGRESS
    return {
        "session_id": session_id,
        "mode": session["mode"],
        "algorithm": session["algorithm"],
        "difficulty": session["difficulty"],
        "seed": engine.seed,
        "elapsed_ms": float(session.get("execution_time_ms", 0.0)),
        "state": engine.get_agent_observation(),
        "actual_map": engine.get_actual_map_state() if reveal_map else None,
    }


@game_bp.post("/new")
def create_new_game():
    """Create a new Wumpus World session backed by WumpusGameEngine and SQLite."""
    payload = request.get_json(silent=True) or {}
    mode = str(payload.get("mode", "manual"))
    algorithm = str(payload.get("algorithm", "human" if mode == "manual" else "kb_agent"))
    grid_size = int(payload.get("grid_size", 4))
    difficulty = str(payload.get("difficulty", "normal"))
    raw_seed = payload.get("seed")
    seed = int(raw_seed) if raw_seed not in (None, "") else None

    try:
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
        engine = WumpusGameEngine(rules=rules, seed=seed)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    session_id = str(uuid.uuid4())
    SessionRepository.create_session(
        session_id=session_id,
        mode=mode,
        algorithm=algorithm,
        grid_size=grid_size,
        difficulty=difficulty,
        seed=seed,
        actual_map=engine.get_actual_map_state(),
    )
    _ENGINE_CACHE[session_id] = engine
    session = SessionRepository.get_session(session_id)
    return jsonify(_build_session_payload(session_id, engine, session)), 201


@game_bp.get("/active")
def get_active_game():
    """Return the latest in-progress manual game session, or null."""
    session = SessionRepository.get_latest_active_session(mode="manual")
    if not session:
        return jsonify({"active_session": None}), 200

    engine, session = _get_or_restore_engine(session["id"])
    return jsonify({"active_session": _build_session_payload(session["id"], engine, session)}), 200


@game_bp.get("/<session_id>")
def get_game_state(session_id: str):
    """Fetch current visible state for a game session."""
    engine, session = _get_or_restore_engine(session_id)
    if not engine:
        return jsonify({"error": "Game session not found."}), 404
    return jsonify(_build_session_payload(session_id, engine, session)), 200


@game_bp.post("/<session_id>/action")
def execute_player_action(session_id: str):
    """Execute a manual player action and persist step + updated session state."""
    engine, session = _get_or_restore_engine(session_id)
    if not engine:
        return jsonify({"error": "Game session not found."}), 404

    if engine.status != GameStatus.IN_PROGRESS:
        return jsonify({"error": "Game session has already ended."}), 400

    payload = request.get_json(silent=True) or {}
    action_str = payload.get("action")
    elapsed_ms = float(payload.get("elapsed_ms", session.get("execution_time_ms", 0.0)))

    try:
        action = Action(action_str)
    except ValueError:
        return jsonify({"error": f"Invalid action: {action_str}"}), 400

    step_result = engine.step(action)
    SessionRepository.add_step(
        session_id=session_id,
        step_number=step_result.moves_count,
        pos_x=step_result.position[0],
        pos_y=step_result.position[1],
        facing=step_result.facing.value,
        percepts=step_result.percept.to_dict(),
        kb_updates=[],
        inference={},
        selected_action=step_result.action.value,
        action_reason="Manual player input",
        score_after=step_result.score,
        timestamp_ms=elapsed_ms,
    )
    SessionRepository.update_session_progress(
        session_id=session_id,
        score=engine.score,
        moves_count=engine.moves_count,
        arrows_used=engine.arrows_used,
        gold_collected=engine.has_gold,
        wumpus_killed=not engine.wumpus_alive,
        explored_cells_count=len(engine.visited_cells),
        status=engine.status.value,
        outcome_reason=engine.outcome_reason,
        execution_time_ms=elapsed_ms,
    )

    updated_session = SessionRepository.get_session(session_id)
    response = _build_session_payload(session_id, engine, updated_session)
    response["step_result"] = step_result.to_dict()
    return jsonify(response), 200


@game_bp.post("/<session_id>/abort")
def abort_game(session_id: str):
    """Mark an in-progress session as aborted."""
    engine, session = _get_or_restore_engine(session_id)
    if not engine:
        return jsonify({"error": "Game session not found."}), 404

    if engine.status == GameStatus.IN_PROGRESS:
        engine.status = GameStatus.LOST
        engine.outcome_reason = "aborted"
        SessionRepository.update_session_progress(
            session_id=session_id,
            score=engine.score,
            moves_count=engine.moves_count,
            arrows_used=engine.arrows_used,
            gold_collected=engine.has_gold,
            wumpus_killed=not engine.wumpus_alive,
            explored_cells_count=len(engine.visited_cells),
            status=GameStatus.LOST.value,
            outcome_reason="aborted",
            execution_time_ms=float(session.get("execution_time_ms", 0.0)),
        )
    updated_session = SessionRepository.get_session(session_id)
    return jsonify(_build_session_payload(session_id, engine, updated_session)), 200

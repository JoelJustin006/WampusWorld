"""REST API routes for Autonomous Knowledge-Based AI Mode and Knowledge Explorer."""

import json
import uuid
from flask import Blueprint, jsonify, request

from app.ai.kb_agent import KnowledgeBasedAgent
from app.db.repositories import SessionRepository
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import GameStatus, RulesConfig

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")

# Active autonomous sessions: session_id -> (WumpusGameEngine, KnowledgeBasedAgent)
_AI_SESSIONS: dict[str, tuple[WumpusGameEngine, KnowledgeBasedAgent]] = {}


def _serialize_ai_session(
    session_id: str,
    engine: WumpusGameEngine,
    agent: KnowledgeBasedAgent,
    session_row: dict,
) -> dict:
    reveal_map = engine.status != GameStatus.IN_PROGRESS
    return {
        "session_id": session_id,
        "grid_size": engine.grid_size,
        "difficulty": session_row["difficulty"],
        "seed": engine.seed,
        "state": engine.get_agent_observation(),
        "knowledge_map": agent.kb.to_dict(),
        "decision_history": [rec.to_dict() for rec in agent.decision_history],
        "actual_map": engine.get_actual_map_state() if reveal_map else None,
    }


@ai_bp.post("/new")
def create_ai_session():
    """Initialize a new autonomous KB-Agent session."""
    payload = request.get_json(silent=True) or {}
    grid_size = int(payload.get("grid_size", 4))
    difficulty = str(payload.get("difficulty", "normal"))
    raw_seed = payload.get("seed")
    seed = int(raw_seed) if raw_seed not in (None, "") else None
    path_algorithm = str(payload.get("path_algorithm", "astar"))

    try:
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
        engine = WumpusGameEngine(rules=rules, seed=seed)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    agent = KnowledgeBasedAgent(grid_size=grid_size, path_algorithm=path_algorithm)
    session_id = str(uuid.uuid4())

    SessionRepository.create_session(
        session_id=session_id,
        mode="autonomous",
        algorithm="kb_agent",
        grid_size=grid_size,
        difficulty=difficulty,
        seed=seed,
        actual_map=engine.get_actual_map_state(),
    )
    _AI_SESSIONS[session_id] = (engine, agent)
    session_row = SessionRepository.get_session(session_id)
    return jsonify(_serialize_ai_session(session_id, engine, agent, session_row)), 201


@ai_bp.get("/<session_id>")
def get_ai_session(session_id: str):
    """Fetch current AI state, knowledge map, and decision history."""
    pair = _AI_SESSIONS.get(session_id)
    session_row = SessionRepository.get_session(session_id)
    if not pair or not session_row:
        return jsonify({"error": "Autonomous AI session not found."}), 404
    engine, agent = pair
    return jsonify(_serialize_ai_session(session_id, engine, agent, session_row)), 200


@ai_bp.post("/<session_id>/step")
def step_ai_session(session_id: str):
    """Advance the autonomous KB agent by one perception-reasoning-action step."""
    pair = _AI_SESSIONS.get(session_id)
    session_row = SessionRepository.get_session(session_id)
    if not pair or not session_row:
        return jsonify({"error": "Autonomous AI session not found."}), 404

    engine, agent = pair
    if engine.status != GameStatus.IN_PROGRESS:
        return jsonify({"error": "AI session has already completed."}), 400

    obs = engine.get_agent_observation()
    action, record = agent.decide_next_action(obs)
    step_result = engine.step(action)

    SessionRepository.add_step(
        session_id=session_id,
        step_number=record.step_number,
        pos_x=record.position[0],
        pos_y=record.position[1],
        facing=record.facing,
        percepts=record.percepts,
        kb_updates=record.kb_updates,
        inference={
            "conclusions": record.logical_conclusions,
            "candidate_actions": record.candidate_actions,
            "knowledge_map": record.knowledge_map,
        },
        selected_action=record.chosen_action,
        action_reason=record.explanation,
        score_after=step_result.score,
        timestamp_ms=0.0,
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
        execution_time_ms=0.0,
    )

    updated_row = SessionRepository.get_session(session_id)
    resp = _serialize_ai_session(session_id, engine, agent, updated_row)
    resp["latest_decision"] = record.to_dict()
    resp["step_result"] = step_result.to_dict()
    return jsonify(resp), 200

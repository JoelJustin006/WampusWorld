"""REST API routes for Game History and Step-by-Step Replay."""

import json
from flask import Blueprint, jsonify, request
from app.db.repositories import SessionRepository

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


@history_bp.get("")
def list_history():
    """List saved game sessions with optional mode, algorithm, and status filters."""
    mode = request.args.get("mode", "all")
    algorithm = request.args.get("algorithm", "all")
    status = request.args.get("status", "all")
    limit = max(1, min(200, int(request.args.get("limit", 50))))

    sessions = SessionRepository.list_sessions(
        mode=mode, algorithm=algorithm, status=status, limit=limit
    )
    return jsonify({"sessions": sessions}), 200


@history_bp.get("/<session_id>/replay")
def get_session_replay(session_id: str):
    """Return full actual_map and ordered decision_steps for replaying a session."""
    session = SessionRepository.get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    raw_steps = SessionRepository.get_steps(session_id)
    steps = []
    for s in raw_steps:
        inf = json.loads(s["inference_json"]) if s["inference_json"] else {}
        steps.append(
            {
                "step_number": s["step_number"],
                "position": [s["pos_x"], s["pos_y"]],
                "facing": s["facing"],
                "percepts": json.loads(s["percepts_json"]),
                "kb_updates": json.loads(s["kb_updates_json"]),
                "logical_conclusions": inf.get("conclusions", []),
                "candidate_actions": inf.get("candidate_actions", []),
                "knowledge_map": inf.get("knowledge_map"),
                "chosen_action": s["selected_action"],
                "explanation": s["action_reason"],
                "score_after": s["score_after"],
                "timestamp_ms": s["timestamp_ms"],
            }
        )

    return jsonify(
        {
            "session": {
                "id": session["id"],
                "mode": session["mode"],
                "algorithm": session["algorithm"],
                "grid_size": session["grid_size"],
                "difficulty": session["difficulty"],
                "seed": session["seed"],
                "status": session["status"],
                "outcome_reason": session["outcome_reason"],
                "score": session["score"],
                "moves_count": session["moves_count"],
                "gold_collected": bool(session["gold_collected"]),
                "wumpus_killed": bool(session["wumpus_killed"]),
                "created_at": session["created_at"],
            },
            "actual_map": json.loads(session["actual_map_json"]),
            "steps": steps,
        }
    ), 200


@history_bp.delete("/<session_id>")
def delete_history_session(session_id: str):
    """Delete a saved game session and its steps."""
    deleted = SessionRepository.delete_session(session_id)
    if not deleted:
        return jsonify({"error": "Session not found."}), 404
    return jsonify({"deleted": True, "session_id": session_id}), 200

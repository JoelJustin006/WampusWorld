"""REST API routes for Q-Learning training, learning curves, and KB comparison."""

from flask import Blueprint, jsonify, request
from app.ai.q_learning_agent import QLearningAgent

rl_bp = Blueprint("rl", __name__, url_prefix="/api/ai/rl")


@rl_bp.post("/train-and-compare")
def train_and_compare_rl():
    """Train a Q-Learning agent and compare it against KnowledgeBasedAgent on identical seeds."""
    payload = request.get_json(silent=True) or {}
    grid_size = int(payload.get("grid_size", 4))
    difficulty = str(payload.get("difficulty", "normal"))
    num_episodes = max(10, min(300, int(payload.get("num_episodes", 60))))
    num_eval = max(2, min(30, int(payload.get("num_eval", 10))))
    base_seed = int(payload.get("base_seed", 42))

    if grid_size not in (4, 6, 8):
        return jsonify({"error": "grid_size must be 4, 6, or 8."}), 400
    if difficulty not in ("easy", "normal", "hard"):
        return jsonify({"error": "difficulty must be easy, normal, or hard."}), 400

    agent = QLearningAgent(seed=base_seed)
    learning_curve = agent.train(
        num_episodes=num_episodes,
        grid_size=grid_size,
        difficulty=difficulty,
        base_seed=base_seed,
    )

    eval_seeds = [base_seed + 1000 + i for i in range(num_eval)]
    comparison = QLearningAgent.compare_with_kb_agent(
        agent,
        eval_seeds=eval_seeds,
        grid_size=grid_size,
        difficulty=difficulty,
    )

    return jsonify(
        {
            "grid_size": grid_size,
            "difficulty": difficulty,
            "num_episodes": num_episodes,
            "num_eval": num_eval,
            "q_table_stats": {
                "states_learned": len(agent.q_table),
                "epsilon_final": round(agent.epsilon, 4),
            },
            "learning_curve": learning_curve,
            "comparison": comparison,
        }
    ), 200

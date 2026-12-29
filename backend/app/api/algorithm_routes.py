"""REST API routes for Algorithm Laboratory comparison and repeated experiments."""

import random
import uuid
from flask import Blueprint, jsonify, request

from app.ai.algorithms import ALGORITHM_REGISTRY, get_algorithm_metadata
from app.db.repositories import ExperimentRepository, SessionRepository
from app.engine.cave_generator import CaveGenerator
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import RulesConfig

algorithm_bp = Blueprint("algorithms", __name__, url_prefix="/api")


def _execute_algorithm_on_seed(
    algorithm_id: str,
    rules: RulesConfig,
    seed: int,
    mode: str = "algorithm_lab",
) -> tuple[dict, dict, str]:
    """Run one algorithm on a cave generated from `seed` and persist session."""
    cave = CaveGenerator(rules).generate(seed=seed)
    engine = WumpusGameEngine(actual_map=cave, rules=rules)
    agent_cls = ALGORITHM_REGISTRY[algorithm_id]
    agent = agent_cls(grid_size=rules.grid_size)
    result = agent.run(engine)

    session_id = str(uuid.uuid4())
    SessionRepository.create_session(
        session_id=session_id,
        mode=mode,
        algorithm=algorithm_id,
        grid_size=rules.grid_size,
        difficulty=rules.difficulty,
        seed=seed,
        actual_map=engine.get_actual_map_state(),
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
        execution_time_ms=result.execution_time_ms,
    )
    for step in result.steps:
        SessionRepository.add_step(
            session_id=session_id,
            step_number=step["step_number"],
            pos_x=step["position"][0],
            pos_y=step["position"][1],
            facing=step["facing"],
            percepts=step["percept"],
            kb_updates=[],
            inference={},
            selected_action=step["action"],
            action_reason=step["reason"],
            score_after=step["score"],
            timestamp_ms=0.0,
        )

    payload = result.to_dict()
    payload["session_id"] = session_id
    return payload, engine.get_actual_map_state(), session_id


@algorithm_bp.get("/algorithms")
def list_algorithms():
    """Return available Algorithm Laboratory agents."""
    return jsonify({"algorithms": get_algorithm_metadata()}), 200


@algorithm_bp.post("/algorithms/compare")
def compare_algorithms():
    """Run selected algorithms on the exact same cave seed for fair comparison."""
    payload = request.get_json(silent=True) or {}
    algorithms = payload.get("algorithms") or list(ALGORITHM_REGISTRY.keys())
    grid_size = int(payload.get("grid_size", 4))
    difficulty = str(payload.get("difficulty", "normal"))
    raw_seed = payload.get("seed")
    seed = int(raw_seed) if raw_seed not in (None, "") else random.randint(1, 999999)

    invalid = [a for a in algorithms if a not in ALGORITHM_REGISTRY]
    if invalid:
        return jsonify({"error": f"Unknown algorithms: {invalid}"}), 400

    try:
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    results = []
    actual_map = None
    for alg_id in algorithms:
        res_dict, actual_map, _ = _execute_algorithm_on_seed(alg_id, rules, seed)
        results.append(res_dict)

    return jsonify(
        {
            "seed": seed,
            "grid_size": grid_size,
            "difficulty": difficulty,
            "actual_map": actual_map,
            "results": results,
        }
    ), 200


@algorithm_bp.post("/experiments")
def run_experiment():
    """Execute repeated multi-trial experiments across algorithms and persist to SQLite."""
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "Algorithm Benchmark").strip()
    algorithms = payload.get("algorithms") or list(ALGORITHM_REGISTRY.keys())
    grid_size = int(payload.get("grid_size", 4))
    difficulty = str(payload.get("difficulty", "normal"))
    num_trials = max(1, min(50, int(payload.get("num_trials", 5))))
    raw_seed = payload.get("base_seed")
    base_seed = int(raw_seed) if raw_seed not in (None, "") else random.randint(1, 100000)

    invalid = [a for a in algorithms if a not in ALGORITHM_REGISTRY]
    if invalid:
        return jsonify({"error": f"Unknown algorithms: {invalid}"}), 400

    try:
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    experiment_id = str(uuid.uuid4())
    ExperimentRepository.create_experiment(
        experiment_id=experiment_id,
        name=name,
        grid_size=grid_size,
        difficulty=difficulty,
        num_trials=num_trials,
        algorithms=algorithms,
    )

    per_alg_stats: dict[str, list[dict]] = {alg: [] for alg in algorithms}
    for trial_idx in range(num_trials):
        trial_seed = base_seed + trial_idx
        for alg_id in algorithms:
            res_dict, _, session_id = _execute_algorithm_on_seed(
                alg_id, rules, trial_seed, mode="experiment"
            )
            ExperimentRepository.add_experiment_run(
                experiment_id=experiment_id,
                session_id=session_id,
                algorithm=alg_id,
                trial_index=trial_idx,
                seed=trial_seed,
                won=res_dict["won"],
                gold_collected=res_dict["gold_collected"],
                score=res_dict["score"],
                moves_count=res_dict["path_length"],
                nodes_expanded=res_dict["nodes_expanded"],
                execution_time_ms=res_dict["execution_time_ms"],
            )
            per_alg_stats[alg_id].append(res_dict)

    summary = []
    for alg_id, runs in per_alg_stats.items():
        n = len(runs)
        wins = sum(1 for r in runs if r["won"])
        golds = sum(1 for r in runs if r["gold_collected"])
        summary.append(
            {
                "algorithm": alg_id,
                "label": ALGORITHM_REGISTRY[alg_id].label,
                "trials": n,
                "wins": wins,
                "win_rate": round((wins / n) * 100.0, 1),
                "gold_rate": round((golds / n) * 100.0, 1),
                "avg_score": round(sum(r["score"] for r in runs) / n, 1),
                "avg_moves": round(sum(r["path_length"] for r in runs) / n, 1),
                "avg_nodes": round(sum(r["nodes_expanded"] for r in runs) / n, 1),
                "avg_memory_kb": round(
                    sum(r["peak_memory_bytes"] for r in runs) / n / 1024.0, 2
                ),
                "avg_time_ms": round(
                    sum(r["execution_time_ms"] for r in runs) / n, 3
                ),
            }
        )

    return jsonify(
        {
            "experiment_id": experiment_id,
            "name": name,
            "grid_size": grid_size,
            "difficulty": difficulty,
            "num_trials": num_trials,
            "base_seed": base_seed,
            "summary": summary,
        }
    ), 201


@algorithm_bp.get("/experiments")
def list_experiments():
    """List past benchmark experiments from SQLite."""
    return jsonify({"experiments": ExperimentRepository.list_experiments()}), 200

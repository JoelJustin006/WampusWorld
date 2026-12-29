"""Pytest suite for Algorithm Laboratory agents and comparison/experiment APIs."""

import pytest

from app.ai.algorithms import ALGORITHM_REGISTRY
from app.engine.cave_generator import CaveGenerator
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import RulesConfig


@pytest.mark.parametrize("alg_id", list(ALGORITHM_REGISTRY.keys()))
def test_each_algorithm_runs_and_records_metrics(alg_id):
    """Every algorithm implements BaseDungeonAgent and records full metrics."""
    rules = RulesConfig(grid_size=4, difficulty="normal")
    cave = CaveGenerator(rules).generate(seed=42)
    engine = WumpusGameEngine(actual_map=cave, rules=rules)

    agent = ALGORITHM_REGISTRY[alg_id](grid_size=4)
    result = agent.run(engine, max_steps=100)

    assert result.algorithm == alg_id
    assert result.path_length == len(result.steps)
    assert result.execution_time_ms >= 0.0
    assert result.peak_memory_bytes >= 0
    assert result.explored_cells_count >= 1


def test_compare_algorithms_endpoint_uses_identical_seed(client):
    """POST /api/algorithms/compare runs all selected algorithms on the same seed."""
    res = client.post(
        "/api/algorithms/compare",
        json={
            "algorithms": ["bfs", "dfs", "astar", "gbfs", "kb_agent"],
            "grid_size": 4,
            "difficulty": "normal",
            "seed": 77,
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["seed"] == 77
    assert data["actual_map"] is not None
    assert len(data["results"]) == 5
    returned_algs = [r["algorithm"] for r in data["results"]]
    assert returned_algs == ["bfs", "dfs", "astar", "gbfs", "kb_agent"]
    for item in data["results"]:
        assert "nodes_expanded" in item
        assert "peak_memory_bytes" in item
        assert "execution_time_ms" in item
        assert "steps" in item


def test_experiments_endpoint_persists_repeated_trials(client):
    """POST /api/experiments runs repeated trials and GET /api/experiments lists them."""
    post_res = client.post(
        "/api/experiments",
        json={
            "name": "BCS515B Benchmark",
            "algorithms": ["bfs", "astar", "kb_agent"],
            "grid_size": 4,
            "difficulty": "normal",
            "num_trials": 3,
            "base_seed": 100,
        },
    )
    assert post_res.status_code == 201
    created = post_res.get_json()
    assert created["num_trials"] == 3
    assert len(created["summary"]) == 3

    list_res = client.get("/api/experiments")
    assert list_res.status_code == 200
    exps = list_res.get_json()["experiments"]
    assert len(exps) == 1
    assert exps[0]["name"] == "BCS515B Benchmark"
    assert len(exps[0]["summary"]) == 3

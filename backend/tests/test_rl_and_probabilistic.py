"""Pytest suite for ProbabilisticHazardReasoner and QLearningAgent."""

from app.ai.inference import InferenceEngine
from app.ai.knowledge_base import KnowledgeBase
from app.ai.perception import AgentPerceptSnapshot
from app.ai.probabilistic_reasoner import ProbabilisticHazardReasoner
from app.ai.q_learning_agent import QLearningAgent
from app.engine.models import Direction


def test_probabilistic_reasoner_computes_numpy_risk_matrix():
    """ProbabilisticHazardReasoner outputs 0.0 for safe cells and fractional risk for uncertain cells."""
    kb = KnowledgeBase(4)
    snap = AgentPerceptSnapshot(
        grid_size=4,
        position=(0, 0),
        facing=Direction.EAST,
        breeze=True,
        stench=False,
        glitter=False,
        bump=False,
        scream=False,
        has_gold=False,
        arrows_remaining=1,
        wumpus_killed=False,
    )
    InferenceEngine.update_and_infer(kb, snap)
    matrix = ProbabilisticHazardReasoner.compute_risk_matrix(kb)

    assert matrix.shape == (4, 4)
    assert matrix[0, 0] == 0.0
    assert 0.0 < matrix[1, 0] < 1.0
    target, risk = ProbabilisticHazardReasoner.select_risk_aware_target(
        kb, risk_threshold=0.6
    )
    assert target in ((1, 0), (0, 1))
    assert risk <= 0.6


def test_q_learning_train_and_compare_endpoint(client):
    """Q-learning trains with decaying epsilon and compares against KB Agent on identical seeds."""
    res = client.post(
        "/api/ai/rl/train-and-compare",
        json={
            "grid_size": 4,
            "difficulty": "normal",
            "num_episodes": 25,
            "num_eval": 4,
            "base_seed": 42,
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["learning_curve"]) == 25
    assert data["learning_curve"][-1]["epsilon"] < 1.0
    assert data["q_table_stats"]["states_learned"] > 0
    assert len(data["comparison"]) == 2
    assert {c["algorithm"] for c in data["comparison"]} == {"kb_agent", "q_learning"}

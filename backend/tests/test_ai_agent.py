"""Pytest suite for Propositional KB, InferenceEngine, Pathfinding, and KnowledgeBasedAgent."""

from app.ai.inference import InferenceEngine
from app.ai.kb_agent import KnowledgeBasedAgent
from app.ai.knowledge_base import KnowledgeBase
from app.ai.pathfinding import find_action_plan
from app.ai.perception import AgentPerceptSnapshot
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import Action, ActualMap, Direction, GameStatus, RulesConfig


def make_snapshot(
    pos=(0, 0),
    facing=Direction.EAST,
    breeze=False,
    stench=False,
    glitter=False,
    scream=False,
    has_gold=False,
    arrows=1,
):
    return AgentPerceptSnapshot(
        grid_size=4,
        position=pos,
        facing=facing,
        breeze=breeze,
        stench=stench,
        glitter=glitter,
        bump=False,
        scream=scream,
        has_gold=has_gold,
        arrows_remaining=arrows,
        wumpus_killed=scream,
    )


def test_no_breeze_no_stench_marks_neighbors_safe_with_explanation():
    """Absence of breeze and stench proves all adjacent cells safe with explanation."""
    kb = KnowledgeBase(4)
    report = InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 0)))

    assert (1, 0) in kb.safe_cells()
    assert (0, 1) in kb.safe_cells()
    assert kb.pit_probabilities[(1, 0)] == 0.0
    assert kb.wumpus_probabilities[(0, 1)] == 0.0
    assert any("no breeze" in exp.lower() for exp in report.explanations)


def test_breeze_uncertainty_not_treated_as_certainty():
    """Single breeze creates uncertainty across neighbors without false confirmation."""
    kb = KnowledgeBase(4)
    InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 0), breeze=True))

    assert (1, 0) not in kb.safe_cells()
    assert (0, 1) not in kb.safe_cells()
    assert (1, 0) not in kb.confirmed_pits
    assert (0, 1) not in kb.confirmed_pits
    assert 0.0 < kb.pit_probabilities[(1, 0)] < 1.0
    assert 0.0 < kb.pit_probabilities[(0, 1)] < 1.0


def test_unit_propagation_deduces_confirmed_pit():
    """When one neighbor of a breeze cell is proven safe, the other is confirmed a pit."""
    kb = KnowledgeBase(4)
    # (0,0) has no breeze -> (1,0) and (0,1) have no pit
    InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 0), breeze=False))
    # (1,0) has breeze -> neighbors are (0,0)[~P], (1,1), (2,0)
    InferenceEngine.update_and_infer(kb, make_snapshot(pos=(1, 0), breeze=True))
    # (0,1) has no breeze -> (1,1) has no pit!
    report = InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 1), breeze=False))

    # By unit propagation on (1,0)'s breeze clause, (2,0) MUST be a pit
    assert (2, 0) in kb.confirmed_pits
    assert kb.pit_probabilities[(2, 0)] == 1.0
    assert any("deduced to contain a pit" in exp.lower() for exp in report.explanations)


def test_stench_intersection_confirms_wumpus_and_scream_clears_it():
    """Intersecting stench clauses uniquely locate Wumpus; scream marks it dead."""
    kb = KnowledgeBase(4)
    InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 0)))
    # (1,0) stench -> candidates {(1,1), (2,0)}
    InferenceEngine.update_and_infer(kb, make_snapshot(pos=(1, 0), stench=True))
    # (0,1) stench -> candidates {(1,1), (0,2)}
    # Intersection is {(1,1)}!
    report = InferenceEngine.update_and_infer(kb, make_snapshot(pos=(0, 1), stench=True))

    assert kb.confirmed_wumpus == (1, 1)
    assert kb.wumpus_probabilities[(1, 1)] == 1.0
    assert any("uniquely" in exp.lower() for exp in report.explanations)

    # Scream clears Wumpus
    scream_report = InferenceEngine.update_and_infer(
        kb, make_snapshot(pos=(0, 1), scream=True)
    )
    assert kb.wumpus_dead is True
    assert kb.confirmed_wumpus is None
    assert (1, 1) in kb.no_wumpus
    assert any("killed" in exp.lower() for exp in scream_report.explanations)


def test_astar_pathfinding_finds_shortest_safe_route():
    """A* computes shortest orientation-aware action sequence over safe cells."""
    safe = {(0, 0), (1, 0), (1, 1)}
    plan, target, expanded = find_action_plan(
        (0, 0), Direction.EAST, [(1, 1)], safe, algorithm="astar"
    )
    assert target == (1, 1)
    assert plan == [Action.MOVE_FORWARD, Action.TURN_LEFT, Action.MOVE_FORWARD]
    assert expanded > 0


def test_kb_agent_solves_controlled_cave_and_records_explanations():
    """KnowledgeBasedAgent autonomously finds gold, grabs it, and escapes to win."""
    controlled = ActualMap(
        grid_size=4,
        start_pos=(0, 0),
        exit_pos=(0, 0),
        pits={(2, 0), (3, 2)},
        wumpus_pos=(0, 2),
        gold_pos=(1, 1),
        seed=1,
    )
    engine = WumpusGameEngine(actual_map=controlled)
    agent = KnowledgeBasedAgent(grid_size=4)

    history = agent.run_episode(engine, max_steps=60)

    assert engine.status == GameStatus.WON
    assert engine.has_gold is True
    assert engine.outcome_reason == "escaped_with_gold"
    assert len(history) == engine.moves_count
    assert all(rec.explanation and "Decision:" in rec.explanation for rec in history)
    assert history[-1].chosen_action == Action.CLIMB.value


def test_kb_agent_solves_seeded_random_caves():
    """KnowledgeBasedAgent succeeds on solvable seeded 4x4 caves without hidden access."""
    rules = RulesConfig(grid_size=4, difficulty="normal", safe_start_neighbors=True)
    wins = 0
    for seed in [10, 20, 30, 42]:
        engine = WumpusGameEngine(rules=rules, seed=seed)
        agent = KnowledgeBasedAgent(grid_size=4)
        agent.run_episode(engine, max_steps=100)
        if engine.status == GameStatus.WON:
            wins += 1
    assert wins >= 3

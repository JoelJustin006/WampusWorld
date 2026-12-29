"""Pytest suite for WumpusGameEngine mechanics, percepts, scoring, and isolation."""

import pytest

from app.engine.game_engine import WumpusGameEngine
from app.engine.models import Action, ActualMap, Direction, GameStatus, RulesConfig


def make_controlled_map() -> ActualMap:
    """Create a deterministic 4x4 map for unit testing exact mechanics:
    (0,0)=Start/Exit, (2,0)=Pit, (0,2)=Wumpus, (1,1)=Gold.
    """
    return ActualMap(
        grid_size=4,
        start_pos=(0, 0),
        exit_pos=(0, 0),
        pits={(2, 0)},
        wumpus_pos=(0, 2),
        gold_pos=(1, 1),
        seed=1,
    )


def test_initial_state_and_agent_isolation():
    """Engine starts at (0,0) facing EAST and never leaks hidden map data."""
    engine = WumpusGameEngine(actual_map=make_controlled_map())
    obs = engine.get_agent_observation()

    assert obs["position"] == [0, 0]
    assert obs["facing"] == "EAST"
    assert obs["score"] == 0
    assert obs["moves_count"] == 0
    assert obs["arrows_remaining"] == 1
    assert obs["has_gold"] is False
    assert obs["status"] == "in_progress"
    assert "pits" not in obs
    assert "wumpus_pos" not in obs
    assert "gold_pos" not in obs


def test_turns_forward_and_wall_bump():
    """Turning updates direction; moving into boundary triggers bump percept."""
    engine = WumpusGameEngine(actual_map=make_controlled_map())

    res = engine.step(Action.TURN_LEFT)
    assert res.facing == Direction.NORTH
    res = engine.step(Action.TURN_LEFT)
    assert res.facing == Direction.WEST

    # Moving WEST from (0,0) hits wall
    res = engine.step(Action.MOVE_FORWARD)
    assert res.position == (0, 0)
    assert res.percept.bump is True
    assert res.score == -3

    res = engine.step(Action.TURN_RIGHT)
    assert res.facing == Direction.NORTH
    assert res.percept.bump is False


def test_breeze_stench_glitter_grab_and_victory():
    """Explorer perceives breeze, stench, glitter, grabs gold, returns and climbs to win."""
    engine = WumpusGameEngine(actual_map=make_controlled_map())

    # Move EAST to (1,0) -> adjacent to pit at (2,0) => Breeze
    res = engine.step(Action.MOVE_FORWARD)
    assert res.position == (1, 0)
    assert res.percept.breeze is True
    assert res.percept.stench is False

    # Turn NORTH and move to (1,1) -> Gold is here => Glitter
    engine.step(Action.TURN_LEFT)
    res = engine.step(Action.MOVE_FORWARD)
    assert res.position == (1, 1)
    assert res.percept.glitter is True

    # Grab gold
    res = engine.step(Action.GRAB)
    assert res.gold_collected is True
    assert res.percept.glitter is False

    # Return to (0,0): turn WEST, forward to (0,1) (stench from Wumpus at (0,2))
    engine.step(Action.TURN_LEFT)
    res = engine.step(Action.MOVE_FORWARD)
    assert res.position == (0, 1)
    assert res.percept.stench is True

    # Turn SOUTH, forward to (0,0), climb out
    engine.step(Action.TURN_LEFT)
    engine.step(Action.MOVE_FORWARD)
    res = engine.step(Action.CLIMB)

    assert res.status == GameStatus.WON
    assert res.outcome_reason == "escaped_with_gold"
    # 9 actions (-9) + 1000 gold reward = 991
    assert res.score == 991
    assert set(map(tuple, engine.get_agent_observation()["visited_cells"])) == {
        (0, 0),
        (1, 0),
        (1, 1),
        (0, 1),
    }


def test_shoot_arrow_kills_wumpus_and_clears_stench():
    """Shooting toward Wumpus produces scream, consumes arrow, and removes stench."""
    engine = WumpusGameEngine(actual_map=make_controlled_map())

    # Face NORTH at (0,0) toward Wumpus at (0,2)
    engine.step(Action.TURN_LEFT)
    res = engine.step(Action.SHOOT)

    assert res.percept.scream is True
    assert res.wumpus_killed is True
    assert res.arrows_remaining == 0
    assert res.score == -12  # 2 moves (-2) + arrow (-10)

    # Move to (0,1): stench should now be False because Wumpus is dead
    res = engine.step(Action.MOVE_FORWARD)
    assert res.percept.stench is False

    # Stepping onto (0,2) is now safe
    res = engine.step(Action.MOVE_FORWARD)
    assert res.position == (0, 2)
    assert res.status == GameStatus.IN_PROGRESS


def test_pit_and_wumpus_deaths():
    """Stepping into a pit or onto a live Wumpus ends the game with -1000 penalty."""
    pit_engine = WumpusGameEngine(actual_map=make_controlled_map())
    pit_engine.step(Action.MOVE_FORWARD)  # (1,0)
    res = pit_engine.step(Action.MOVE_FORWARD)  # (2,0) Pit
    assert res.status == GameStatus.LOST
    assert res.outcome_reason == "pit_death"
    assert res.score == -1002

    with pytest.raises(RuntimeError):
        pit_engine.step(Action.TURN_LEFT)

    wumpus_engine = WumpusGameEngine(actual_map=make_controlled_map())
    wumpus_engine.step(Action.TURN_LEFT)  # NORTH
    wumpus_engine.step(Action.MOVE_FORWARD)  # (0,1)
    res = wumpus_engine.step(Action.MOVE_FORWARD)  # (0,2) Wumpus
    assert res.status == GameStatus.LOST
    assert res.outcome_reason == "wumpus_death"
    assert res.score == -1003


def test_climb_without_gold_respects_rules_config():
    """Climbing without gold loses by default, or wins if require_gold_to_win=False."""
    strict_engine = WumpusGameEngine(
        actual_map=make_controlled_map(),
        rules=RulesConfig(require_gold_to_win=True),
    )
    res = strict_engine.step(Action.CLIMB)
    assert res.status == GameStatus.LOST
    assert res.outcome_reason == "escaped_without_gold"

    lenient_engine = WumpusGameEngine(
        actual_map=make_controlled_map(),
        rules=RulesConfig(require_gold_to_win=False),
    )
    res = lenient_engine.step(Action.CLIMB)
    assert res.status == GameStatus.WON
    assert res.outcome_reason == "escaped_without_gold"

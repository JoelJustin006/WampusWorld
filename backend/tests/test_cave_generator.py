"""Pytest suite for CaveGenerator and environment validation."""

import pytest

from app.engine.cave_generator import CaveGenerator, validate_environment
from app.engine.models import ActualMap, RulesConfig


@pytest.mark.parametrize("grid_size", [4, 6, 8])
def test_generate_supported_grid_sizes(grid_size):
    """CaveGenerator produces valid, solvable caves for 4x4, 6x6, and 8x8."""
    rules = RulesConfig(grid_size=grid_size, difficulty="normal")
    cave = CaveGenerator(rules).generate(seed=42)

    assert cave.grid_size == grid_size
    assert cave.start_pos == (0, 0)
    assert cave.exit_pos == (0, 0)
    assert (0, 0) not in cave.pits
    assert cave.wumpus_pos != (0, 0)
    assert cave.gold_pos != (0, 0)
    assert cave.gold_pos not in cave.pits

    is_valid, errors = validate_environment(cave, require_solvable=True)
    assert is_valid, f"Expected valid cave, got errors: {errors}"


def test_deterministic_seed_reproducibility():
    """Same seed and rules produce identical caves; different seeds differ."""
    rules = RulesConfig(grid_size=6, difficulty="normal")
    cave_a = CaveGenerator(rules).generate(seed=12345)
    cave_b = CaveGenerator(rules).generate(seed=12345)
    cave_c = CaveGenerator(rules).generate(seed=99999)

    assert cave_a.to_dict() == cave_b.to_dict()
    assert cave_a.to_dict() != cave_c.to_dict()


def test_difficulty_scales_pit_count():
    """Hard difficulty places more pits than easy difficulty on 6x6."""
    easy_cave = CaveGenerator(RulesConfig(grid_size=6, difficulty="easy")).generate(seed=7)
    hard_cave = CaveGenerator(RulesConfig(grid_size=6, difficulty="hard")).generate(seed=7)
    assert len(hard_cave.pits) > len(easy_cave.pits)


def test_validate_environment_rejects_invalid_layouts():
    """validate_environment catches pit on start, gold in pit, and unsolvable caves."""
    pit_on_start = ActualMap(
        grid_size=4,
        start_pos=(0, 0),
        exit_pos=(0, 0),
        pits={(0, 0)},
        wumpus_pos=(2, 2),
        gold_pos=(3, 3),
    )
    ok, errors = validate_environment(pit_on_start)
    assert not ok
    assert any("start_pos" in e for e in errors)

    gold_in_pit = ActualMap(
        grid_size=4,
        start_pos=(0, 0),
        exit_pos=(0, 0),
        pits={(3, 3)},
        wumpus_pos=(2, 2),
        gold_pos=(3, 3),
    )
    ok, errors = validate_environment(gold_in_pit)
    assert not ok
    assert any("pit" in e.lower() for e in errors)

    unsolvable = ActualMap(
        grid_size=4,
        start_pos=(0, 0),
        exit_pos=(0, 0),
        pits={(1, 0), (0, 1)},
        wumpus_pos=(2, 2),
        gold_pos=(3, 3),
    )
    ok, errors = validate_environment(unsolvable, require_solvable=True)
    assert not ok
    assert any("valid path" in e for e in errors)

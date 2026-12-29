"""Procedural cave generation and environment validation for Wumpus World."""

from collections import deque
import random
from typing import Optional

from app.engine.models import ActualMap, RulesConfig


def validate_environment(
    actual_map: ActualMap,
    require_solvable: bool = True,
) -> tuple[bool, list[str]]:
    """Validate structural integrity and solvability of a Wumpus World map."""
    errors: list[str] = []

    if actual_map.grid_size not in (4, 6, 8):
        errors.append(f"Invalid grid_size {actual_map.grid_size}; expected 4, 6, or 8.")
        return False, errors

    if not actual_map.in_bounds(actual_map.start_pos):
        errors.append("start_pos is out of bounds.")
    if not actual_map.in_bounds(actual_map.exit_pos):
        errors.append("exit_pos is out of bounds.")

    for pit in actual_map.pits:
        if not actual_map.in_bounds(pit):
            errors.append(f"Pit {pit} is out of bounds.")
        if pit == actual_map.start_pos:
            errors.append("Pit cannot be placed on start_pos.")

    if actual_map.wumpus_pos is None:
        errors.append("wumpus_pos must be defined.")
    else:
        if not actual_map.in_bounds(actual_map.wumpus_pos):
            errors.append("wumpus_pos is out of bounds.")
        if actual_map.wumpus_pos == actual_map.start_pos:
            errors.append("Wumpus cannot be placed on start_pos.")

    if actual_map.gold_pos is None:
        errors.append("gold_pos must be defined.")
    else:
        if not actual_map.in_bounds(actual_map.gold_pos):
            errors.append("gold_pos is out of bounds.")
        if actual_map.gold_pos == actual_map.start_pos:
            errors.append("Gold cannot be placed on start_pos.")
        if actual_map.gold_pos in actual_map.pits:
            errors.append("Gold cannot be placed inside a pit.")

    if errors:
        return False, errors

    if require_solvable and not _is_solvable(actual_map):
        errors.append("Cave has no valid path from start_pos to gold_pos.")
        return False, errors

    return True, []


def _reachable_without_hazards(
    actual_map: ActualMap,
    blocked: set[tuple[int, int]],
) -> set[tuple[int, int]]:
    """BFS from start_pos avoiding any cell in `blocked`."""
    start = actual_map.start_pos
    if start in blocked:
        return set()

    visited: set[tuple[int, int]] = {start}
    queue: deque[tuple[int, int]] = deque([start])

    while queue:
        current = queue.popleft()
        for nxt in actual_map.adjacent_cells(current):
            if nxt not in visited and nxt not in blocked:
                visited.add(nxt)
                queue.append(nxt)
    return visited


def _is_solvable(actual_map: ActualMap) -> bool:
    """Check if gold is reachable from start_pos (directly or after killing Wumpus)."""
    assert actual_map.gold_pos is not None

    # Case 1: Gold reachable avoiding both pits and Wumpus.
    blocked_all = set(actual_map.pits)
    if actual_map.wumpus_pos is not None:
        blocked_all.add(actual_map.wumpus_pos)

    reachable_safe = _reachable_without_hazards(actual_map, blocked_all)
    if actual_map.gold_pos in reachable_safe:
        return True

    # Case 2: If Wumpus is in the same row/col as a reachable safe cell, it can be shot.
    if actual_map.wumpus_pos is not None and actual_map.wumpus_pos not in actual_map.pits:
        wx, wy = actual_map.wumpus_pos
        can_shoot_wumpus = any(cx == wx or cy == wy for (cx, cy) in reachable_safe)
        if can_shoot_wumpus:
            reachable_after_kill = _reachable_without_hazards(
                actual_map, set(actual_map.pits)
            )
            if actual_map.gold_pos in reachable_after_kill:
                return True

    return False


class CaveGenerator:
    """Generates randomized, validated Wumpus World caves."""

    def __init__(self, rules: Optional[RulesConfig] = None) -> None:
        self.rules = rules or RulesConfig()

    def generate(self, seed: Optional[int] = None, max_attempts: int = 200) -> ActualMap:
        """Generate a valid cave layout, optionally using a deterministic seed."""
        rng = random.Random(seed)
        size = self.rules.grid_size
        start_pos = (0, 0)
        exit_pos = (0, 0)

        all_cells = [(x, y) for x in range(size) for y in range(size)]
        protected = {start_pos}
        if self.rules.safe_start_neighbors:
            protected.update([(0, 1), (1, 0)])

        candidate_cells = [c for c in all_cells if c not in protected]
        pit_count = self.rules.pit_count()

        for _ in range(max_attempts):
            pits = set(rng.sample(candidate_cells, k=pit_count))

            wumpus_candidates = [c for c in candidate_cells if c not in pits]
            if not wumpus_candidates:
                continue
            wumpus_pos = rng.choice(wumpus_candidates)

            gold_candidates = [
                c for c in all_cells if c != start_pos and c not in pits
            ]
            if not gold_candidates:
                continue
            gold_pos = rng.choice(gold_candidates)

            cave = ActualMap(
                grid_size=size,
                start_pos=start_pos,
                exit_pos=exit_pos,
                pits=pits,
                wumpus_pos=wumpus_pos,
                gold_pos=gold_pos,
                seed=seed,
            )

            is_valid, _ = validate_environment(
                cave, require_solvable=self.rules.ensure_solvable
            )
            if is_valid:
                return cave

        raise RuntimeError(
            f"Failed to generate a valid solvable {size}x{size} cave after {max_attempts} attempts."
        )

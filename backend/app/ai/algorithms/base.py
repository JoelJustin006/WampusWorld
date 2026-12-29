"""Common interface and metrics model for Algorithm Laboratory agents."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import time
import tracemalloc
from typing import Optional

from app.engine.game_engine import WumpusGameEngine
from app.engine.models import Action, Direction, GameStatus


@dataclass
class AlgorithmRunResult:
    """Standardized performance and trace output for any dungeon algorithm."""

    algorithm: str
    label: str
    seed: Optional[int]
    grid_size: int
    won: bool
    outcome_reason: Optional[str]
    gold_collected: bool
    wumpus_killed: bool
    score: int
    path_length: int
    nodes_expanded: int
    peak_memory_bytes: int
    execution_time_ms: float
    explored_cells_count: int
    steps: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "algorithm": self.algorithm,
            "label": self.label,
            "seed": self.seed,
            "grid_size": self.grid_size,
            "won": self.won,
            "outcome_reason": self.outcome_reason,
            "gold_collected": self.gold_collected,
            "wumpus_killed": self.wumpus_killed,
            "score": self.score,
            "path_length": self.path_length,
            "nodes_expanded": self.nodes_expanded,
            "peak_memory_bytes": self.peak_memory_bytes,
            "execution_time_ms": round(self.execution_time_ms, 3),
            "explored_cells_count": self.explored_cells_count,
            "steps": self.steps,
        }


class BaseDungeonAgent(ABC):
    """Abstract base class ensuring all algorithms use only observable perceptions."""

    algorithm_id: str = "base"
    label: str = "Base Agent"

    def __init__(self, grid_size: int) -> None:
        self.grid_size = grid_size
        self.nodes_expanded: int = 0

    @abstractmethod
    def select_action(self, observation: dict) -> tuple[Action, str]:
        """Choose next action strictly from `observation` (no hidden cave access)."""

    def run(self, engine: WumpusGameEngine, max_steps: int = 200) -> AlgorithmRunResult:
        """Execute a full episode and measure time, memory, nodes, and path length."""
        tracemalloc.start()
        t0 = time.perf_counter()
        steps: list[dict] = []

        try:
            step_num = 0
            while engine.status == GameStatus.IN_PROGRESS and step_num < max_steps:
                step_num += 1
                obs = engine.get_agent_observation()
                action, reason = self.select_action(obs)
                result = engine.step(action)
                steps.append(
                    {
                        "step_number": step_num,
                        "position": list(result.position),
                        "facing": result.facing.value,
                        "percept": result.percept.to_dict(),
                        "action": result.action.value,
                        "reason": reason,
                        "score": result.score,
                    }
                )

            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            _, peak_mem = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        return AlgorithmRunResult(
            algorithm=self.algorithm_id,
            label=self.label,
            seed=engine.seed,
            grid_size=engine.grid_size,
            won=(engine.status == GameStatus.WON),
            outcome_reason=engine.outcome_reason,
            gold_collected=engine.has_gold,
            wumpus_killed=not engine.wumpus_alive,
            score=engine.score,
            path_length=engine.moves_count,
            nodes_expanded=self.nodes_expanded,
            peak_memory_bytes=int(peak_mem),
            execution_time_ms=elapsed_ms,
            explored_cells_count=len(engine.visited_cells),
            steps=steps,
        )


def in_bounds(cell: tuple[int, int], grid_size: int) -> bool:
    return 0 <= cell[0] < grid_size and 0 <= cell[1] < grid_size


def adjacent_in_bounds(cell: tuple[int, int], grid_size: int) -> list[tuple[int, int]]:
    x, y = cell
    candidates = [(x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y)]
    return [c for c in candidates if in_bounds(c, grid_size)]


def direction_to_neighbor(src: tuple[int, int], dst: tuple[int, int]) -> Direction:
    dx = dst[0] - src[0]
    dy = dst[1] - src[1]
    if dx == 1:
        return Direction.EAST
    if dx == -1:
        return Direction.WEST
    if dy == 1:
        return Direction.NORTH
    return Direction.SOUTH

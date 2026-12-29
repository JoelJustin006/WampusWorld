"""Data models, enums, and configurable rules for Wumpus World Game Engine."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Direction(str, Enum):
    """Cardinal orientation of the explorer."""

    NORTH = "NORTH"
    EAST = "EAST"
    SOUTH = "SOUTH"
    WEST = "WEST"

    def turn_left(self) -> "Direction":
        order = [Direction.NORTH, Direction.WEST, Direction.SOUTH, Direction.EAST]
        return order[(order.index(self) + 1) % 4]

    def turn_right(self) -> "Direction":
        order = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
        return order[(order.index(self) + 1) % 4]

    def delta(self) -> tuple[int, int]:
        """Return (dx, dy) movement vector on a grid where (0,0) is bottom-left."""
        deltas = {
            Direction.NORTH: (0, 1),
            Direction.EAST: (1, 0),
            Direction.SOUTH: (0, -1),
            Direction.WEST: (-1, 0),
        }
        return deltas[self]


class Action(str, Enum):
    """Standard Wumpus World actions."""

    MOVE_FORWARD = "MOVE_FORWARD"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    GRAB = "GRAB"
    SHOOT = "SHOOT"
    CLIMB = "CLIMB"


class GameStatus(str, Enum):
    """Lifecycle status of a Wumpus World session."""

    IN_PROGRESS = "in_progress"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class Percept:
    """Sensory percepts observable at the explorer's current cell."""

    breeze: bool = False
    stench: bool = False
    glitter: bool = False
    bump: bool = False
    scream: bool = False

    def to_dict(self) -> dict[str, bool]:
        return {
            "breeze": self.breeze,
            "stench": self.stench,
            "glitter": self.glitter,
            "bump": self.bump,
            "scream": self.scream,
        }


@dataclass(frozen=True)
class RulesConfig:
    """Configurable Wumpus World ruleset and scoring parameters."""

    grid_size: int = 4
    difficulty: str = "normal"
    initial_arrows: int = 1
    step_cost: int = -1
    arrow_cost: int = -10
    gold_reward: int = 1000
    death_penalty: int = -1000
    require_gold_to_win: bool = True
    ensure_solvable: bool = True
    safe_start_neighbors: bool = False

    def __post_init__(self) -> None:
        if self.grid_size not in (4, 6, 8):
            raise ValueError(f"Unsupported grid_size: {self.grid_size}. Must be 4, 6, or 8.")
        if self.difficulty not in ("easy", "normal", "hard"):
            raise ValueError(
                f"Unsupported difficulty: {self.difficulty}. Must be easy, normal, or hard."
            )
        if self.initial_arrows < 0:
            raise ValueError("initial_arrows cannot be negative.")

    def pit_count(self) -> int:
        """Compute number of pits based on grid size and difficulty."""
        density_map = {
            "easy": 0.12,
            "normal": 0.18,
            "hard": 0.25,
        }
        total_cells = self.grid_size * self.grid_size
        count = max(1, round((total_cells - 2) * density_map[self.difficulty]))
        return min(count, total_cells - 3)


@dataclass
class ActualMap:
    """Hidden ground-truth cave layout owned exclusively by the Game Engine."""

    grid_size: int
    start_pos: tuple[int, int]
    exit_pos: tuple[int, int]
    pits: set[tuple[int, int]] = field(default_factory=set)
    wumpus_pos: Optional[tuple[int, int]] = None
    gold_pos: Optional[tuple[int, int]] = None
    seed: Optional[int] = None

    def in_bounds(self, pos: tuple[int, int]) -> bool:
        x, y = pos
        return 0 <= x < self.grid_size and 0 <= y < self.grid_size

    def adjacent_cells(self, pos: tuple[int, int]) -> list[tuple[int, int]]:
        x, y = pos
        candidates = [(x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y)]
        return [c for c in candidates if self.in_bounds(c)]

    def to_dict(self) -> dict:
        return {
            "grid_size": self.grid_size,
            "start_pos": list(self.start_pos),
            "exit_pos": list(self.exit_pos),
            "pits": sorted([list(p) for p in self.pits]),
            "wumpus_pos": list(self.wumpus_pos) if self.wumpus_pos else None,
            "gold_pos": list(self.gold_pos) if self.gold_pos else None,
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ActualMap":
        return cls(
            grid_size=int(data["grid_size"]),
            start_pos=tuple(data["start_pos"]),
            exit_pos=tuple(data["exit_pos"]),
            pits={tuple(p) for p in data.get("pits", [])},
            wumpus_pos=tuple(data["wumpus_pos"]) if data.get("wumpus_pos") else None,
            gold_pos=tuple(data["gold_pos"]) if data.get("gold_pos") else None,
            seed=data.get("seed"),
        )


@dataclass
class StepResult:
    """Result of executing a single action in the Game Engine."""

    action: Action
    percept: Percept
    position: tuple[int, int]
    facing: Direction
    score: int
    status: GameStatus
    outcome_reason: Optional[str]
    moves_count: int
    gold_collected: bool
    wumpus_killed: bool
    arrows_remaining: int

    def to_dict(self) -> dict:
        return {
            "action": self.action.value,
            "percept": self.percept.to_dict(),
            "position": list(self.position),
            "facing": self.facing.value,
            "score": self.score,
            "status": self.status.value,
            "outcome_reason": self.outcome_reason,
            "moves_count": self.moves_count,
            "gold_collected": self.gold_collected,
            "wumpus_killed": self.wumpus_killed,
            "arrows_remaining": self.arrows_remaining,
        }

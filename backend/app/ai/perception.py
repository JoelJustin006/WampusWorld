"""Perception system translating engine observations into agent percept snapshots."""

from dataclasses import dataclass
from app.engine.models import Direction


@dataclass(frozen=True)
class AgentPerceptSnapshot:
    """Partial-observability snapshot available to the AI agent at one step."""

    grid_size: int
    position: tuple[int, int]
    facing: Direction
    breeze: bool
    stench: bool
    glitter: bool
    bump: bool
    scream: bool
    has_gold: bool
    arrows_remaining: int
    wumpus_killed: bool

    def to_percept_dict(self) -> dict[str, bool]:
        return {
            "breeze": self.breeze,
            "stench": self.stench,
            "glitter": self.glitter,
            "bump": self.bump,
            "scream": self.scream,
        }


class PerceptionSystem:
    """Extracts strictly observable percepts from the engine observation dict."""

    @staticmethod
    def perceive(observation: dict) -> AgentPerceptSnapshot:
        """Build an AgentPerceptSnapshot without accessing any hidden cave data."""
        percept = observation.get("percept", {})
        pos = observation["position"]
        return AgentPerceptSnapshot(
            grid_size=int(observation["grid_size"]),
            position=(int(pos[0]), int(pos[1])),
            facing=Direction(observation["facing"]),
            breeze=bool(percept.get("breeze", False)),
            stench=bool(percept.get("stench", False)),
            glitter=bool(percept.get("glitter", False)),
            bump=bool(percept.get("bump", False)),
            scream=bool(percept.get("scream", False)),
            has_gold=bool(observation.get("has_gold", False)),
            arrows_remaining=int(observation.get("arrows_remaining", 0)),
            wumpus_killed=bool(observation.get("wumpus_killed", False)),
        )

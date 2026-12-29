"""Core Wumpus World simulation engine with strict hidden-state isolation."""

from typing import Optional

from app.engine.cave_generator import CaveGenerator, validate_environment
from app.engine.models import (
    Action,
    ActualMap,
    Direction,
    GameStatus,
    Percept,
    RulesConfig,
    StepResult,
)


class WumpusGameEngine:
    """Executes Wumpus World physics, percept generation, scoring, and win/loss rules."""

    def __init__(
        self,
        actual_map: Optional[ActualMap] = None,
        rules: Optional[RulesConfig] = None,
        seed: Optional[int] = None,
    ) -> None:
        self.rules = rules or RulesConfig()
        if actual_map is not None:
            is_valid, errors = validate_environment(
                actual_map, require_solvable=False
            )
            if not is_valid:
                raise ValueError(f"Invalid ActualMap: {'; '.join(errors)}")
            self._actual_map = actual_map
        else:
            generator = CaveGenerator(self.rules)
            self._actual_map = generator.generate(seed=seed)

        self.explorer_pos: tuple[int, int] = self._actual_map.start_pos
        self.facing: Direction = Direction.EAST
        self.arrows_remaining: int = self.rules.initial_arrows
        self.arrows_used: int = 0
        self.has_gold: bool = False
        self.wumpus_alive: bool = self._actual_map.wumpus_pos is not None
        self.score: int = 0
        self.moves_count: int = 0
        self.status: GameStatus = GameStatus.IN_PROGRESS
        self.outcome_reason: Optional[str] = None
        self.visited_cells: list[tuple[int, int]] = [self.explorer_pos]
        self.move_history: list[dict] = []
        self.last_percept: Percept = self._compute_percepts(bump=False, scream=False)

    @property
    def grid_size(self) -> int:
        return self._actual_map.grid_size

    @property
    def seed(self) -> Optional[int]:
        return self._actual_map.seed

    def _compute_percepts(self, bump: bool, scream: bool) -> Percept:
        """Compute sensory percepts at the explorer's current cell."""
        adj = self._actual_map.adjacent_cells(self.explorer_pos)
        breeze = any(cell in self._actual_map.pits for cell in adj)
        stench = (
            self.wumpus_alive
            and self._actual_map.wumpus_pos is not None
            and (
                self._actual_map.wumpus_pos == self.explorer_pos
                or self._actual_map.wumpus_pos in adj
            )
        )
        glitter = (
            not self.has_gold
            and self._actual_map.gold_pos is not None
            and self.explorer_pos == self._actual_map.gold_pos
        )
        return Percept(
            breeze=breeze,
            stench=stench,
            glitter=glitter,
            bump=bump,
            scream=scream,
        )

    def step(self, action: Action | str) -> StepResult:
        """Execute one player or agent action and return the resulting observation."""
        if self.status != GameStatus.IN_PROGRESS:
            raise RuntimeError(
                f"Cannot execute action {action}; game already ended ({self.outcome_reason})."
            )

        act = action if isinstance(action, Action) else Action(action)
        bump = False
        scream = False

        self.moves_count += 1
        self.score += self.rules.step_cost

        if act == Action.TURN_LEFT:
            self.facing = self.facing.turn_left()
        elif act == Action.TURN_RIGHT:
            self.facing = self.facing.turn_right()
        elif act == Action.MOVE_FORWARD:
            dx, dy = self.facing.delta()
            next_pos = (self.explorer_pos[0] + dx, self.explorer_pos[1] + dy)
            if self._actual_map.in_bounds(next_pos):
                self.explorer_pos = next_pos
                if next_pos not in self.visited_cells:
                    self.visited_cells.append(next_pos)
                self._check_hazard_collision()
            else:
                bump = True
        elif act == Action.GRAB:
            if not self.has_gold and self.explorer_pos == self._actual_map.gold_pos:
                self.has_gold = True
        elif act == Action.SHOOT:
            if self.arrows_remaining > 0:
                self.arrows_remaining -= 1
                self.arrows_used += 1
                self.score += self.rules.arrow_cost
                scream = self._fire_arrow()
        elif act == Action.CLIMB:
            if self.explorer_pos == self._actual_map.exit_pos:
                if self.has_gold:
                    self.score += self.rules.gold_reward
                    self.status = GameStatus.WON
                    self.outcome_reason = "escaped_with_gold"
                elif not self.rules.require_gold_to_win:
                    self.status = GameStatus.WON
                    self.outcome_reason = "escaped_without_gold"
                else:
                    self.status = GameStatus.LOST
                    self.outcome_reason = "escaped_without_gold"

        self.last_percept = self._compute_percepts(bump=bump, scream=scream)

        result = StepResult(
            action=act,
            percept=self.last_percept,
            position=self.explorer_pos,
            facing=self.facing,
            score=self.score,
            status=self.status,
            outcome_reason=self.outcome_reason,
            moves_count=self.moves_count,
            gold_collected=self.has_gold,
            wumpus_killed=not self.wumpus_alive,
            arrows_remaining=self.arrows_remaining,
        )
        self.move_history.append(result.to_dict())
        return result

    def _check_hazard_collision(self) -> None:
        """Check whether the explorer stepped onto a pit or live Wumpus."""
        if self.explorer_pos in self._actual_map.pits:
            self.score += self.rules.death_penalty
            self.status = GameStatus.LOST
            self.outcome_reason = "pit_death"
        elif self.wumpus_alive and self.explorer_pos == self._actual_map.wumpus_pos:
            self.score += self.rules.death_penalty
            self.status = GameStatus.LOST
            self.outcome_reason = "wumpus_death"

    def _fire_arrow(self) -> bool:
        """Trace arrow along facing direction until wall or Wumpus hit."""
        if not self.wumpus_alive or self._actual_map.wumpus_pos is None:
            return False

        dx, dy = self.facing.delta()
        cx, cy = self.explorer_pos
        while True:
            cx += dx
            cy += dy
            if not self._actual_map.in_bounds((cx, cy)):
                return False
            if (cx, cy) == self._actual_map.wumpus_pos:
                self.wumpus_alive = False
                return True

    def get_agent_observation(self) -> dict:
        """Return ONLY agent-visible state and percepts (no hidden cave data)."""
        return {
            "grid_size": self.grid_size,
            "start_pos": list(self._actual_map.start_pos),
            "exit_pos": list(self._actual_map.exit_pos),
            "position": list(self.explorer_pos),
            "facing": self.facing.value,
            "percept": self.last_percept.to_dict(),
            "score": self.score,
            "moves_count": self.moves_count,
            "arrows_remaining": self.arrows_remaining,
            "arrows_used": self.arrows_used,
            "has_gold": self.has_gold,
            "wumpus_killed": not self.wumpus_alive,
            "visited_cells": [list(c) for c in self.visited_cells],
            "explored_cells_count": len(self.visited_cells),
            "status": self.status.value,
            "outcome_reason": self.outcome_reason,
        }

    def get_actual_map_state(self) -> dict:
        """Return hidden ground-truth map for persistence, replay, or post-game reveal."""
        return self._actual_map.to_dict()

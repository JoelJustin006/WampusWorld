"""Autonomous Knowledge-Based Agent with risk evaluation and decision explanations."""

from dataclasses import dataclass, field
from typing import Optional

from app.ai.inference import InferenceEngine, InferenceReport
from app.ai.knowledge_base import KnowledgeBase
from app.ai.pathfinding import (
    direction_between,
    find_action_plan,
    turn_actions_to_face,
)
from app.ai.perception import AgentPerceptSnapshot, PerceptionSystem
from app.engine.models import Action


@dataclass
class DecisionRecord:
    """Complete audit trail for a single AI perception-reasoning-action cycle."""

    step_number: int
    position: tuple[int, int]
    facing: str
    percepts: dict[str, bool]
    kb_updates: list[str]
    logical_conclusions: list[str]
    candidate_actions: list[str]
    chosen_action: str
    explanation: str
    knowledge_map: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "step_number": self.step_number,
            "position": list(self.position),
            "facing": self.facing,
            "percepts": self.percepts,
            "kb_updates": self.kb_updates,
            "logical_conclusions": self.logical_conclusions,
            "candidate_actions": self.candidate_actions,
            "chosen_action": self.chosen_action,
            "explanation": self.explanation,
            "knowledge_map": self.knowledge_map,
        }


class RiskEvaluator:
    """Evaluates hazard risk for uncertain frontier cells."""

    @staticmethod
    def combined_risk(kb: KnowledgeBase, cell: tuple[int, int]) -> float:
        """Compute probability that cell contains either a pit or a live Wumpus."""
        p_pit = kb.pit_probabilities.get(cell, 0.15)
        p_wumpus = kb.wumpus_probabilities.get(cell, 0.05)
        return min(1.0, 1.0 - (1.0 - p_pit) * (1.0 - p_wumpus))

    @staticmethod
    def frontier_candidates(kb: KnowledgeBase) -> list[tuple[tuple[int, int], float]]:
        """Return unvisited cells adjacent to known safe cells, sorted by lowest risk."""
        safe = kb.safe_cells()
        frontier: set[tuple[int, int]] = set()
        for s in safe:
            for adj in kb.adjacent_cells(s):
                if adj not in kb.visited and adj not in kb.confirmed_pits:
                    if not (kb.confirmed_wumpus == adj and not kb.wumpus_dead):
                        frontier.add(adj)

        scored = [(cell, RiskEvaluator.combined_risk(kb, cell)) for cell in frontier]
        scored.sort(key=lambda item: (item[1], item[0]))
        return scored


class KnowledgeBasedAgent:
    """Autonomous Wumpus World agent driven by propositional logic and A* planning."""

    def __init__(self, grid_size: int, path_algorithm: str = "astar") -> None:
        self.grid_size = grid_size
        self.path_algorithm = path_algorithm
        self.kb = KnowledgeBase(grid_size)
        self.planned_actions: list[Action] = []
        self.planned_goal_reason: str = ""
        self.decision_history: list[DecisionRecord] = []
        self.total_nodes_expanded: int = 0
        self.step_counter: int = 0

    def decide_next_action(self, observation: dict) -> tuple[Action, DecisionRecord]:
        """Perceive environment, update KB, infer hazards, and choose next action."""
        self.step_counter += 1
        snapshot = PerceptionSystem.perceive(observation)
        report = InferenceEngine.update_and_infer(self.kb, snapshot)

        chosen_action, candidates, reason = self._select_action(snapshot, report)
        explanation = self._compose_explanation(report, reason)

        record = DecisionRecord(
            step_number=self.step_counter,
            position=snapshot.position,
            facing=snapshot.facing.value,
            percepts=snapshot.to_percept_dict(),
            kb_updates=report.kb_updates,
            logical_conclusions=report.conclusions,
            candidate_actions=candidates,
            chosen_action=chosen_action.value,
            explanation=explanation,
            knowledge_map=self.kb.to_dict(),
        )
        self.decision_history.append(record)
        return chosen_action, record

    def _select_action(
        self,
        snapshot: AgentPerceptSnapshot,
        report: InferenceReport,
    ) -> tuple[Action, list[str], str]:
        pos = snapshot.position
        facing = snapshot.facing
        safe = self.kb.safe_cells()

        # Priority 1: Grab gold immediately if glitter is perceived
        if snapshot.glitter and not snapshot.has_gold:
            self.planned_actions.clear()
            return (
                Action.GRAB,
                [Action.GRAB.value],
                f"Gold glitter detected at {pos}. Grabbing the gold immediately.",
            )

        # Priority 2: Escape planning once gold is collected
        if snapshot.has_gold:
            if pos == (0, 0):
                self.planned_actions.clear()
                return (
                    Action.CLIMB,
                    [Action.CLIMB.value],
                    "Gold is secured and agent has returned to exit (0, 0). Climbing out to win.",
                )
            plan, _, expanded = find_action_plan(
                pos, facing, [(0, 0)], safe, algorithm=self.path_algorithm
            )
            self.total_nodes_expanded += expanded
            if plan:
                return (
                    plan[0],
                    [a.value for a in plan[:3]],
                    f"Gold is secured. Following optimal safe path back to exit (0, 0) ({len(plan)} steps remaining).",
                )

        # Priority 3: Explore nearest unvisited proven-safe cell
        unvisited_safe = self.kb.unvisited_safe_cells()
        if unvisited_safe:
            plan, target, expanded = find_action_plan(
                pos, facing, unvisited_safe, safe, algorithm=self.path_algorithm
            )
            self.total_nodes_expanded += expanded
            if plan and target is not None:
                return (
                    plan[0],
                    [f"EXPLORE {target}", plan[0].value],
                    f"Navigating via proven safe cells to unvisited safe cell {target}.",
                )

        # Priority 4: Shoot confirmed Wumpus if arrow is available
        if (
            self.kb.confirmed_wumpus is not None
            and not self.kb.wumpus_dead
            and snapshot.arrows_remaining > 0
        ):
            w_pos = self.kb.confirmed_wumpus
            aligned_safe = [
                c for c in safe if c[0] == w_pos[0] or c[1] == w_pos[1]
            ]
            if pos in aligned_safe:
                target_dir = direction_between(pos, w_pos)
                if target_dir is not None:
                    turns = turn_actions_to_face(facing, target_dir)
                    if not turns:
                        return (
                            Action.SHOOT,
                            [Action.SHOOT.value],
                            f"Aligned with confirmed Wumpus at {w_pos}. Firing arrow to clear the path.",
                        )
                    return (
                        turns[0],
                        [turns[0].value, Action.SHOOT.value],
                        f"Turning toward confirmed Wumpus at {w_pos} to prepare a shot.",
                    )
            elif aligned_safe:
                plan, target, expanded = find_action_plan(
                    pos, facing, aligned_safe, safe, algorithm=self.path_algorithm
                )
                self.total_nodes_expanded += expanded
                if plan:
                    return (
                        plan[0],
                        [f"ALIGN_SHOT {target}", plan[0].value],
                        f"Moving to safe vantage cell {target} to shoot confirmed Wumpus at {w_pos}.",
                    )

        # Priority 5: Risk-evaluated uncertain frontier exploration (partial observability)
        risky_candidates = RiskEvaluator.frontier_candidates(self.kb)
        if risky_candidates:
            best_cell, risk = risky_candidates[0]
            if risk <= 0.65:
                allowed_with_target = safe | {best_cell}
                plan, _, expanded = find_action_plan(
                    pos, facing, [best_cell], allowed_with_target, algorithm=self.path_algorithm
                )
                self.total_nodes_expanded += expanded
                if plan:
                    return (
                        plan[0],
                        [f"RISK_MOVE {best_cell} (risk={risk:.2f})"],
                        f"No proven safe unvisited cells remain. Selecting lowest-risk frontier cell "
                        f"{best_cell} (estimated hazard probability {risk:.0%}).",
                    )

        # Priority 6: Retreat to exit (0, 0) if no acceptable moves remain
        if pos == (0, 0):
            return (
                Action.CLIMB,
                [Action.CLIMB.value],
                "No safe or acceptable-risk exploration paths remain. Climbing out at (0, 0) to preserve life.",
            )
        plan, _, expanded = find_action_plan(
            pos, facing, [(0, 0)], safe, algorithm=self.path_algorithm
        )
        self.total_nodes_expanded += expanded
        if plan:
            return (
                plan[0],
                [Action.CLIMB.value, plan[0].value],
                "Returning to exit (0, 0) because remaining frontier cells carry excessive risk.",
            )

        return (
            Action.TURN_LEFT,
            [Action.TURN_LEFT.value],
            "Reorienting at current cell.",
        )

    @staticmethod
    def _compose_explanation(report: InferenceReport, decision_reason: str) -> str:
        parts = list(report.explanations)
        parts.append(f"Decision: {decision_reason}")
        return " ".join(parts)

    def run_episode(self, engine, max_steps: int = 200) -> list[DecisionRecord]:
        """Execute a full autonomous episode against WumpusGameEngine."""
        from app.engine.models import GameStatus

        while engine.status == GameStatus.IN_PROGRESS and self.step_counter < max_steps:
            obs = engine.get_agent_observation()
            action, _ = self.decide_next_action(obs)
            engine.step(action)
        return self.decision_history

"""Uninformed Depth-First Search (DFS) Dungeon Agent (no logical inference)."""

from app.ai.algorithms.base import BaseDungeonAgent, adjacent_in_bounds
from app.ai.pathfinding import find_action_plan
from app.engine.models import Action, Direction


class DFSAgent(BaseDungeonAgent):
    """Explores reachable frontier using Depth-First Search without propositional KB."""

    algorithm_id = "dfs"
    label = "Depth-First Search (DFS)"

    def __init__(self, grid_size: int) -> None:
        super().__init__(grid_size)
        self.visited: set[tuple[int, int]] = set()
        self.stack: list[tuple[int, int]] = []

    def select_action(self, observation: dict) -> tuple[Action, str]:
        pos = tuple(observation["position"])
        facing = Direction(observation["facing"])
        percept = observation["percept"]
        has_gold = bool(observation["has_gold"])

        if pos not in self.visited:
            self.visited.add(pos)
            for adj in adjacent_in_bounds(pos, self.grid_size):
                if adj not in self.visited:
                    self.stack.append(adj)

        if percept.get("glitter") and not has_gold:
            return Action.GRAB, "Glitter perceived; grabbing gold."

        if has_gold:
            if pos == (0, 0):
                return Action.CLIMB, "Returned to exit (0,0) with gold; climbing out."
            plan, _, expanded = find_action_plan(
                pos, facing, [(0, 0)], self.visited, algorithm="dfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"DFS returning to exit (0,0)."

        while self.stack and self.stack[-1] in self.visited:
            self.stack.pop()

        if self.stack:
            target = self.stack[-1]
            allowed = self.visited | {target}
            plan, _, expanded = find_action_plan(
                pos, facing, [target], allowed, algorithm="dfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"DFS diving toward frontier cell {target}."

        if pos == (0, 0):
            return Action.CLIMB, "No frontier cells remaining; climbing out."
        plan, _, expanded = find_action_plan(
            pos, facing, [(0, 0)], self.visited, algorithm="dfs"
        )
        self.nodes_expanded += expanded
        return (plan[0], "DFS retreating to exit.") if plan else (Action.TURN_LEFT, "Reorienting.")

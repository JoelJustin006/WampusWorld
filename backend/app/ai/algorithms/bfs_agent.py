"""Uninformed Breadth-First Search (BFS) Dungeon Agent (no logical inference)."""

from collections import deque
from app.ai.algorithms.base import BaseDungeonAgent, adjacent_in_bounds
from app.ai.pathfinding import find_action_plan
from app.engine.models import Action, Direction


class BFSAgent(BaseDungeonAgent):
    """Explores reachable frontier using Breadth-First Search without propositional KB."""

    algorithm_id = "bfs"
    label = "Breadth-First Search (BFS)"

    def __init__(self, grid_size: int) -> None:
        super().__init__(grid_size)
        self.visited: set[tuple[int, int]] = set()
        self.frontier: deque[tuple[int, int]] = deque()
        self.enqueued: set[tuple[int, int]] = set()

    def select_action(self, observation: dict) -> tuple[Action, str]:
        pos = tuple(observation["position"])
        facing = Direction(observation["facing"])
        percept = observation["percept"]
        has_gold = bool(observation["has_gold"])

        if pos not in self.visited:
            self.visited.add(pos)
            self.enqueued.add(pos)
            for adj in adjacent_in_bounds(pos, self.grid_size):
                if adj not in self.visited and adj not in self.enqueued:
                    self.frontier.append(adj)
                    self.enqueued.add(adj)

        if percept.get("glitter") and not has_gold:
            return Action.GRAB, "Glitter perceived; grabbing gold."

        if has_gold:
            if pos == (0, 0):
                return Action.CLIMB, "Returned to exit (0,0) with gold; climbing out."
            plan, _, expanded = find_action_plan(
                pos, facing, [(0, 0)], self.visited, algorithm="bfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"BFS returning to exit (0,0) ({len(plan)} steps left)."

        while self.frontier and self.frontier[0] in self.visited:
            self.frontier.popleft()

        if self.frontier:
            target = self.frontier[0]
            allowed = self.visited | {target}
            plan, _, expanded = find_action_plan(
                pos, facing, [target], allowed, algorithm="bfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"BFS expanding toward frontier cell {target}."

        if pos == (0, 0):
            return Action.CLIMB, "No frontier cells remaining; climbing out."
        plan, _, expanded = find_action_plan(
            pos, facing, [(0, 0)], self.visited, algorithm="bfs"
        )
        self.nodes_expanded += expanded
        return (plan[0], "BFS retreating to exit.") if plan else (Action.TURN_LEFT, "Reorienting.")

"""Greedy Best-First Search (GBFS) Dungeon Agent (pure heuristic, no propositional KB)."""

import heapq
from app.ai.algorithms.base import BaseDungeonAgent, adjacent_in_bounds
from app.ai.pathfinding import find_action_plan
from app.engine.models import Action, Direction


class GBFSAgent(BaseDungeonAgent):
    """Selects frontier cells greedily by Manhattan distance to center/unvisited frontier."""

    algorithm_id = "gbfs"
    label = "Greedy Best-First Search (GBFS)"

    def __init__(self, grid_size: int) -> None:
        super().__init__(grid_size)
        self.visited: set[tuple[int, int]] = set()

    def select_action(self, observation: dict) -> tuple[Action, str]:
        pos = tuple(observation["position"])
        facing = Direction(observation["facing"])
        percept = observation["percept"]
        has_gold = bool(observation["has_gold"])

        if pos not in self.visited:
            self.visited.add(pos)

        if percept.get("glitter") and not has_gold:
            return Action.GRAB, "Glitter perceived; grabbing gold."

        if has_gold:
            if pos == (0, 0):
                return Action.CLIMB, "Returned to exit (0,0) with gold; climbing out."
            plan, _, expanded = find_action_plan(
                pos, facing, [(0, 0)], self.visited, algorithm="gbfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], "GBFS returning greedily to exit (0,0)."

        # Greedy heuristic: closest unvisited neighbor to current position & center
        center = (self.grid_size - 1) / 2.0
        candidates: list[tuple[float, tuple[int, int]]] = []
        for v in self.visited:
            for adj in adjacent_in_bounds(v, self.grid_size):
                if adj not in self.visited:
                    h = abs(adj[0] - pos[0]) + abs(adj[1] - pos[1]) + 0.25 * (
                        abs(adj[0] - center) + abs(adj[1] - center)
                    )
                    heapq.heappush(candidates, (h, adj))

        if candidates:
            _, target = heapq.heappop(candidates)
            allowed = self.visited | {target}
            plan, _, expanded = find_action_plan(
                pos, facing, [target], allowed, algorithm="gbfs"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"GBFS greedily pursuing {target}."

        if pos == (0, 0):
            return Action.CLIMB, "No frontier cells remaining; climbing out."
        plan, _, expanded = find_action_plan(
            pos, facing, [(0, 0)], self.visited, algorithm="gbfs"
        )
        self.nodes_expanded += expanded
        return (plan[0], "GBFS retreating to exit.") if plan else (Action.TURN_LEFT, "Reorienting.")

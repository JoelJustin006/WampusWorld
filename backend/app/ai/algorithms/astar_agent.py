"""Informed A* Search Dungeon Agent (heuristic pathfinding, no propositional KB)."""

import heapq
from app.ai.algorithms.base import BaseDungeonAgent, adjacent_in_bounds
from app.ai.pathfinding import find_action_plan
from app.engine.models import Action, Direction


class AStarAgent(BaseDungeonAgent):
    """Uses A* cost + Manhattan/percept heuristic without propositional resolution."""

    algorithm_id = "astar"
    label = "A* Search"

    def __init__(self, grid_size: int) -> None:
        super().__init__(grid_size)
        self.visited: set[tuple[int, int]] = set()
        self.cell_risk_cost: dict[tuple[int, int], int] = {}

    def select_action(self, observation: dict) -> tuple[Action, str]:
        pos = tuple(observation["position"])
        facing = Direction(observation["facing"])
        percept = observation["percept"]
        has_gold = bool(observation["has_gold"])

        if pos not in self.visited:
            self.visited.add(pos)
            local_penalty = (5 if percept.get("breeze") else 0) + (
                5 if percept.get("stench") else 0
            )
            for adj in adjacent_in_bounds(pos, self.grid_size):
                if adj not in self.visited:
                    if local_penalty == 0:
                        self.cell_risk_cost[adj] = 0
                    else:
                        self.cell_risk_cost[adj] = self.cell_risk_cost.get(adj, 0) + local_penalty

        if percept.get("glitter") and not has_gold:
            return Action.GRAB, "Glitter perceived; grabbing gold."

        if has_gold:
            if pos == (0, 0):
                return Action.CLIMB, "Returned to exit (0,0) with gold; climbing out."
            plan, _, expanded = find_action_plan(
                pos, facing, [(0, 0)], self.visited, algorithm="astar"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"A* optimal return to exit (0,0)."

        # Rank unvisited neighbors of visited cells by f = g_risk + manhattan_dist
        candidates: list[tuple[int, tuple[int, int]]] = []
        for v in self.visited:
            for adj in adjacent_in_bounds(v, self.grid_size):
                if adj not in self.visited:
                    dist = abs(adj[0] - pos[0]) + abs(adj[1] - pos[1])
                    f_score = self.cell_risk_cost.get(adj, 0) * 4 + dist
                    heapq.heappush(candidates, (f_score, adj))

        if candidates:
            _, target = heapq.heappop(candidates)
            allowed = self.visited | {target}
            plan, _, expanded = find_action_plan(
                pos, facing, [target], allowed, algorithm="astar"
            )
            self.nodes_expanded += expanded
            if plan:
                return plan[0], f"A* moving toward lowest-cost frontier {target}."

        if pos == (0, 0):
            return Action.CLIMB, "No frontier cells remaining; climbing out."
        plan, _, expanded = find_action_plan(
            pos, facing, [(0, 0)], self.visited, algorithm="astar"
        )
        self.nodes_expanded += expanded
        return (plan[0], "A* retreating to exit.") if plan else (Action.TURN_LEFT, "Reorienting.")

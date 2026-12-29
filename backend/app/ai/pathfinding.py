"""Orientation-aware pathfinding algorithms (A*, BFS, DFS, GBFS) over safe/allowed cells."""

from collections import deque
import heapq
from typing import Iterable, Optional

from app.engine.models import Action, Direction


def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _min_heuristic(pos: tuple[int, int], targets: set[tuple[int, int]]) -> int:
    if not targets:
        return 0
    return min(_manhattan(pos, t) for t in targets)


def _neighbors(
    pos: tuple[int, int],
    facing: Direction,
    allowed_cells: set[tuple[int, int]],
) -> list[tuple[Action, tuple[int, int], Direction]]:
    """Generate valid (action, next_pos, next_facing) transitions."""
    transitions: list[tuple[Action, tuple[int, int], Direction]] = []
    dx, dy = facing.delta()
    fwd = (pos[0] + dx, pos[1] + dy)
    if fwd in allowed_cells:
        transitions.append((Action.MOVE_FORWARD, fwd, facing))
    transitions.append((Action.TURN_LEFT, pos, facing.turn_left()))
    transitions.append((Action.TURN_RIGHT, pos, facing.turn_right()))
    return transitions


def turn_actions_to_face(current: Direction, target: Direction) -> list[Action]:
    """Return minimum turn actions to rotate from current direction to target."""
    if current == target:
        return []
    if current.turn_left() == target:
        return [Action.TURN_LEFT]
    if current.turn_right() == target:
        return [Action.TURN_RIGHT]
    return [Action.TURN_LEFT, Action.TURN_LEFT]


def direction_between(src: tuple[int, int], dst: tuple[int, int]) -> Optional[Direction]:
    """Return cardinal Direction from src to dst if aligned on same row or column."""
    dx = dst[0] - src[0]
    dy = dst[1] - src[1]
    if dx == 0 and dy > 0:
        return Direction.NORTH
    if dx == 0 and dy < 0:
        return Direction.SOUTH
    if dy == 0 and dx > 0:
        return Direction.EAST
    if dy == 0 and dx < 0:
        return Direction.WEST
    return None


def find_action_plan(
    start_pos: tuple[int, int],
    start_facing: Direction,
    targets: Iterable[tuple[int, int]],
    allowed_cells: set[tuple[int, int]],
    algorithm: str = "astar",
) -> tuple[list[Action], Optional[tuple[int, int]], int]:
    """Find an action sequence from (start_pos, start_facing) to any cell in targets.

    Returns (actions, reached_target, nodes_expanded).
    """
    target_set = set(targets)
    if not target_set:
        return [], None, 0
    if start_pos in target_set:
        return [], start_pos, 1

    start_state = (start_pos, start_facing)
    nodes_expanded = 0

    if algorithm == "bfs":
        queue = deque([(start_state, [])])
        visited = {start_state}
        while queue:
            (pos, facing), path = queue.popleft()
            nodes_expanded += 1
            if pos in target_set:
                return path, pos, nodes_expanded
            for act, npos, nface in _neighbors(pos, facing, allowed_cells):
                nstate = (npos, nface)
                if nstate not in visited:
                    visited.add(nstate)
                    queue.append((nstate, path + [act]))
        return [], None, nodes_expanded

    if algorithm == "dfs":
        stack = [(start_state, [])]
        visited = {start_state}
        while stack:
            (pos, facing), path = stack.pop()
            nodes_expanded += 1
            if pos in target_set:
                return path, pos, nodes_expanded
            for act, npos, nface in _neighbors(pos, facing, allowed_cells):
                nstate = (npos, nface)
                if nstate not in visited:
                    visited.add(nstate)
                    stack.append((nstate, path + [act]))
        return [], None, nodes_expanded

    # A* or Greedy Best-First Search (GBFS)
    counter = 0
    h0 = _min_heuristic(start_pos, target_set)
    pq: list[tuple[int, int, int, tuple[tuple[int, int], Direction], list[Action]]] = [
        (h0, 0, counter, start_state, [])
    ]
    best_g: dict[tuple[tuple[int, int], Direction], int] = {start_state: 0}
    closed: set[tuple[tuple[int, int], Direction]] = set()

    while pq:
        _, g, _, (pos, facing), path = heapq.heappop(pq)
        state = (pos, facing)
        if state in closed:
            continue
        closed.add(state)
        nodes_expanded += 1

        if pos in target_set:
            return path, pos, nodes_expanded

        for act, npos, nface in _neighbors(pos, facing, allowed_cells):
            nstate = (npos, nface)
            if nstate in closed:
                continue
            ng = g + 1
            if algorithm == "gbfs" or ng < best_g.get(nstate, 10**9):
                best_g[nstate] = ng
                nh = _min_heuristic(npos, target_set)
                nf = nh if algorithm == "gbfs" else ng + nh
                counter += 1
                heapq.heappush(pq, (nf, ng, counter, nstate, path + [act]))

    return [], None, nodes_expanded


def shortest_path_cells(
    start_pos: tuple[int, int],
    target: tuple[int, int],
    allowed_cells: set[tuple[int, int]],
) -> list[tuple[int, int]]:
    """Return shortest cell-to-cell path over allowed_cells using BFS."""
    if start_pos == target:
        return [start_pos]
    queue = deque([(start_pos, [start_pos])])
    visited = {start_pos}
    while queue:
        cx, cy = queue[0][0]
        pos, path = queue.popleft()
        if pos == target:
            return path
        for nx, ny in [(cx, cy + 1), (cx + 1, cy), (cx, cy - 1), (cx - 1, cy)]:
            nxt = (nx, ny)
            if nxt in allowed_cells and nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [nxt]))
    return []

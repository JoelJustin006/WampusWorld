"""Propositional Knowledge Base and uncertainty map for Wumpus World."""

from typing import Optional


class KnowledgeBase:
    """Stores propositional facts, clauses, and hazard probabilities for the agent."""

    def __init__(self, grid_size: int) -> None:
        self.grid_size = grid_size
        self.visited: set[tuple[int, int]] = set()
        self.no_pit: set[tuple[int, int]] = set()
        self.no_wumpus: set[tuple[int, int]] = set()
        self.confirmed_pits: set[tuple[int, int]] = set()
        self.confirmed_wumpus: Optional[tuple[int, int]] = None
        self.wumpus_dead: bool = False
        self.gold_location: Optional[tuple[int, int]] = None

        # Active disjunctive clauses: source_cell -> set of candidate hazard cells
        self.breeze_clauses: dict[tuple[int, int], set[tuple[int, int]]] = {}
        self.stench_clauses: dict[tuple[int, int], set[tuple[int, int]]] = {}

        # Per-cell uncertainty estimates in [0.0, 1.0]
        self.pit_probabilities: dict[tuple[int, int], float] = {}
        self.wumpus_probabilities: dict[tuple[int, int], float] = {}

    def in_bounds(self, cell: tuple[int, int]) -> bool:
        x, y = cell
        return 0 <= x < self.grid_size and 0 <= y < self.grid_size

    def adjacent_cells(self, cell: tuple[int, int]) -> list[tuple[int, int]]:
        x, y = cell
        candidates = [(x, y + 1), (x + 1, y), (x, y - 1), (x - 1, y)]
        return [c for c in candidates if self.in_bounds(c)]

    def is_safe(self, cell: tuple[int, int]) -> bool:
        """A cell is proven safe iff it has no pit and (Wumpus is dead or no Wumpus)."""
        if cell in self.confirmed_pits:
            return False
        if self.confirmed_wumpus == cell and not self.wumpus_dead:
            return False
        pit_safe = cell in self.no_pit
        wumpus_safe = self.wumpus_dead or (cell in self.no_wumpus)
        return pit_safe and wumpus_safe

    def safe_cells(self) -> set[tuple[int, int]]:
        """Return all cells currently proven safe."""
        return {
            (x, y)
            for x in range(self.grid_size)
            for y in range(self.grid_size)
            if self.is_safe((x, y))
        }

    def unvisited_safe_cells(self) -> set[tuple[int, int]]:
        """Return proven safe cells that have not yet been visited."""
        return self.safe_cells() - self.visited

    def possible_pits(self) -> set[tuple[int, int]]:
        """Return cells that appear in unresolved breeze clauses and are not confirmed."""
        cells: set[tuple[int, int]] = set()
        for candidates in self.breeze_clauses.values():
            cells.update(candidates)
        return cells - self.confirmed_pits - self.no_pit

    def possible_wumpus(self) -> set[tuple[int, int]]:
        """Return cells that appear in unresolved stench clauses."""
        if self.wumpus_dead or self.confirmed_wumpus is not None:
            return set()
        cells: set[tuple[int, int]] = set()
        for candidates in self.stench_clauses.values():
            cells.update(candidates)
        return cells - self.no_wumpus

    def classify_cell(self, cell: tuple[int, int]) -> str:
        """Classify a cell for the AI Knowledge Explorer visualization."""
        if cell in self.visited:
            return "visited_safe"
        if self.is_safe(cell):
            return "unvisited_safe"
        if cell in self.confirmed_pits:
            return "confirmed_pit"
        if self.confirmed_wumpus == cell and not self.wumpus_dead:
            return "confirmed_wumpus"
        if cell in self.possible_pits() or cell in self.possible_wumpus():
            return "possible_hazard"
        return "unknown"

    def to_dict(self) -> dict:
        """Serialize knowledge state for API inspection and Knowledge Explorer."""
        grid_states = {}
        for x in range(self.grid_size):
            for y in range(self.grid_size):
                cell = (x, y)
                key = f"{x},{y}"
                grid_states[key] = {
                    "status": self.classify_cell(cell),
                    "pit_prob": round(self.pit_probabilities.get(cell, 0.15), 3),
                    "wumpus_prob": round(self.wumpus_probabilities.get(cell, 0.05), 3),
                }

        return {
            "grid_size": self.grid_size,
            "visited": sorted([list(c) for c in self.visited]),
            "safe_cells": sorted([list(c) for c in self.safe_cells()]),
            "unvisited_safe_cells": sorted([list(c) for c in self.unvisited_safe_cells()]),
            "confirmed_pits": sorted([list(c) for c in self.confirmed_pits]),
            "confirmed_wumpus": list(self.confirmed_wumpus)
            if (self.confirmed_wumpus and not self.wumpus_dead)
            else None,
            "possible_pits": sorted([list(c) for c in self.possible_pits()]),
            "possible_wumpus": sorted([list(c) for c in self.possible_wumpus()]),
            "wumpus_dead": self.wumpus_dead,
            "gold_location": list(self.gold_location) if self.gold_location else None,
            "breeze_clauses": {
                f"{k[0]},{k[1]}": sorted([list(c) for c in v])
                for k, v in self.breeze_clauses.items()
                if v
            },
            "stench_clauses": {
                f"{k[0]},{k[1]}": sorted([list(c) for c in v])
                for k, v in self.stench_clauses.items()
                if v
            },
            "cell_states": grid_states,
        }

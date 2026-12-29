"""Probabilistic hazard reasoning and risk-aware exploration using NumPy."""

import numpy as np
from app.ai.knowledge_base import KnowledgeBase


class ProbabilisticHazardReasoner:
    """Computes NumPy-based hazard probability grids from partial observations."""

    @staticmethod
    def compute_risk_matrix(kb: KnowledgeBase) -> np.ndarray:
        """Return an (N, N) float64 matrix of combined hazard probabilities."""
        n = kb.grid_size
        matrix = np.zeros((n, n), dtype=np.float64)

        for x in range(n):
            for y in range(n):
                cell = (x, y)
                if kb.is_safe(cell):
                    matrix[x, y] = 0.0
                elif cell in kb.confirmed_pits or (
                    kb.confirmed_wumpus == cell and not kb.wumpus_dead
                ):
                    matrix[x, y] = 1.0
                else:
                    p_pit = kb.pit_probabilities.get(cell, 0.15)
                    p_wumpus = kb.wumpus_probabilities.get(cell, 0.05)
                    matrix[x, y] = min(1.0, 1.0 - (1.0 - p_pit) * (1.0 - p_wumpus))
        return matrix

    @staticmethod
    def select_risk_aware_target(
        kb: KnowledgeBase,
        risk_threshold: float = 0.55,
    ) -> tuple[tuple[int, int] | None, float]:
        """Select lowest-risk unvisited frontier cell below `risk_threshold`."""
        risk_matrix = ProbabilisticHazardReasoner.compute_risk_matrix(kb)
        safe = kb.safe_cells()
        candidates: list[tuple[float, tuple[int, int]]] = []

        for s in safe:
            for adj in kb.adjacent_cells(s):
                if adj not in kb.visited:
                    risk = float(risk_matrix[adj[0], adj[1]])
                    if risk <= risk_threshold:
                        candidates.append((risk, adj))

        if not candidates:
            return None, 1.0
        candidates.sort(key=lambda item: (item[0], item[1]))
        best_risk, best_cell = candidates[0]
        return best_cell, best_risk

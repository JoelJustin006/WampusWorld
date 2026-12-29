"""Propositional logic inference engine and probability estimator."""

from dataclasses import dataclass, field
from app.ai.knowledge_base import KnowledgeBase
from app.ai.perception import AgentPerceptSnapshot


@dataclass
class InferenceReport:
    """Structured record of knowledge updates and logical deductions."""

    kb_updates: list[str] = field(default_factory=list)
    conclusions: list[str] = field(default_factory=list)
    explanations: list[str] = field(default_factory=list)
    newly_safe: list[tuple[int, int]] = field(default_factory=list)
    newly_confirmed_pits: list[tuple[int, int]] = field(default_factory=list)
    newly_confirmed_wumpus: list[tuple[int, int]] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "kb_updates": self.kb_updates,
            "conclusions": self.conclusions,
            "explanations": self.explanations,
            "newly_safe": [list(c) for c in self.newly_safe],
            "newly_confirmed_pits": [list(c) for c in self.newly_confirmed_pits],
            "newly_confirmed_wumpus": [list(c) for c in self.newly_confirmed_wumpus],
        }


class InferenceEngine:
    """Applies propositional resolution, unit propagation, and uncertainty estimation."""

    @staticmethod
    def update_and_infer(
        kb: KnowledgeBase,
        snapshot: AgentPerceptSnapshot,
    ) -> InferenceReport:
        report = InferenceReport()
        pos = snapshot.position
        adj = kb.adjacent_cells(pos)
        prev_safe = kb.safe_cells()

        # 1. Assert current cell is visited and hazard-free
        if pos not in kb.visited:
            kb.visited.add(pos)
            kb.no_pit.add(pos)
            kb.no_wumpus.add(pos)
            report.kb_updates.append(f"Visited {pos}; asserted ~P{pos} and ~W{pos}.")

        # 2. Handle Scream (Wumpus killed)
        if snapshot.scream and not kb.wumpus_dead:
            kb.wumpus_dead = True
            kb.confirmed_wumpus = None
            kb.stench_clauses.clear()
            for x in range(kb.grid_size):
                for y in range(kb.grid_size):
                    kb.no_wumpus.add((x, y))
            report.kb_updates.append("Scream perceived: Wumpus is dead.")
            report.conclusions.append("All cells are now free of Wumpus.")
            report.explanations.append(
                "A scream was heard, proving the Wumpus has been killed. "
                "Therefore, no cell can contain a live Wumpus."
            )

        # 3. Handle Glitter (Gold detected)
        if snapshot.glitter and kb.gold_location != pos:
            kb.gold_location = pos
            report.kb_updates.append(f"Glitter perceived at {pos}; gold located.")
            report.explanations.append(
                f"Glitter is present at {pos}. Therefore, the gold is in this cell."
            )

        # 4. Pit rules (Breeze / No Breeze)
        if not snapshot.breeze:
            newly_cleared = [c for c in adj if c not in kb.no_pit]
            for c in newly_cleared:
                kb.no_pit.add(c)
            if newly_cleared:
                cells_str = ", ".join(str(c) for c in newly_cleared)
                report.kb_updates.append(f"No breeze at {pos}: asserted ~P for {cells_str}.")
                report.explanations.append(
                    f"The current cell {pos} has no breeze. Therefore, adjacent cells "
                    f"({cells_str}) cannot contain pits according to the current knowledge."
                )
        else:
            candidates = {c for c in adj if c not in kb.no_pit}
            if candidates and pos not in kb.breeze_clauses:
                kb.breeze_clauses[pos] = candidates
                report.kb_updates.append(
                    f"Breeze at {pos}: added clause P in {sorted(candidates)}."
                )
                report.explanations.append(
                    f"A breeze is felt at {pos}. At least one adjacent cell among "
                    f"{sorted(candidates)} must contain a pit."
                )

        # 5. Wumpus rules (Stench / No Stench)
        if not kb.wumpus_dead:
            if not snapshot.stench:
                newly_cleared = [c for c in adj if c not in kb.no_wumpus]
                for c in newly_cleared:
                    kb.no_wumpus.add(c)
                if newly_cleared:
                    cells_str = ", ".join(str(c) for c in newly_cleared)
                    report.kb_updates.append(
                        f"No stench at {pos}: asserted ~W for {cells_str}."
                    )
                    report.explanations.append(
                        f"The current cell {pos} has no stench. Therefore, adjacent cells "
                        f"({cells_str}) cannot contain the Wumpus."
                    )
            else:
                candidates = {c for c in adj if c not in kb.no_wumpus}
                if candidates and pos not in kb.stench_clauses:
                    kb.stench_clauses[pos] = candidates
                    report.kb_updates.append(
                        f"Stench at {pos}: added clause W in {sorted(candidates)}."
                    )
                    report.explanations.append(
                        f"A stench is detected at {pos}. The Wumpus may be in "
                        f"{sorted(candidates)}."
                    )

        # 6. Fixed-point Propositional Resolution / Unit Propagation
        InferenceEngine._propagate_constraints(kb, report)

        # 7. Track newly proven safe cells
        current_safe = kb.safe_cells()
        newly_safe = sorted(current_safe - prev_safe)
        if newly_safe:
            report.newly_safe = newly_safe
            report.conclusions.append(f"Proven safe cells: {newly_safe}")

        # 8. Update pit & wumpus probability estimates
        InferenceEngine._update_probabilities(kb)

        return report

    @staticmethod
    def _propagate_constraints(kb: KnowledgeBase, report: InferenceReport) -> None:
        changed = True
        while changed:
            changed = False

            # Prune ~P cells from breeze clauses
            for src in list(kb.breeze_clauses.keys()):
                clause = kb.breeze_clauses[src]
                # If a confirmed pit is already in the original neighborhood, clause is satisfied
                if any(c in kb.confirmed_pits for c in clause):
                    kb.breeze_clauses[src] = set()
                    changed = True
                    continue
                pruned = {c for c in clause if c not in kb.no_pit}
                if len(pruned) != len(clause):
                    kb.breeze_clauses[src] = pruned
                    changed = True
                if len(pruned) == 1:
                    pit_cell = next(iter(pruned))
                    if pit_cell not in kb.confirmed_pits:
                        kb.confirmed_pits.add(pit_cell)
                        kb.breeze_clauses[src] = set()
                        report.newly_confirmed_pits.append(pit_cell)
                        report.conclusions.append(f"Confirmed Pit at {pit_cell}.")
                        report.explanations.append(
                            f"All other neighbors of breeze cell {src} are pit-free; "
                            f"therefore {pit_cell} is deduced to contain a pit."
                        )
                        changed = True

            # Prune ~W cells from stench clauses & intersect for unique Wumpus
            if not kb.wumpus_dead and kb.confirmed_wumpus is None:
                active_stench_sets = []
                for src in list(kb.stench_clauses.keys()):
                    clause = kb.stench_clauses[src]
                    pruned = {c for c in clause if c not in kb.no_wumpus}
                    if len(pruned) != len(clause):
                        kb.stench_clauses[src] = pruned
                        changed = True
                    if pruned:
                        active_stench_sets.append(pruned)

                if active_stench_sets:
                    intersection = set.intersection(*active_stench_sets)
                    if len(intersection) == 1:
                        wumpus_cell = next(iter(intersection))
                        kb.confirmed_wumpus = wumpus_cell
                        report.newly_confirmed_wumpus.append(wumpus_cell)
                        report.conclusions.append(f"Confirmed Wumpus at {wumpus_cell}.")
                        report.explanations.append(
                            f"Intersecting stench evidence isolates the Wumpus uniquely at {wumpus_cell}."
                        )
                        for x in range(kb.grid_size):
                            for y in range(kb.grid_size):
                                c = (x, y)
                                if c != wumpus_cell:
                                    kb.no_wumpus.add(c)
                        kb.stench_clauses.clear()
                        changed = True

    @staticmethod
    def _update_probabilities(kb: KnowledgeBase) -> None:
        """Compute per-cell pit and Wumpus probabilities without treating uncertainty as certainty."""
        for x in range(kb.grid_size):
            for y in range(kb.grid_size):
                cell = (x, y)
                # Pit probability
                if cell in kb.confirmed_pits:
                    kb.pit_probabilities[cell] = 1.0
                elif cell in kb.no_pit:
                    kb.pit_probabilities[cell] = 0.0
                else:
                    probs = [
                        1.0 / len(clause)
                        for clause in kb.breeze_clauses.values()
                        if cell in clause and len(clause) > 0
                    ]
                    if probs:
                        # Noisy-OR combination of independent breeze clauses
                        no_pit_prod = 1.0
                        for p in probs:
                            no_pit_prod *= (1.0 - p)
                        kb.pit_probabilities[cell] = min(0.95, 1.0 - no_pit_prod)
                    else:
                        kb.pit_probabilities[cell] = 0.15

                # Wumpus probability
                if kb.wumpus_dead or cell in kb.no_wumpus:
                    kb.wumpus_probabilities[cell] = 0.0
                elif kb.confirmed_wumpus == cell:
                    kb.wumpus_probabilities[cell] = 1.0
                else:
                    active = [c for c in kb.stench_clauses.values() if c]
                    if active:
                        intersection = set.intersection(*active)
                        if cell in intersection:
                            kb.wumpus_probabilities[cell] = 1.0 / len(intersection)
                        else:
                            kb.wumpus_probabilities[cell] = 0.0
                    else:
                        kb.wumpus_probabilities[cell] = 0.05

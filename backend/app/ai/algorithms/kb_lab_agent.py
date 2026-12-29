"""Knowledge-Based Agent wrapper conforming to the Algorithm Laboratory interface."""

from app.ai.algorithms.base import BaseDungeonAgent
from app.ai.kb_agent import KnowledgeBasedAgent
from app.engine.models import Action


class KBLabAgent(BaseDungeonAgent):
    """Propositional Logic + Inference + A* Pathfinding Agent."""

    algorithm_id = "kb_agent"
    label = "Knowledge-Based Agent"

    def __init__(self, grid_size: int) -> None:
        super().__init__(grid_size)
        self.agent = KnowledgeBasedAgent(grid_size=grid_size, path_algorithm="astar")

    def select_action(self, observation: dict) -> tuple[Action, str]:
        action, record = self.agent.decide_next_action(observation)
        self.nodes_expanded = self.agent.total_nodes_expanded
        return action, record.explanation

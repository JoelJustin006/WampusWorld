"""Algorithm Laboratory registry mapping algorithm IDs to agent classes."""

from app.ai.algorithms.bfs_agent import BFSAgent
from app.ai.algorithms.dfs_agent import DFSAgent
from app.ai.algorithms.astar_agent import AStarAgent
from app.ai.algorithms.gbfs_agent import GBFSAgent
from app.ai.algorithms.kb_lab_agent import KBLabAgent

ALGORITHM_REGISTRY = {
    "bfs": BFSAgent,
    "dfs": DFSAgent,
    "astar": AStarAgent,
    "gbfs": GBFSAgent,
    "kb_agent": KBLabAgent,
}


def get_algorithm_metadata() -> list[dict]:
    return [
        {
            "id": cls.algorithm_id,
            "label": cls.label,
            "uses_logic": cls.algorithm_id == "kb_agent",
        }
        for cls in ALGORITHM_REGISTRY.values()
    ]

"""Independent Tabular Q-Learning Agent for Wumpus World (NumPy-powered)."""

from dataclasses import dataclass
import time
from typing import Optional
import numpy as np

from app.ai.kb_agent import KnowledgeBasedAgent
from app.engine.cave_generator import CaveGenerator
from app.engine.game_engine import WumpusGameEngine
from app.engine.models import Action, Direction, GameStatus, RulesConfig

ACTION_LIST = [
    Action.MOVE_FORWARD,
    Action.TURN_LEFT,
    Action.TURN_RIGHT,
    Action.GRAB,
    Action.SHOOT,
    Action.CLIMB,
]


@dataclass(frozen=True)
class RewardConfig:
    """Configurable reward and penalty shaping for Q-learning."""

    step_penalty: float = -1.0
    bump_penalty: float = -5.0
    revisit_penalty: float = -2.0
    new_cell_reward: float = 3.0
    grab_gold_reward: float = 120.0
    kill_wumpus_reward: float = 30.0
    escape_win_reward: float = 500.0
    death_penalty: float = -500.0


class QLearningAgent:
    """Reinforcement Learning agent operating strictly on observable percepts."""

    def __init__(
        self,
        alpha: float = 0.15,
        gamma: float = 0.95,
        epsilon: float = 1.0,
        epsilon_min: float = 0.05,
        epsilon_decay: float = 0.98,
        reward_config: Optional[RewardConfig] = None,
        seed: int = 42,
    ) -> None:
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rewards = reward_config or RewardConfig()
        self.rng = np.random.default_rng(seed)
        self.q_table: dict[tuple, np.ndarray] = {}

    def _get_q_values(self, state: tuple) -> np.ndarray:
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(ACTION_LIST), dtype=np.float64)
        return self.q_table[state]

    @staticmethod
    def encode_state(observation: dict, visited_set: set[tuple[int, int]]) -> tuple:
        """Encode strictly observable features (zero hidden cave leakage)."""
        pos = tuple(observation["position"])
        facing = Direction(observation["facing"])
        dx, dy = facing.delta()
        fwd_pos = (pos[0] + dx, pos[1] + dy)
        percept = observation["percept"]

        return (
            int(bool(percept.get("breeze"))),
            int(bool(percept.get("stench"))),
            int(bool(percept.get("glitter"))),
            int(bool(percept.get("bump"))),
            int(bool(observation.get("has_gold"))),
            int(bool(observation.get("wumpus_killed"))),
            int(pos == (0, 0)),
            int(fwd_pos in visited_set),
            list(Direction).index(facing),
        )

    def select_action(self, state: tuple, explore: bool = True) -> int:
        """Epsilon-greedy action selection."""
        if explore and self.rng.random() < self.epsilon:
            return int(self.rng.integers(0, len(ACTION_LIST)))
        q_vals = self._get_q_values(state)
        max_q = np.max(q_vals)
        best_indices = np.flatnonzero(np.isclose(q_vals, max_q))
        return int(self.rng.choice(best_indices))

    def _compute_shaping_reward(
        self,
        prev_obs: dict,
        step_res,
        visited_before: set[tuple[int, int]],
    ) -> float:
        reward = self.rewards.step_penalty
        if step_res.percept.bump:
            reward += self.rewards.bump_penalty
        if step_res.percept.scream:
            reward += self.rewards.kill_wumpus_reward
        if not prev_obs["has_gold"] and step_res.gold_collected:
            reward += self.rewards.grab_gold_reward
        if step_res.action == Action.MOVE_FORWARD and not step_res.percept.bump:
            if step_res.position in visited_before:
                reward += self.rewards.revisit_penalty
            else:
                reward += self.rewards.new_cell_reward
        if step_res.status == GameStatus.WON:
            reward += self.rewards.escape_win_reward
        elif step_res.status == GameStatus.LOST and step_res.outcome_reason in (
            "pit_death",
            "wumpus_death",
        ):
            reward += self.rewards.death_penalty
        return reward

    def train(
        self,
        num_episodes: int = 80,
        grid_size: int = 4,
        difficulty: str = "normal",
        base_seed: int = 100,
        max_steps: int = 80,
    ) -> list[dict]:
        """Train across `num_episodes` and return learning curve metrics."""
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
        generator = CaveGenerator(rules)
        history: list[dict] = []

        for ep in range(1, num_episodes + 1):
            cave = generator.generate(seed=base_seed + (ep % 20))
            engine = WumpusGameEngine(actual_map=cave, rules=rules)
            visited: set[tuple[int, int]] = {tuple(engine.explorer_pos)}
            total_reward = 0.0

            for _ in range(max_steps):
                if engine.status != GameStatus.IN_PROGRESS:
                    break
                obs = engine.get_agent_observation()
                state = self.encode_state(obs, visited)
                action_idx = self.select_action(state, explore=True)
                action = ACTION_LIST[action_idx]

                visited_snapshot = set(visited)
                step_res = engine.step(action)
                visited.add(step_res.position)

                reward = self._compute_shaping_reward(obs, step_res, visited_snapshot)
                total_reward += reward

                next_obs = engine.get_agent_observation()
                next_state = self.encode_state(next_obs, visited)

                q_curr = self._get_q_values(state)
                if engine.status != GameStatus.IN_PROGRESS:
                    target = reward
                else:
                    target = reward + self.gamma * float(
                        np.max(self._get_q_values(next_state))
                    )
                q_curr[action_idx] += self.alpha * (target - q_curr[action_idx])

            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
            history.append(
                {
                    "episode": ep,
                    "total_reward": round(total_reward, 2),
                    "score": engine.score,
                    "won": int(engine.status == GameStatus.WON),
                    "gold_collected": int(engine.has_gold),
                    "moves": engine.moves_count,
                    "epsilon": round(self.epsilon, 4),
                }
            )

        # Compute 10-episode moving average using NumPy
        rewards_arr = np.array([h["total_reward"] for h in history], dtype=np.float64)
        wins_arr = np.array([h["won"] for h in history], dtype=np.float64)
        window = min(10, len(history))
        for idx, item in enumerate(history):
            start = max(0, idx - window + 1)
            item["reward_ma"] = round(float(np.mean(rewards_arr[start : idx + 1])), 2)
            item["win_rate_ma"] = round(
                float(np.mean(wins_arr[start : idx + 1])) * 100.0, 1
            )

        return history

    def evaluate_episode(
        self, engine: WumpusGameEngine, max_steps: int = 80
    ) -> dict:
        """Run a single greedy evaluation episode (epsilon=0) without updating Q-table."""
        t0 = time.perf_counter()
        visited: set[tuple[int, int]] = {tuple(engine.explorer_pos)}
        for _ in range(max_steps):
            if engine.status != GameStatus.IN_PROGRESS:
                break
            obs = engine.get_agent_observation()
            state = self.encode_state(obs, visited)
            action_idx = self.select_action(state, explore=False)
            step_res = engine.step(ACTION_LIST[action_idx])
            visited.add(step_res.position)

        return {
            "won": engine.status == GameStatus.WON,
            "gold_collected": engine.has_gold,
            "score": engine.score,
            "moves": engine.moves_count,
            "time_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        }

    @staticmethod
    def compare_with_kb_agent(
        rl_agent: "QLearningAgent",
        eval_seeds: list[int],
        grid_size: int = 4,
        difficulty: str = "normal",
    ) -> list[dict]:
        """Compare trained Q-learning agent against KnowledgeBasedAgent on identical seeds."""
        rules = RulesConfig(grid_size=grid_size, difficulty=difficulty)
        generator = CaveGenerator(rules)

        rl_runs = []
        kb_runs = []

        for seed in eval_seeds:
            cave = generator.generate(seed=seed)

            rl_engine = WumpusGameEngine(actual_map=cave, rules=rules)
            rl_runs.append(rl_agent.evaluate_episode(rl_engine))

            kb_engine = WumpusGameEngine(actual_map=cave, rules=rules)
            t0 = time.perf_counter()
            kb_agent = KnowledgeBasedAgent(grid_size=grid_size)
            kb_agent.run_episode(kb_engine, max_steps=100)
            kb_runs.append(
                {
                    "won": kb_engine.status == GameStatus.WON,
                    "gold_collected": kb_engine.has_gold,
                    "score": kb_engine.score,
                    "moves": kb_engine.moves_count,
                    "time_ms": round((time.perf_counter() - t0) * 1000.0, 3),
                }
            )

        def summarize(label: str, alg_id: str, runs: list[dict]) -> dict:
            n = len(runs)
            return {
                "algorithm": alg_id,
                "label": label,
                "trials": n,
                "win_rate": round(sum(1 for r in runs if r["won"]) / n * 100.0, 1),
                "gold_rate": round(
                    sum(1 for r in runs if r["gold_collected"]) / n * 100.0, 1
                ),
                "avg_score": round(float(np.mean([r["score"] for r in runs])), 1),
                "avg_moves": round(float(np.mean([r["moves"] for r in runs])), 2),
                "avg_time_ms": round(float(np.mean([r["time_ms"] for r in runs])), 3),
            }

        return [
            summarize("Knowledge-Based Agent", "kb_agent", kb_runs),
            summarize("Q-Learning Agent (RL)", "q_learning", rl_runs),
        ]

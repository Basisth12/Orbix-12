"""agents/marl_trainer.py

Simple MARL trainer scaffold. This coordinates training of multiple agents
in a lightweight, modular way. It's a scaffold intended for small experiments
— not a production MARL framework.
"""
import os
import json
from typing import Dict, List

from utils.simple_logger import SimpleLogger


class MARLTrainer:
    def __init__(self, agents: Dict[str, object], zones: dict, graph=None, log_dir="logs"):
        self.agents = agents
        self.zones = zones
        self.graph = graph
        os.makedirs(log_dir, exist_ok=True)
        self.logger = SimpleLogger(log_dir)

    def train(self, episodes: int = 100, per_agent_steps: int = 1):
        """Train each agent in a round-robin fashion if they expose `train()`.

        This is a simple orchestrator: for each episode we call each agent's
        `.train(episodes=..., ...)` or attempt a one-step interaction and log
        rewards/actions when available.
        """
        history = []
        for ep in range(episodes):
            ep_record = {"episode": ep, "agents": {}}
            for name, agent in self.agents.items():
                agent_record = {}
                # If the agent has a `train` method, call it with small budget
                if hasattr(agent, "train"):
                    try:
                        # Many agents accept episodes, risk_reduction, etc.
                        result = agent.train(episodes=per_agent_steps)
                        agent_record["train_result"] = str(result)
                    except TypeError:
                        try:
                            agent.train()
                            agent_record["train_result"] = "trained"
                        except Exception as e:
                            agent_record["error"] = str(e)
                # If the agent exposes q-values or last_action, capture them
                if hasattr(agent, "q"):
                    agent_record["q"] = getattr(agent, "q")
                if hasattr(agent, "last_action"):
                    agent_record["last_action"] = getattr(agent, "last_action")

                ep_record["agents"][name] = agent_record

            history.append(ep_record)
            self.logger.log("marl_episode", ep_record)

        # Save summary
        self.logger.save_json("marl_history.json", history)
        return history

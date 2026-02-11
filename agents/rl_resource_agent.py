import os
import requests
import random
import copy
import os


class RLResourceAgent:
    """Simple tabular Q-learning prototype for choosing a zone to allocate resources.

    This is a single-agent prototype (not full MARL). The environment is simulated
    with one-step episodes where allocating resources to a zone reduces its risk
    by a fixed amount and reward is proportional to the reduction multiplied by
    population (proxy for lives saved).
    """

    def __init__(self, zones, alpha=0.1, gamma=0.9, epsilon=0.2):
        self.zone_names = list(zones.keys())
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.base_zones = copy.deepcopy(zones)
        self.q = {z: 0.0 for z in self.zone_names}

    def decide(self, zones=None, graph=None):
        # Optional: Fetch live resource data for enhanced decision making
        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        # (Mock data would be generated here if needed)
        # Accept optional parameters for compatibility with other agents
        return sorted(self.zone_names, key=lambda z: self.q[z], reverse=True)

    def _select_action(self):
        if random.random() < self.epsilon:
            return random.choice(self.zone_names)
        # greedy
        max_q = max(self.q.values())
        best = [z for z, v in self.q.items() if v == max_q]
        return random.choice(best)

    def train(self, episodes=500, risk_reduction=0.2, epsilon_decay=0.995):
        for ep in range(episodes):
            zones = copy.deepcopy(self.base_zones)
            action = self._select_action()

            old_risk = zones[action]["risk"]
            population = zones[action].get("population", 1)

            new_risk = max(0.0, old_risk - risk_reduction)
            reward = (old_risk - new_risk) * population

            max_q = max(self.q.values()) if self.q else 0.0
            self.q[action] += self.alpha * (reward + self.gamma * max_q - self.q[action])

            self.epsilon *= epsilon_decay

        return self.q

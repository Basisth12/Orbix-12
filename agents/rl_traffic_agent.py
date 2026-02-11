import os
import requests
import random
import copy
import os


class RLTrafficAgent:
    """Simple Q-learning prototype for traffic-focused actions.

    Mirrors the interface of `RLResourceAgent` so it can be used in MARL
    training scaffolds. Reward is based on reduction in `traffic_congestion`
    multiplied by population as a proxy for benefit.
    """

    def __init__(self, zones, alpha=0.1, gamma=0.9, epsilon=0.2):
        self.zone_names = list(zones.keys())
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.base_zones = copy.deepcopy(zones)
        self.q = {z: 0.0 for z in self.zone_names}

    def decide(self, zones=None, graph=None):
        # Optional: Fetch live traffic data for enhanced decision making
        api_key = os.getenv("HERE_API_KEY")
        # (Mock data would be generated here if needed)
        return sorted(self.zone_names, key=lambda z: self.q[z], reverse=True)

    def _select_action(self):
        if random.random() < self.epsilon:
            return random.choice(self.zone_names)
        max_q = max(self.q.values())
        best = [z for z, v in self.q.items() if v == max_q]
        return random.choice(best)

    def train(self, episodes=500, congestion_reduction=0.2, epsilon_decay=0.995):
        for ep in range(episodes):
            zones = copy.deepcopy(self.base_zones)
            action = self._select_action()

            old_cong = zones[action].get("traffic_congestion", 0.0)
            population = zones[action].get("population", 1)

            new_cong = max(0.0, old_cong - congestion_reduction)
            reward = (old_cong - new_cong) * population

            max_q = max(self.q.values()) if self.q else 0.0
            self.q[action] += self.alpha * (reward + self.gamma * max_q - self.q[action])

            self.epsilon *= epsilon_decay

        return self.q

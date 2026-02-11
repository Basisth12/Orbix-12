"""coordination/game_theoretic_negotiation.py

Simple game-theoretic-style negotiator using iterative best-response-like scoring.

This is an approximation: agents are assumed to have preference metrics over
zones. We iteratively update an aggregate score by letting each agent produce
a ranking biased by current aggregate scores, which approximates best-response
adjustments in a constrained combinatorial space.
"""
from typing import Dict, List, Tuple


def _agent_metric(agent_name: str, agent, zone: str, zones: Dict[str, dict]) -> float:
    z = zones[zone]
    if hasattr(agent, "q"):
        return float(agent.q.get(zone, 0.0))

    if "Resource" in agent_name:
        return z.get("risk", 0.0) * z.get("population", 1)
    if "Traffic" in agent_name:
        return 1.0 - z.get("traffic_congestion", 0.0)
    if "Healthcare" in agent_name:
        return float(z.get("hospital_capacity", 0.0))
    if "Environment" in agent_name:
        return float(z.get("risk", 0.0))

    # Fallback: use risk
    return float(z.get("risk", 0.0))


def negotiate_game_theoretic(agents: Dict[str, object], zones: Dict[str, dict], iterations: int = 5) -> Tuple[List[str], Dict[str, float]]:
    zone_names = list(zones.keys())
    # initialize aggregate scores from simple agent decisions
    aggregate = {z: 0.0 for z in zone_names}

    # seed with each agent's ranking contribution
    for name, agent in agents.items():
        try:
            ranking = agent.decide(zones)
        except Exception:
            ranking = list(zone_names)
        for rank, z in enumerate(ranking):
            aggregate[z] += (len(zone_names) - rank)

    # iterative adjustments
    for _ in range(iterations):
        for name, agent in agents.items():
            # build agent metric
            agent_scores = {z: _agent_metric(name, agent, z, zones) for z in zone_names}

            # bias agent's metric by current aggregate (encourages convergence)
            combined = {z: agent_scores[z] * (1.0 + aggregate[z]) for z in zone_names}

            # produce ranking and update aggregate by positional weights
            ranking = sorted(zone_names, key=lambda x: combined[x], reverse=True)
            for rank, z in enumerate(ranking):
                aggregate[z] += (len(zone_names) - rank) * 0.5

    final_plan = sorted(zone_names, key=lambda z: aggregate[z], reverse=True)
    return final_plan, aggregate

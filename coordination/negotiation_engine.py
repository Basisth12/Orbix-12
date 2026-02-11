# coordination/negotiation_engine.py

def negotiate(agent_decisions, zones):
    scores = {zone: 0 for zone in zones}

    for decision in agent_decisions:
        for rank, zone in enumerate(decision):
            scores[zone] += (len(zones) - rank)

    final_decision = sorted(scores, key=scores.get, reverse=True)
    return final_decision, scores

from data.disaster_data import zones
from agents.rl_resource_agent import RLResourceAgent


def main():
    agent = RLResourceAgent(zones)
    print("Training RLResourceAgent (this is a small prototype)...")
    agent.train(episodes=1000)
    print("Learned Q-values:")
    for z, v in agent.q.items():
        print(f"  {z}: {v:.2f}")
    print("Policy ranking:", agent.decide())


if __name__ == "__main__":
    main()

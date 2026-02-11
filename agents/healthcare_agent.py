# agents/healthcare_agent.py

import math
import time
import random


class HealthcareAgent:
    """
    Deterministic mock healthcare system.
    Designed for stable RL / MARL experimentation.
    """

    def __init__(self):
        # Fixed seed ensures reproducibility across runs
        random.seed(42)

    def _generate_mock_hospital_data(self, zones):
        """
        Generates smooth, time-evolving hospital load per zone.
        No external API required.
        """
        hospital_data = {}
        t = time.time() / 60  # slow variation over time

        for zone in zones.keys():
            base_capacity = zones[zone].get("hospital_capacity", 100)

            # Create smooth sinusoidal load variation per zone
            phase_shift = hash(zone) % 10
            load_ratio = 0.5 + 0.4 * math.sin(t + phase_shift)

            # Clamp between 0 and 1
            load_ratio = max(0.1, min(load_ratio, 0.95))

            occupied_beds = int(base_capacity * load_ratio)
            available_beds = base_capacity - occupied_beds

            hospital_data[zone] = {
                "capacity": base_capacity,
                "occupied_beds": occupied_beds,
                "available_beds": available_beds,
                "load_ratio": round(load_ratio, 3),
                "staff_count": int(50 + 30 * math.sin(t / 2 + phase_shift)),
            }

        return hospital_data

    def decide(self, zones, graph=None):
        """
        Rank zones based on healthcare urgency.
        Higher hospital load → higher urgency.
        """

        hospital_data = self._generate_mock_hospital_data(zones)

        def score_zone(zone):
            load = hospital_data[zone]["load_ratio"]

            # Healthcare stress score:
            # Higher load means higher urgency
            return load

        # Sort zones by descending stress
        ranked = sorted(
            zones.keys(),
            key=lambda z: score_zone(z),
            reverse=True
        )

        return ranked

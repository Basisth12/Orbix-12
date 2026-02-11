# agents/traffic_agent.py

import os
import random
import requests

class TrafficAgent:
    def __init__(self):
        self.congestion_cache = {}

    def _fetch_live_traffic(self, zones):
        """Fetch live traffic data from HERE API if possible, else fallback to mock."""
        api_key = os.getenv("HERE_API_KEY")
        data = {}
        # Placeholder: map zone names to coordinates (lat, lon)
        zone_coords = {
            "Zone A": (40.7128, -74.0060),  # Example: New York
            "Zone B": (34.0522, -118.2437), # Example: Los Angeles
            "Zone C": (41.8781, -87.6298),  # Example: Chicago
        }
        for zone in zones.keys():
            if api_key and api_key != "your_here_api_key_here" and zone in zone_coords:
                lat, lon = zone_coords[zone]
                try:
                    url = f"https://traffic.ls.hereapi.com/traffic/6.3/flow.json?apiKey={api_key}&prox={lat},{lon},1000"
                    resp = requests.get(url, timeout=5)
                    if resp.status_code == 200:
                        flow = resp.json()
                        # Parse the response for traffic data (simplified)
                        r = flow.get("RWS", [{}])[0].get("RW", [{}])[0].get("FIS", [{}])[0].get("FI", [{}])[0] if flow.get("RWS") else {}
                        cf = r.get("CF", [{}])[0] if r else {}
                        data[zone] = {
                            "congestion": 1.0 - cf.get("JF", 0.5) / 10.0,  # JF: Jam Factor (0-10, 10=worst)
                            "average_speed": cf.get("SU", 40.0),  # SU: Speed Uncapped
                            "incident_count": 0  # Not available in this endpoint
                        }
                    else:
                        data[zone] = {
                            "congestion": random.uniform(0.1, 0.9),
                            "average_speed": random.uniform(20, 80),
                            "incident_count": random.randint(0, 5)
                        }
                except Exception as e:
                    print(f"TrafficAgent API fetch failed for {zone}: {e}")
                    data[zone] = {
                        "congestion": random.uniform(0.1, 0.9),
                        "average_speed": random.uniform(20, 80),
                        "incident_count": random.randint(0, 5)
                    }
            else:
                data[zone] = {
                    "congestion": random.uniform(0.1, 0.9),
                    "average_speed": random.uniform(20, 80),
                    "incident_count": random.randint(0, 5)
                }
        return data
    
    def decide(self, zones, graph=None):
        # Fetch live traffic data (mocked)
        traffic_data = self._fetch_live_traffic(zones)
        """Decide ranking of zones using local traffic congestion and optional
        graph travel-time influence. Lower score is better (preferred).
        """
        def score_zone(z):
            # Use live traffic data if available, otherwise fallback to base
            base = traffic_data.get(z, {}).get("congestion", zones[z].get("traffic_congestion", 0.0))
            neighbor_tt = []
            if graph is not None:
                try:
                    import networkx as nx
                    if isinstance(graph, nx.Graph):
                        for nbr in graph.neighbors(z):
                            edge = graph.get_edge_data(z, nbr, {})
                            neighbor_tt.append(edge.get("travel_time", 0))
                    else:
                        # adjacency dict fallback
                        for nbr, attr in graph[z]["neighbors"].items():
                            neighbor_tt.append(attr.get("travel_time", 0))
                except Exception:
                    try:
                        for nbr, attr in graph[z]["neighbors"].items():
                            neighbor_tt.append(attr.get("travel_time", 0))
                    except Exception:
                        neighbor_tt = []

            avg_tt = sum(neighbor_tt) / len(neighbor_tt) if neighbor_tt else 0.0
            norm_tt = avg_tt / 30.0
            return base + norm_tt

        return sorted(zones.keys(), key=lambda z: score_zone(z))

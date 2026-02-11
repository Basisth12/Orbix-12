# agents/resource_agent.py

import os
import random
import requests

class ResourceAgent:
    def _fetch_live_resources(self, zones):
        """Fetch live resource data from OpenWeatherMap API (placeholder for real resource API)."""
        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        data = {}
        for zone in zones.keys():
            if api_key and api_key != "your_openweathermap_api_key_here":
                try:
                    url = f"https://api.openweathermap.org/data/2.5/weather?q={zone}&appid={api_key}&units=metric"
                    resp = requests.get(url, timeout=5)
                    if resp.status_code == 200:
                        w = resp.json()
                        # Use temperature as a proxy for available resources (for demo)
                        temp = w.get("main", {}).get("temp", 20.0)
                        humidity = w.get("main", {}).get("humidity", 50)
                        data[zone] = {
                            "available_resources": max(0.3, min(1.0, (40-temp)/40)),
                            "allocation_efficiency": max(0.5, min(1.0, humidity/100))
                        }
                    else:
                        data[zone] = {
                            "available_resources": random.uniform(0.3, 1.0),
                            "allocation_efficiency": random.uniform(0.5, 1.0)
                        }
                except Exception as e:
                    print(f"ResourceAgent API fetch failed for {zone}: {e}")
                    data[zone] = {
                        "available_resources": random.uniform(0.3, 1.0),
                        "allocation_efficiency": random.uniform(0.5, 1.0)
                    }
            else:
                data[zone] = {
                    "available_resources": random.uniform(0.3, 1.0),
                    "allocation_efficiency": random.uniform(0.5, 1.0)
                }
        return data
    
    def decide(self, zones):
        # Fetch live resource data (mocked)
        resource_data = self._fetch_live_resources(zones)
        # Combine zone risk with live resource availability
        def score_zone(z):
            base_risk = zones[z].get("risk", 0.5)
            resource_factor = resource_data.get(z, {}).get("available_resources", 0.5)
            return base_risk * resource_factor
        
        return sorted(zones.keys(), key=lambda z: score_zone(z), reverse=True)

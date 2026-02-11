# agents/environment_agent.py


import os
import random
import requests

class EnvironmentAgent:
    def _fetch_live_weather(self, zones):
        """Fetch live weather/environmental data from OpenWeatherMap API if possible, else fallback to mock."""
        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        data = {}
        for zone in zones.keys():
            # For demonstration, assume zone name is a city name
            if api_key and api_key != "":
                try:
                    url = f"https://api.openweathermap.org/data/2.5/weather?q={zone}&appid={api_key}&units=metric"
                    resp = requests.get(url, timeout=5)
                    if resp.status_code == 200:
                        w = resp.json()
                        data[zone] = {
                            "temperature": w.get("main", {}).get("temp", 0.0),
                            "wind_speed": w.get("wind", {}).get("speed", 0.0),
                            "visibility": w.get("visibility", 10000) / 1000.0,  # convert m to km
                            "air_quality_index": 0  # Not available in this endpoint
                        }
                    else:
                        # fallback to mock if API fails
                        data[zone] = {
                            "temperature": random.uniform(-10, 40),
                            "wind_speed": random.uniform(0, 50),
                            "visibility": random.uniform(0.5, 10.0),
                            "air_quality_index": random.randint(0, 500)
                        }
                except Exception as e:
                    print(f"EnvironmentAgent API fetch failed for {zone}: {e}")
                    data[zone] = {
                        "temperature": random.uniform(-10, 40),
                        "wind_speed": random.uniform(0, 50),
                        "visibility": random.uniform(0.5, 10.0),
                        "air_quality_index": random.randint(0, 500)
                    }
            else:
                data[zone] = {
                    "temperature": random.uniform(-10, 40),
                    "wind_speed": random.uniform(0, 50),
                    "visibility": random.uniform(0.5, 10.0),
                    "air_quality_index": random.randint(0, 500)
                }
        return data
    
    def decide(self, zones):
        # Fetch live weather data (mocked)
        weather_data = self._fetch_live_weather(zones)
        # Combine zone risk with live weather conditions
        def score_zone(z):
            base_risk = zones[z].get("risk", 0.5)
            weather = weather_data.get(z, {})
            # Lower visibility and higher wind increase risk
            visibility_factor = max(0.1, weather.get("visibility", 5.0) / 10.0)
            wind_factor = min(1.0, weather.get("wind_speed", 20) / 50.0)
            return base_risk * (1 - visibility_factor) * (1 + wind_factor)
        
        return sorted(zones.keys(), key=lambda z: score_zone(z), reverse=True)

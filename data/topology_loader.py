"""data/topology_loader.py

Attempts to load a realistic road topology using OSMNX when available.
If OSMNX is not installed or fetching fails, falls back to the demo graph
from `data.graph_model.build_graph`.
"""
from typing import Optional

def load_topology(zones: dict, place_name: Optional[str] = None, bbox: Optional[tuple] = None):
    try:
        import osmnx as ox
        # If user provided a place name, try to fetch that area
        if place_name:
            G = ox.graph_from_place(place_name, network_type="drive")
            return G
        if bbox:
            north, south, east, west = bbox
            G = ox.graph_from_bbox(north, south, east, west, network_type="drive")
            return G
    except Exception:
        # osmnx not available or fetch failed — return fallback demo graph
        try:
            from data.graph_model import build_graph
            return build_graph(zones)
        except Exception:
            return None

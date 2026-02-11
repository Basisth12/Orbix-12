try:
    import networkx as nx
except Exception:
    nx = None


def build_graph(zones):
    """Build a simple infrastructure graph for `zones`.

    If NetworkX is available, returns a NetworkX Graph with node attributes
    from `zones` and a set of example edges with `travel_time` and `capacity`.
    If not, returns a plain adjacency dict describing the same information.
    """
    zone_names = list(zones.keys())

    # Example fixed topology for small demo
    edges = []
    if len(zone_names) >= 3:
        edges = [
            (zone_names[0], zone_names[1], {"travel_time": 10, "capacity": 100}),
            (zone_names[1], zone_names[2], {"travel_time": 8, "capacity": 120}),
            (zone_names[0], zone_names[2], {"travel_time": 15, "capacity": 80}),
        ]
    else:
        # fully connect whatever nodes exist
        for i in range(len(zone_names)):
            for j in range(i + 1, len(zone_names)):
                edges.append((zone_names[i], zone_names[j], {"travel_time": 10, "capacity": 100}))

    if nx is not None:
        G = nx.Graph()
        for z in zone_names:
            G.add_node(z, **zones[z])
        for u, v, attr in edges:
            G.add_edge(u, v, **attr)
        return G

    # Fallback adjacency dict
    adj = {z: {"attributes": zones[z], "neighbors": {}} for z in zone_names}
    for u, v, attr in edges:
        adj[u]["neighbors"][v] = attr
        adj[v]["neighbors"][u] = attr
    return adj

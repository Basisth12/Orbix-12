```markdown
# AMADIS — Autonomous Multi-Agent Decision System

This repository is a prototype demonstrating decentralized decision-making for emergency response using autonomous agents, negotiation, and optional learning and infrastructure modeling.

## What's new (recent updates)

- Added a lightweight simulator runner: `simulate_live_feed.py`.
  - Can write periodic simulated events to `live_data.json`.
  - Can start a small HTTP server exposing:
    - `GET /latest` — returns recent updates as JSON.
    - `GET /stream` — Server-Sent Events (SSE) stream for live subscriptions.
    - `POST /push` — accept publisher JSON and append/broadcast updates.
  - Start the server with `--serve`; use `--count 0` to keep it running without emitting updates.

- Streamlit UI (`app.py`) updated with live-data integration:
  - Sidebar controls: enable `Auto-refresh UI`, set `Refresh interval`, and choose `Poll HTTP /latest` with `Stream host` (host:port).
  - Live Data panel shows recent events from `live_data.json` or from the simulator HTTP `/latest` endpoint.

## Architecture & Flow

- **Entry point:** `app.py` — Streamlit UI that wires components together and exposes toggles for experimental features.
- **Simulator / Live feed:** `simulate_live_feed.py` — emits synthetic updates and can serve them over HTTP/SSE.
- **Data layer:** `data/disaster_data.py` provides the scenario `zones` dictionary.
- **Agents layer:** Agent classes live in `agents/` and implement `decide(...)` (see the `agents/` files for behavior).
- **Coordination layer:** `coordination/` contains negotiation routines used by the UI to combine agent outputs.

## Live data format

The live feed is stored as a JSON array in `live_data.json` (and also available via `GET /latest`). Each update looks like:

```json
{
  "timestamp": "2026-02-11T10:07:02.819710Z",
  "zone": "Zone A",
  "risk": 0.919,
  "traffic_congestion": 0.806,
  "population": 1196
}
```

The simulator keeps the last ~200 updates in the file and maintains an in-memory buffer for SSE clients.

## How to run (local)

1. Create a Python environment and install dependencies:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

2. Start the simulator HTTP server (keeps running):

```bash
python simulate_live_feed.py --serve --count 0 --port 8765
```

3. Emit simulated updates (in the same process or separate):

```bash
# start server and emit 100 updates, one per second
python simulate_live_feed.py --serve --count 100 --interval 1 --port 8765

# or run server separately and push updates remotely (PowerShell example):
Invoke-RestMethod -Uri 'http://localhost:8765/push' -Method POST \
  -Body '{"timestamp":"2026-02-11T10:20:00Z","zone":"Zone A","risk":0.5,"traffic_congestion":0.6,"population":1200}' \
  -ContentType 'application/json'
```

4. Tail SSE stream (client receives new events as they arrive):

```bash
curl -N http://localhost:8765/stream
```

5. Run the Streamlit UI and enable polling in the sidebar (or use client-side auto-reload):

```bash
streamlit run app.py
```

In the Streamlit sidebar: enable `Auto-refresh UI` (or `Poll HTTP /latest` and set `Stream host` to `localhost:8765`).

## Files & Structure

- `app.py`: Main Streamlit application and feature toggles (now includes live-data panel and sidebar controls).
- `simulate_live_feed.py`: Simulator and lightweight HTTP/SSE server.
- `live_data.json`: Output of the simulator (created at runtime).
- `data/disaster_data.py`: Scenario `zones` dictionary.
- `data/graph_model.py`: Graph builder (NetworkX optional).
- `agents/`: Agent implementations (see files for details).
- `coordination/`: Negotiation modules.
- `requirements.txt`: Runtime dependencies (`streamlit`, `networkx`, `matplotlib`).

## Notes & Troubleshooting

- The simulator uses only the Python standard library for the HTTP server — no extra packages are required to run the streaming endpoints.
- The Streamlit app reads `live_data.json` from the working directory by default; if you use the HTTP polling option, set `Stream host` to the host:port where the simulator is running.
- If the SSE `/stream` endpoint is preferred for low-latency updates, a small client component (Streamlit component) would be needed to consume SSE directly inside Streamlit without full-page reloads.

## Next steps (suggestions)

- Add a dedicated publisher script that POSTS regularly to `/push` (I can add this).
- Replace client-side reload with an in-app SSE/WebSocket client for smoother updates.
- Add authentication or TLS if exposing the simulator on untrusted networks.

```

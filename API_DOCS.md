# AMADIS FastAPI Documentation

## Overview

AMADIS has been migrated from Streamlit to **FastAPI**, a modern, high-performance Python web framework for building REST APIs.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Server
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### 3. Interactive API Documentation
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### 4. Web Client
Open `client.html` in your browser for a visual interface to interact with the API.

## API Endpoints

### Health & Status

#### Health Check
```
GET /health
```
Check if the API is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "service": "AMADIS API"
}
```

---

### Zones & Configuration

#### Get All Zones
```
GET /zones
```
Retrieve all disaster zones and their characteristics.

**Response:**
```json
{
  "Zone A": { ... },
  "Zone B": { ... }
}
```

---

### Agent Decisions

#### Get Agent Decisions
```
POST /agents/decide
```

Get decisions from all autonomous agents based on current zone data.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_rl` | boolean | false | Use RL Resource Agent instead of basic agent |
| `rl_episodes` | integer | 200 | Number of episodes to train RL agent |
| `use_graph` | boolean | false | Build and use infrastructure graph model |
| `place_name` | string | null | OSM place name for topology loading |

**Response:**
```json
{
  "agents": {
    "Resource Agent": { ... },
    "Traffic Agent": { ... },
    "Healthcare Agent": { ... },
    "Environment Agent": { ... }
  },
  "graph_used": true
}
```

---

### Negotiation & Planning

#### Negotiate Decisions
```
POST /negotiate
```

Run negotiation between agent outputs to reach a final coordinated decision.

**Request Body:**
```json
{
  "agent_outputs": [
    { ... },
    { ... }
  ],
  "use_game_theoretic": false,
  "iterations": 5
}
```

**Response:**
```json
{
  "final_plan": "Plan description...",
  "zone_scores": {
    "Zone A": 0.85,
    "Zone B": 0.72
  }
}
```

#### Full Pipeline
```
POST /pipeline
```

Run the complete decision pipeline in one call: get agent decisions → negotiate → return final plan.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_rl` | boolean | false | Use RL Resource Agent |
| `rl_episodes` | integer | 200 | RL training episodes |
| `use_graph` | boolean | false | Use infrastructure graph |
| `use_game_theoretic` | boolean | false | Use game-theoretic negotiation |
| `iterations` | integer | 5 | Negotiation iterations |

**Response:**
```json
{
  "agent_decisions": { ... },
  "final_plan": "...",
  "zone_scores": { ... },
  "graph_used": true
}
```

---

### Live Data

#### Get All Live Data
```
GET /live-data
```

Retrieve all stored live data entries from `live_data.json`.

#### Get Latest Live Data
```
GET /live-data/latest
```

Get the most recent live data entries.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | integer | 20 | Number of recent entries to return |

**Response:**
```json
[
  {
    "timestamp": "2026-02-11T10:07:02.819710Z",
    "zone": "Zone A",
    "risk": 0.919,
    "traffic_congestion": 0.806,
    "population": 1196
  }
]
```

#### Stream Live Data (SSE)
```
GET /live-data/stream
```

Server-Sent Events stream of live data updates. Update frequency: 2 seconds.

**Usage in JavaScript:**
```javascript
const eventSource = new EventSource('http://localhost:8000/live-data/stream');

eventSource.onmessage = (event) => {
  console.log('New data:', JSON.parse(event.data));
};

eventSource.onerror = () => {
  eventSource.close();
};
```

---

### Multi-Agent Reinforcement Learning (MARL)

#### Start MARL Training
```
POST /marl/train
```

Start MARL training in the background. Training runs asynchronously without blocking the API.

**Request Body:**
```json
{
  "episodes": 100,
  "per_agent_steps": 5
}
```

**Parameters:**
| Parameter | Type | Default | Min | Max |
|-----------|------|---------|-----|-----|
| `episodes` | integer | 100 | 10 | 5000 |
| `per_agent_steps` | integer | 5 | 1 | 500 |

**Response:**
```json
{
  "status": "started",
  "message": "MARL training started in background"
}
```

#### Get MARL Training Status
```
GET /marl/status
```

Check if MARL training is running and get the last result.

**Response:**
```json
{
  "training": false,
  "last_result": { ... }
}
```

#### Get MARL Logs
```
GET /marl/logs
```

Retrieve recent MARL training logs from `logs/marl_episode.jsonl`.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | integer | 20 | Number of recent log entries |

**Response:**
```json
[
  { "episode": 1, "agents": { ... }, "metrics": { ... } },
  { "episode": 2, "agents": { ... }, "metrics": { ... } }
]
```

---

### Infrastructure & Topology

#### Get Infrastructure Graph
```
GET /graph
```

Retrieve infrastructure graph data (NetworkX format or custom topology).

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_topology` | boolean | false | Load topology from OSM |
| `place_name` | string | null | OSM place name (e.g., "New York") |

**Response:**
```json
{
  "nodes": [
    ["node_id", { "attr": "value" }]
  ],
  "edges": [
    ["node1", "node2", { "weight": 1.0 }]
  ],
  "type": "networkx"
}
```

---

### Application State

#### Reset State
```
POST /reset
```

Reset all training state, clearing RL agents, MARL history, and session data.

**Response:**
```json
{
  "status": "reset",
  "message": "Application state reset"
}
```

---

## Example Workflows

### 1. Simple Decision Pipeline
```bash
curl -X POST http://localhost:8000/pipeline \
  -H "Content-Type: application/json"
```

### 2. With RL Agent & Game-Theoretic Negotiation
```bash
curl -X POST "http://localhost:8000/pipeline?use_rl=true&use_game_theoretic=true" \
  -H "Content-Type: application/json"
```

### 3. Get Agent Decisions Only
```bash
curl -X POST http://localhost:8000/agents/decide \
  -H "Content-Type: application/json"
```

### 4. Start MARL Training
```bash
curl -X POST http://localhost:8000/marl/train \
  -H "Content-Type: application/json" \
  -d '{"episodes": 200, "per_agent_steps": 10}'
```

### 5. Stream Live Data
```javascript
const eventSource = new EventSource('http://localhost:8000/live-data/stream');
eventSource.onmessage = (e) => console.log(JSON.parse(e.data));
```

---

## Development

### Running with Auto-Reload
```bash
python main.py
# or
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Testing
Use the interactive Swagger UI at `http://localhost:8000/docs` to test all endpoints.

---

## Migration from Streamlit

### Key Differences

| Feature | Streamlit | FastAPI |
|---------|-----------|---------|
| **UI Type** | Server-rendered | REST API + separate client |
| **Client** | Browser (Streamlit hosted) | Any HTTP client |
| **Scalability** | Limited concurrency | High concurrency |
| **State Management** | Session state (automatic) | Manual (`app.state`) |
| **Real-time Updates** | st.spinner, st.cache | WebSocket, SSE, polling |
| **Performance** | Slower reloads | Fast API responses |
| **Deployment** | Streamlit Cloud | Docker, AWS, Azure, etc. |

### What Stayed the Same

- ✅ All agent logic
- ✅ All negotiation logic
- ✅ All MARL training
- ✅ Data models and zones
- ✅ Infrastructure graph support

### What Changed

- ❌ Streamlit UI → FastAPI REST API
- ❌ `st.sidebar` controls → query parameters
- ❌ `st.button` interactions → HTTP endpoints
- ❌ `st.session_state` → `app.state`
- ✅ Added `client.html` for web UI
- ✅ Added background task support (MARL training)
- ✅ Added Server-Sent Events (SSE) streaming

---

## Troubleshooting

### API Not Responding
```bash
# Check if server is running
curl http://localhost:8000/health

# Restart with verbose logging
uvicorn main:app --reload --log-level debug
```

### CORS Issues
The API has CORS enabled for all origins. If you still see issues:
- Open client from `file://` protocol may have limitations
- Host client.html on a web server or use `http://localhost:8000` origin

### Live Data Not Available
- Ensure `live_data.json` exists in the project root
- Run `simulate_live_feed.py` to generate sample data:
  ```bash
  python simulate_live_feed.py --count 50
  ```

---

## Performance Tips

1. **Avoid repeated training**: RL training is cached after first call
2. **Use `/pipeline` for single-shot operations**: Combines multiple operations
3. **Stream live data**: Use SSE instead of polling for efficiency
4. **Background MARL**: MARL training doesn't block API responses
5. **Reset state periodically**: Clear old RL agents with `/reset`

---

## API Versioning & Future Enhancements

- WebSocket support for real-time agent communication
- GraphQL endpoint alternative
- OpenAPI 3.1 enhanced schemas
- Rate limiting and authentication
- Database persistence (PostgreSQL)

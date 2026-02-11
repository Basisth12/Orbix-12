import json
import os
import asyncio
from typing import Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Load environment variables
load_dotenv()

# Internal imports
from data.disaster_data import zones
from agents.resource_agent import ResourceAgent
from agents.traffic_agent import TrafficAgent
from agents.healthcare_agent import HealthcareAgent
from agents.environment_agent import EnvironmentAgent
from agents.rl_resource_agent import RLResourceAgent
from agents.rl_traffic_agent import RLTrafficAgent
from coordination.negotiation_engine import negotiate
from coordination.game_theoretic_negotiation import negotiate_game_theoretic
from data.graph_model import build_graph
from data.topology_loader import load_topology
from agents.marl_trainer import MARLTrainer

# -----------------------------------------------------------------------------
# FastAPI App
# -----------------------------------------------------------------------------

app = FastAPI(
    title="AMADIS - Autonomous Multi-Agent Decision System",
    description="Decentralized decision-making for emergency response using autonomous agents",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------------------------
# Application State
# -----------------------------------------------------------------------------

class AppState:
    def __init__(self):
        self.rl_agent = None
        self.rl_trained = False
        self.marl_training = False
        self.marl_history = None

app.state = AppState()

# -----------------------------------------------------------------------------
# Models
# -----------------------------------------------------------------------------

class NegotiationRequest(BaseModel):
    agent_outputs: List[Dict]
    use_game_theoretic: bool = False
    iterations: int = 5

class MARLTrainRequest(BaseModel):
    episodes: int = 100
    per_agent_steps: int = 5

# -----------------------------------------------------------------------------
# Utility
# -----------------------------------------------------------------------------

def safe_decide(agent, zones, graph=None):
    """
    Safely call agent.decide() with flexible signature handling.
    """
    try:
        if graph is not None:
            return agent.decide(zones, graph)
        return agent.decide(zones)
    except TypeError:
        return agent.decide()

# -----------------------------------------------------------------------------
# Basic Endpoints
# -----------------------------------------------------------------------------

@app.get("/")
async def root():
    return {
        "message": "Welcome to AMADIS API",
        "docs": "/docs",
        "client": "/client",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "mode": os.getenv("LIVE_DATA_PROVIDER", "mock")
    }

@app.get("/client")
async def serve_client():
    try:
        return FileResponse("client.html", media_type="text/html")
    except FileNotFoundError:
        return {"error": "client.html not found"}

@app.get("/zones")
async def get_zones():
    return zones

# -----------------------------------------------------------------------------
# Agent Decisions
# -----------------------------------------------------------------------------

@app.post("/agents/decide")
async def get_agent_decisions(
    use_rl: bool = False,
    rl_episodes: int = 200,
    use_graph: bool = False,
    place_name: Optional[str] = None
):
    graph = None

    # Resource Agent setup
    if use_rl:
        if not app.state.rl_trained:
            rl_agent = RLResourceAgent(zones)
            rl_agent.train(episodes=rl_episodes)
            app.state.rl_agent = rl_agent
            app.state.rl_trained = True
        resource_agent = app.state.rl_agent
    else:
        resource_agent = ResourceAgent()

    # Graph setup
    if place_name:
        try:
            graph = load_topology(zones, place_name=place_name)
        except Exception:
            graph = build_graph(zones)
    elif use_graph:
        graph = build_graph(zones)

    agents = {
        "Resource Agent": resource_agent,
        "Traffic Agent": TrafficAgent(),
        "Healthcare Agent": HealthcareAgent(),
        "Environment Agent": EnvironmentAgent()
    }

    decisions = {}

    for name, agent in agents.items():
        decisions[name] = safe_decide(agent, zones, graph)

    return {
        "agents": decisions,
        "graph_used": graph is not None
    }

# -----------------------------------------------------------------------------
# Negotiation
# -----------------------------------------------------------------------------

@app.post("/negotiate")
async def negotiate_decisions(request: NegotiationRequest):
    try:
        if request.use_game_theoretic:
            agents = {
                "Resource Agent": ResourceAgent(),
                "Traffic Agent": TrafficAgent(),
                "Healthcare Agent": HealthcareAgent(),
                "Environment Agent": EnvironmentAgent()
            }

            final_plan, scores = negotiate_game_theoretic(
                agents,
                zones,
                iterations=request.iterations
            )
        else:
            final_plan, scores = negotiate(request.agent_outputs, zones)

        return {
            "final_plan": final_plan,
            "zone_scores": scores
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# -----------------------------------------------------------------------------
# Full Pipeline
# -----------------------------------------------------------------------------

@app.post("/pipeline")
async def run_full_pipeline(
    use_rl: bool = False,
    rl_episodes: int = 200,
    use_graph: bool = False,
    use_game_theoretic: bool = False,
    iterations: int = 5
):
    graph = build_graph(zones) if use_graph else None

    if use_rl:
        if not app.state.rl_trained:
            rl_agent = RLResourceAgent(zones)
            rl_agent.train(episodes=rl_episodes)
            app.state.rl_agent = rl_agent
            app.state.rl_trained = True
        resource_agent = app.state.rl_agent
    else:
        resource_agent = ResourceAgent()

    agents = {
        "Resource Agent": resource_agent,
        "Traffic Agent": TrafficAgent(),
        "Healthcare Agent": HealthcareAgent(),
        "Environment Agent": EnvironmentAgent()
    }

    decisions = {}
    agent_outputs = []

    for name, agent in agents.items():
        result = safe_decide(agent, zones, graph)
        decisions[name] = result
        agent_outputs.append(result)

    if use_game_theoretic:
        final_plan, scores = negotiate_game_theoretic(
            agents,
            zones,
            iterations=iterations
        )
    else:
        final_plan, scores = negotiate(agent_outputs, zones)

    return {
        "agent_decisions": decisions,
        "final_plan": final_plan,
        "zone_scores": scores,
        "graph_used": graph is not None
    }

# -----------------------------------------------------------------------------
# MARL Training
# -----------------------------------------------------------------------------

@app.post("/marl/train")
async def train_marl(request: MARLTrainRequest, background_tasks: BackgroundTasks):
    if app.state.marl_training:
        raise HTTPException(status_code=409, detail="MARL training already in progress")

    app.state.marl_training = True

    async def run_training():
        try:
            rl_res = RLResourceAgent(zones)
            rl_tra = RLTrafficAgent(zones)
            graph = build_graph(zones)

            marl_agents = {
                "RL Resource": rl_res,
                "RL Traffic": rl_tra
            }

            trainer = MARLTrainer(marl_agents, zones, graph=graph, log_dir="logs")
            history = trainer.train(
                episodes=request.episodes,
                per_agent_steps=request.per_agent_steps
            )

            app.state.marl_history = history[-1] if history else {}
        finally:
            app.state.marl_training = False

    background_tasks.add_task(run_training)

    return {
        "status": "started",
        "message": "MARL training running in background"
    }

@app.get("/marl/status")
async def get_marl_status():
    return {
        "training": app.state.marl_training,
        "last_result": app.state.marl_history
    }

# -----------------------------------------------------------------------------
# Reset
# -----------------------------------------------------------------------------

@app.post("/reset")
async def reset_state():
    app.state.rl_agent = None
    app.state.rl_trained = False
    app.state.marl_training = False
    app.state.marl_history = None
    return {"status": "reset"}

# -----------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )

"""
TRI Black-Box API Entrypoint
FastAPI application for TRI algorithm execution and product automation
"""

import time
from typing import Dict, List, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from backend.config.inmemory_uma import InMemoryUMA
from backend.core.wo.inmemory_store import InMemoryWOStore
from backend.core.agents.agent_manager import AgentManager
from backend.core.tri.calculator import TRICalculator
from backend.core.operational_integrity.systemcohesionloop import SystemCohesionLoop
from scripts.runtime_cycle import runtime_cycle

app = FastAPI(
    title="TRI Black-Box API",
    description="Autonomous product automation using TRI Algorithms",
    version="1.2.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
uma = InMemoryUMA()
wo_store = InMemoryWOStore()
agent_manager = AgentManager()
tri_calculator = TRICalculator()
system_cohesion = SystemCohesionLoop()

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with system status"""
    return """
    <html>
        <head>
            <title>TRI Black-Box System</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .status { color: green; font-weight: bold; }
            </style>
        </head>
        <body>
            <h1>TRI Black-Box System</h1>
            <p class="status">System Status: Operational</p>
            <p>Autonomous product automation using TRI Algorithms</p>
            <ul>
                <li><a href="/docs">API Documentation</a></li>
                <li><a href="/dashboard/tri-heatmap">TRI Heatmap Dashboard</a></li>
                <li><a href="/dashboard/agent-performance">Agent Performance</a></li>
                <li><a href="/dashboard/capital-flows">Capital Flows</a></li>
                <li><a href="/dashboard/output-growth">Output Growth</a></li>
            </ul>
        </body>
    </html>
    """

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time_ns(),
        "version": "1.2.0",
        "user_metadata": uma.user_metadata
    }

@app.post("/api/deploy")
async def deploy_products():
    """Deploy all products with TRI scoring"""
    try:
        # Initialize agents
        agents = agent_manager.get_all_agents()

        # Create WOs for products
        product_list = ["product_1_midnight_trap_vault", "product_2_moneygpt_prompt_vault"]
        for pid in product_list:
            wo_store.create_wo({
                "id": pid,
                "type": "strategy",
                "spec": {},
                "status": "pending"
            })

        # Run full TRI deployment
        report = runtime_cycle(uma=uma, store=wo_store, agents=agents)

        # Update UMA governance report
        uma.log_governance_report(report)

        return {
            "status": "success",
            "report": report,
            "timestamp": time.time_ns(),
            "user_metadata": uma.user_metadata
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tri-scores")
async def get_tri_scores():
    """Get current TRI scores for all WOs"""
    try:
        scores = {}
        for wo_id in wo_store.get_all_wo_ids():
            wo_data = wo_store.get_wo(wo_id)
            if wo_data:
                scores[wo_id] = tri_calculator.calculate_tri_score(wo_data)

        return {
            "scores": scores,
            "timestamp": time.time_ns(),
            "user_metadata": uma.user_metadata
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/audit-logs")
async def get_audit_logs():
    """Get audit logs with Kenyell metadata"""
    return {
        "logs": uma.run_logs,
        "governance_report": uma.governance_report,
        "user_metadata": uma.user_metadata,
        "timestamp": time.time_ns()
    }

@app.get("/api/system-cohesion")
async def get_system_cohesion():
    """Get system cohesion metrics"""
    try:
        cohesion_report = system_cohesion.run_cohesion_check()
        return {
            "cohesion_report": cohesion_report,
            "timestamp": time.time_ns(),
            "user_metadata": uma.user_metadata
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard/{dashboard_name}", response_class=HTMLResponse)
async def get_dashboard(dashboard_name: str):
    """Serve HTML dashboards"""
    dashboard_files = {
        "tri-heatmap": "dashboards/tri_heatmap.html",
        "agent-performance": "dashboards/agent_performance.html",
        "capital-flows": "dashboards/capital_flows.html",
        "output-growth": "dashboards/output_growth.html"
    }

    if dashboard_name not in dashboard_files:
        raise HTTPException(status_code=404, detail="Dashboard not found")

    try:
        with open(dashboard_files[dashboard_name], "r") as f:
            content = f.read()
        return HTMLResponse(content=content)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Dashboard file not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
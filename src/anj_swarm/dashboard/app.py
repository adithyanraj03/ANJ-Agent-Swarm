from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .routes import router
from .ws_handler import ws_router, tail_latest_log
import asyncio

app = FastAPI(title="ANJ Agent Swarm Dashboard")

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(tail_latest_log())

# Mount static files
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Include routers
app.include_router(router)
app.include_router(ws_router)

# To run: uvicorn anj_swarm.dashboard.app:app --reload

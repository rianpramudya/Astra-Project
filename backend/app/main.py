# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/main.py

from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware 

# Import modul API
from app.api import (
    assets, containers, simulation, auth, kpi, boxes, 
    segment_patterns, packing_status, picking_status, 
    simulation_3d, container_3d, shipment_headers, 
    item_mapping, picking_instruction, packing_instruction
)

from app.database.db import init_db 
from app.utils.config import settings 
from app.websocket.manager import manager as ws_manager 
from starlette.websockets import WebSocket 
from sqlalchemy.engine.url import make_url 

app = FastAPI(title=settings.APP_NAME, version="v1.0") 

# Setup CORS 
app.add_middleware( 
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"], 
) 

@app.on_event("startup") 
async def on_startup(): 
    try:
        db_url_parsed = make_url(settings.DATABASE_URL) 
        print(f"Starting DB on {db_url_parsed.host}:{db_url_parsed.port or 5432}") 
    except Exception as e:
        print(f"Startup Warning: Could not parse DB URL for logging. Error: {e}")
    await init_db() 

@app.get("/") 
async def root(): 
    return {"message": "API Running", "status": "200 OK"} 

# ==================== Register Routers ====================

# --- Auth & Core ---
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"]) 
app.include_router(assets.router, prefix="/api/assets", tags=["Assets"]) 
app.include_router(containers.router, prefix="/api/containers", tags=["Containers"])

# --- Shipment & Mapping ---
app.include_router(shipment_headers.router, prefix="/api/shipment-headers", tags=["Shipment Headers"])
app.include_router(item_mapping.router, prefix="/api/item-mappings", tags=["Item Mappings"])

# --- Instructions ---
app.include_router(picking_instruction.router, prefix="/api/picking-instructions", tags=["Picking Instructions"])
app.include_router(packing_instruction.router, prefix="/api/packing-instructions", tags=["Packing Instructions"])

# --- Status Monitoring ---
app.include_router(picking_status.router, prefix="/api/picking-status", tags=["Picking Status"]) 
app.include_router(packing_status.router, prefix="/api/packing-status", tags=["Packing Status"]) 

# --- Master Data ---
app.include_router(boxes.router, prefix="/api/boxes", tags=["Boxes"]) 
app.include_router(segment_patterns.router, prefix="/api/segment-patterns", tags=["Segment Config"]) 

# --- Simulation & 3D ---
app.include_router(simulation.router, prefix="/api/simulation", tags=["Simulation"]) 
app.include_router(simulation_3d.router, prefix="/api/simulation-3d", tags=["3D Simulation"])
app.include_router(container_3d.router, prefix="/api/container-3d", tags=["Container 3D"])

# --- KPI ---
app.include_router(kpi.router, prefix="/api/kpi", tags=["KPI"]) 

# ==================== WebSocket ====================

@app.websocket("/ws/events") 
async def websocket_events(websocket: WebSocket): 
    await ws_manager.connect(websocket) 
    try: 
        while True: 
            await websocket.receive_text() 
    except Exception: 
        await ws_manager.disconnect(websocket)

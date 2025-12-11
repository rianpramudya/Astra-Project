# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/main.py

from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware 
# Import semua router sekaligus (termasuk auth) 
from app.api import assets, containers, simulation, auth, kpi, boxes 
from app.database.db import init_db 
from app.utils.config import settings 
from app.websocket.manager import manager as ws_manager 
from starlette.websockets import WebSocket 
from sqlalchemy.engine.url import make_url 

app = FastAPI(title=settings.APP_NAME, version="v1.0") 

# Setup CORS 
app.add_middleware( 
CORSMiddleware, 
allow_origins=["*"], # Izinkan semua origin untuk development 
allow_credentials=True, 
allow_methods=["*"], 
allow_headers=["*"], 
) 

@app.on_event("startup") 
async def on_startup(): 
    db_url_parsed = make_url(settings.DATABASE_URL) 
    print(f"Starting DB on {db_url_parsed.host}:{db_url_parsed.port or 5432}") 
    await init_db() 

@app.get("/") 
async def root(): 
    return {"message": "API Running", "status": "200 OK"} 

# Register Routers 
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"]) # Router Login 
app.include_router(assets.router, prefix="/api/assets", tags=["Assets"]) 
app.include_router(containers.router, prefix="/api/containers", tags=["Containers"]) 
app.include_router(boxes.router, prefix="/api/boxes", tags=["Boxes"]) 
app.include_router(simulation.router, prefix="/api/simulation", tags=["Simulation"]) 
app.include_router(kpi.router, prefix="/api/kpi", tags=["KPI"]) 

# WebSocket Endpoint 
@app.websocket("/ws/events") 
async def websocket_events(websocket: WebSocket): 
    await ws_manager.connect(websocket) 
    try: 
        while True: 
            await websocket.receive_text() 
    except Exception: 
        await ws_manager.disconnect(websocket)
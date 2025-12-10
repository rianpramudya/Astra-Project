# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/schemas/simulation.py

from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime

# Request: User memilih 1 kontainer dan banyak aset
class SimulationRequest(BaseModel):
    container_id: UUID
    asset_ids: List[UUID]

# Result Item: Posisi 1 barang dalam 3D
class SimulationPlacement(BaseModel):
    asset_id: UUID
    x: float
    y: float
    z: float
    rotation: int # 0, 90, 180, etc
    layer: int

# Response: Hasil lengkap simulasi
class SimulationResponse(BaseModel):
    session_id: UUID
    container_id: UUID
    total_items: int
    placements: List[SimulationPlacement]
    created_at: datetime
    status: str

    class Config:
        from_attributes = True
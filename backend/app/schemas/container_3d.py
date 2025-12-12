# backend/app/schemas/container_3d.py
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from uuid import UUID

class SegmentRead(BaseModel):
    id: UUID
    name: str           # A, B, C, ...
    fill_percentage: float
    weight_balance: float

    model_config = ConfigDict(from_attributes=True)

class BoxPlacement(BaseModel):
    asset_id: Optional[UUID] = None
    box_code: Optional[str] = "UNKNOWN" # Tambahan untuk UI
    type: Optional[str] = "Box"         # Tambahan untuk UI
    segment_id: Optional[UUID] = None   # Tambahan agar filter frontend bekerja
    x: float
    y: float
    z: float
    length: float
    width: float
    height: float

class Container3DView(BaseModel):
    container_id: UUID
    container_code: str
    utilization: float
    segments: List[SegmentRead] = []
    boxes: List[BoxPlacement] = []
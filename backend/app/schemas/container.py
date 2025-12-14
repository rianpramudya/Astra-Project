# backend/app/schemas/container.py
from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class ContainerBase(BaseModel):
    code: str  # Container Type (e.g., 40 HC)
    type: Optional[str] = "20ft"
    
    # Inner (Required)
    inner_length: float
    inner_width: float
    inner_height: float
    
    # Outer (Required/Optional with default)
    outer_length: Optional[float] = 0.0
    outer_width: Optional[float] = 0.0
    outer_height: Optional[float] = 0.0

    max_weight: Optional[float] = None
    status: Optional[str] = "empty"

class ContainerCreate(ContainerBase):
    pass

class ContainerUpdate(BaseModel):
    code: Optional[str] = None
    type: Optional[str] = None
    inner_length: Optional[float] = None
    inner_width: Optional[float] = None
    inner_height: Optional[float] = None
    outer_length: Optional[float] = None
    outer_width: Optional[float] = None
    outer_height: Optional[float] = None
    max_weight: Optional[float] = None
    status: Optional[str] = None

class ContainerRead(ContainerBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # --- FIELD TAMBAHAN (INJECTED) ---
    active_destination: Optional[str] = "-"
    active_pattern_name: Optional[str] = "-"
    active_segments: Optional[list] = [] # List config segment pattern
    active_progress: Optional[float] = 0.0
    
    # Data Volume Real-time
    volume_used: Optional[float] = 0.0
    volume_total: Optional[float] = 0.0
    last_activity: Optional[datetime] = None  # Untuk kolom Last Update
    
    model_config = ConfigDict(from_attributes=True)
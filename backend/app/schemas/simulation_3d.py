# backend/app/schemas/simulation_3d.py

from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from uuid import UUID
from datetime import datetime

class ContainerItemBase(BaseModel):
    destination: str
    renban_no: str
    sa: Optional[str] = None
    container_size: Optional[str] = "40 HC"
    booking_no: Optional[str] = None
    
    # Input ID untuk Relasi
    container_id: Optional[UUID] = None # ID Container Fisik
    pattern_id: Optional[UUID] = None   # ID Pattern
    
    start_time: Optional[str] = None
    t_t: Optional[int] = 0
    cumm: Optional[int] = 0

class ContainerItemCreate(ContainerItemBase):
    pass

class ContainerItemRead(ContainerItemBase):
    id: UUID
    arrangement_id: UUID
    
    # Field Tambahan untuk Display UI (Nama Container & Nama Pattern)
    container_code: Optional[str] = None # Dari relasi container
    pattern_name: Optional[str] = None   # Dari relasi pattern
    
    si_no: Optional[str] = None
    seal_no: Optional[str] = None
    tare: Optional[float] = None
    
    model_config = ConfigDict(from_attributes=True)

class ArrangementBase(BaseModel):
    name: Optional[str] = "New Simulation"
    total_containers: int = 0
    total_destinations: int = 0

class ArrangementCreate(ArrangementBase):
    items: List[ContainerItemCreate] = []

class ArrangementRead(ArrangementBase):
    id: UUID
    created_at: datetime
    items: List[ContainerItemRead] = []
    
    model_config = ConfigDict(from_attributes=True)

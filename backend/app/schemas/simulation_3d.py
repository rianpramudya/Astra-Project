# backend/app/schemas/simulation_3d.py

from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from uuid import UUID
from datetime import datetime


# ==================== BASE SCHEMAS ====================

class ContainerItemBase(BaseModel):
    """Base schema untuk Container Item"""
    destination: str
    renban_no: str
    
    # Optional fields
    sa: Optional[str] = None
    container_size: Optional[str] = "40 HC"
    booking_no: Optional[str] = None
    start_time: Optional[str] = None
    t_t: Optional[int] = 0
    cumm: Optional[int] = 0
    
    # Relations (optional karena bisa null)
    container_id: Optional[UUID] = None
    pattern_id: Optional[UUID] = None
    
    # Position untuk ordering (auto-increment jika tidak diisi)
    position: Optional[int] = 0


# ==================== SIMULATION PART SCHEMAS ====================

class SimulationPartBase(BaseModel):
    """Base schema untuk Simulation Part"""
    asset_id: UUID
    target_segment: str = "A"  # Default segment A
    quantity: int = 1
    priority: int = 0


class SimulationPartCreate(SimulationPartBase):
    """Schema untuk create part"""
    pass


class SimulationPartRead(SimulationPartBase):
    """Schema untuk read part dengan relasi"""
    id: UUID
    container_item_id: UUID
    
    # Display fields (dari relasi)
    asset_tag: Optional[str] = None
    asset_name: Optional[str] = None
    asset_dimensions: Optional[str] = None  # "80x45x38"
    
    model_config = ConfigDict(from_attributes=True)


class SimulationPartUpdate(BaseModel):
    """Schema untuk update part"""
    target_segment: Optional[str] = None
    quantity: Optional[int] = None
    priority: Optional[int] = None


# ==================== CONTAINER ITEM SCHEMAS ====================

class ContainerItemCreate(ContainerItemBase):
    # ✅ TAMBAHAN: Terima list parts saat create/update item
    simulation_parts: List[SimulationPartCreate] = []


class ContainerItemRead(ContainerItemBase):
    """Schema untuk read container item dengan relasi"""
    id: UUID
    arrangement_id: UUID
    
    # Display fields dari relasi
    container_code: Optional[str] = None
    pattern_name: Optional[str] = None
    
    si_no: Optional[str] = None
    seal_no: Optional[str] = None
    tare: Optional[float] = None
    
    # ✅ TAMBAHAN: List parts yang assigned ke container ini
    simulation_parts: List[SimulationPartRead] = []
    
    model_config = ConfigDict(from_attributes=True)


# ==================== ARRANGEMENT SCHEMAS ====================

class ArrangementBase(BaseModel):
    """Base schema untuk Arrangement"""
    name: str


class ArrangementCreate(ArrangementBase):
    """Schema untuk create arrangement"""
    items: List[ContainerItemCreate]


class ArrangementRead(ArrangementBase):
    """Schema untuk read arrangement dengan semua relasi"""
    id: UUID
    total_containers: int
    total_destinations: int
    created_at: datetime
    items: List[ContainerItemRead] = []
    
    model_config = ConfigDict(from_attributes=True)

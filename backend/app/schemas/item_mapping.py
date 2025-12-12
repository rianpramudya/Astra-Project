from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class ItemMappingBase(BaseModel):
    container_number: str
    box_id: str
    part_number: str
    part_name: Optional[str] = None
    quantity: int = 1
    position_x: float = 0
    position_y: float = 0
    position_z: float = 0

class ItemMappingCreate(ItemMappingBase):
    arrangement_id: UUID

class ItemMappingRead(ItemMappingBase):
    id: UUID
    arrangement_id: UUID
    created_at: datetime
    
    # Field tambahan dari relasi (jika perlu nama plan)
    plan_name: Optional[str] = None 

    model_config = ConfigDict(from_attributes=True)
# app/schemas/picking_status.py
from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class PickingLineBase(BaseModel):
    code: str
    description: Optional[str] = None
    category: str = "M" # Tambahan Default
    is_active: Optional[bool] = True

class PickingLineCreate(PickingLineBase):
    pass

class PickingLineUpdate(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None # Tambahan
    is_active: Optional[bool] = None

class PickingLineRead(PickingLineBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

# backend/app/schemas/shipment_header.py

from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class ShipmentHeaderBase(BaseModel):
    header_id: str
    destination: str
    lead_time: Optional[datetime] = None
    volume: Optional[float] = 0.0
    shipping_box_suggestion: Optional[str] = "-"
    total_items: Optional[int] = 0
    total_pcs: Optional[int] = 0
    status: Optional[str] = "Open"

class ShipmentHeaderCreate(ShipmentHeaderBase):
    pass

class ShipmentHeaderUpdate(BaseModel):
    destination: Optional[str] = None
    lead_time: Optional[datetime] = None
    volume: Optional[float] = None
    status: Optional[str] = None
    shipping_box_suggestion: Optional[str] = None

class ShipmentHeaderRead(ShipmentHeaderBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
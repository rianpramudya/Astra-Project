# app/schemas/packing_line.py
from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class PackingLineBase(BaseModel):
    code: str
    name: str
    category: str # S, M, L, XL
    is_active: Optional[bool] = True
    meta_data: Optional[Dict[str, Any]] = {}

class PackingLineCreate(PackingLineBase):
    pass

class PackingLineUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None
    meta_data: Optional[Dict[str, Any]] = None

class PackingLineRead(PackingLineBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

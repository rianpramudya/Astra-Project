# app/schemas/segment_pattern.py
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class SegmentPatternBase(BaseModel):
    name: str
    # List kode box, harusnya berisi 7 elemen string. Kosong boleh diisi string kosong "" atau "-"
    pattern_config: List[str] = [] 
    description: Optional[str] = None
    is_active: Optional[bool] = True

class SegmentPatternCreate(SegmentPatternBase):
    pass

class SegmentPatternUpdate(BaseModel):
    name: Optional[str] = None
    pattern_config: Optional[List[str]] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class SegmentPatternRead(SegmentPatternBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

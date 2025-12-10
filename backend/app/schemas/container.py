# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/schemas/container.py

from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

# Base Schema (field yang sama untuk create/read)
class ContainerBase(BaseModel):
    code: str
    type: str = "custom"
    inner_length: float
    inner_width: float
    inner_height: float

# Input Schema
class ContainerCreate(ContainerBase):
    pass

# Update Schema
class ContainerUpdate(BaseModel):
    code: Optional[str] = None
    type: Optional[str] = None
    inner_length: Optional[float] = None
    inner_width: Optional[float] = None
    inner_height: Optional[float] = None

# Output Schema
class ContainerRead(ContainerBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
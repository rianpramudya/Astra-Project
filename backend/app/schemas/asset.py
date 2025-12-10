# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/schemas/asset.py

from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

# Schema dasar (field yang sama untuk create/read)
class AssetBase(BaseModel):
    asset_tag: str
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    owner_id: Optional[UUID] = None

# Schema untuk Input (saat membuat asset baru)
class AssetCreate(AssetBase):
    pass

# Schema untuk Update (field opsional semua)
class AssetUpdate(BaseModel):
    asset_tag: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    owner_id: Optional[UUID] = None

# Schema untuk Output (Response API)
class AssetRead(AssetBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True # Agar bisa membaca object SQLAlchemy
# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/schemas/asset.py

from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime

# ================= Schema dasar (menampung semua field yang ada di ORM Model) =================
class AssetBase(BaseModel):
    """
    Schema dasar untuk data Asset, mencakup info identitas dan dimensi fisik.
    """
    asset_tag: str
    name: Optional[str] = None      # Tambahan: Nama Part
    sku: Optional[str] = None       # Tambahan: SKU
    description: Optional[str] = None
    
    # Tambahan: Dimensi Fisik (untuk Simulation Engine)
    weight: Optional[float] = 0.0
    length: Optional[float] = 0.0
    width: Optional[float] = 0.0
    height: Optional[float] = 0.0
    
    # Tambahan: Untuk menyimpan data spesifik Mockup (P1, 2UL, Commodity, dll.)
    meta_data: Optional[Dict[str, Any]] = {} 
    
    # Existing fields
    category_id: Optional[UUID] = None
    owner_id: Optional[UUID] = None

# ================= Schema untuk Input (saat membuat asset baru) =================
class AssetCreate(AssetBase):
    # Tidak perlu penambahan, cukup inheritance
    pass

# ================= Schema untuk Update (field opsional semua) =================
class AssetUpdate(BaseModel):
    """
    Membuat semua field opsional untuk operasi PATCH/PUT.
    """
    asset_tag: Optional[str] = None
    name: Optional[str] = None
    sku: Optional[str] = None
    description: Optional[str] = None
    
    # Field dimensi juga diubah menjadi opsional
    weight: Optional[float] = None
    length: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    
    meta_data: Optional[Dict[str, Any]] = None # Boleh diupdate sebagian
    
    category_id: Optional[UUID] = None
    owner_id: Optional[UUID] = None

# ================= Schema untuk Output (Response API) =================
class AssetRead(AssetBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Pydantic V2 style untuk membaca dari ORM
    model_config = ConfigDict(from_attributes=True)
    
    # Catatan: Jika menggunakan Pydantic V1, gunakan:
    # class Config:
    #     orm_mode = True 
    #     from_attributes = True
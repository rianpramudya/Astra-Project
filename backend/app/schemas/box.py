# app/schemas/box.py
from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime


# ================= Schema dasar =================
class BoxBase(BaseModel):
    """
    Skema dasar untuk data Shipping Box/Packaging.
    """
    code: str
    name: Optional[str] = None
    type: Optional[str] = "carton"
    
    # Inner Dimensi (Required)
    inner_length: float
    inner_width: float
    inner_height: float

    # Outer Dimensi 
    # Menggunakan default 0.0 agar aman jika data di DB bernilai NULL (data lama)
    outer_length: Optional[float] = 0.0
    outer_width: Optional[float] = 0.0
    outer_height: Optional[float] = 0.0

    max_weight: Optional[float] = None
    
    status: Optional[str] = "available"
    meta_data: Optional[Dict[str, Any]] = {} 
    owner_id: Optional[UUID] = None


# ================= Schema untuk Input (Create) =================
class BoxCreate(BoxBase):
    """
    Schema untuk validasi input saat membuat Box baru.
    """
    pass


# ================= Schema untuk Update =================
class BoxUpdate(BaseModel):
    """
    Membuat semua field opsional untuk operasi PUT/PATCH.
    """
    code: Optional[str] = None
    name: Optional[str] = None
    type: Optional[str] = None
    
    inner_length: Optional[float] = None
    inner_width: Optional[float] = None
    inner_height: Optional[float] = None
    
    outer_length: Optional[float] = None
    outer_width: Optional[float] = None
    outer_height: Optional[float] = None

    max_weight: Optional[float] = None
    
    status: Optional[str] = None
    meta_data: Optional[Dict[str, Any]] = None 
    owner_id: Optional[UUID] = None


# ================= Schema untuk Output (Response API) =================
class BoxRead(BoxBase):
    """
    Schema untuk response API saat membaca data Box.
    Termasuk ID dan Timestamp yang digenerate oleh sistem.
    """
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Config agar Pydantic bisa membaca objek SQLAlchemy (ORM mode)
    model_config = ConfigDict(from_attributes=True)

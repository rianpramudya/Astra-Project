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
    
    # Dimensi
    inner_length: float
    inner_width: float
    inner_height: float
    max_weight: Optional[float] = None
    
    status: Optional[str] = "available"
    meta_data: Optional[Dict[str, Any]] = {} 
    owner_id: Optional[UUID] = None

# ================= Schema untuk Input (Create) =================
class BoxCreate(BoxBase):
    # Semua field di BoxBase adalah required atau memiliki default, 
    # kecuali yang diatur Optional.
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
    max_weight: Optional[float] = None
    
    status: Optional[str] = None
    meta_data: Optional[Dict[str, Any]] = None 
    owner_id: Optional[UUID] = None

# ================= Schema untuk Output (Response API) =================
class BoxRead(BoxBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Pydantic V2 style untuk membaca dari ORM
    model_config = ConfigDict(from_attributes=True)
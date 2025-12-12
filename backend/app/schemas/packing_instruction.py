from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class PackingInstructionBase(BaseModel):
    instruction_code: str
    packing_line_id: Optional[UUID] = None
    part_number: str
    part_name: Optional[str] = None
    box_type: Optional[str] = "Standard Box"
    quantity_target: int = 1
    priority: str = "Normal"
    status: str = "Pending"

class PackingInstructionCreate(PackingInstructionBase):
    pass

class PackingInstructionRead(PackingInstructionBase):
    id: UUID
    quantity_packed: int
    scheduled_date: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    
    # Helper UI untuk nama Line
    packing_line_code: Optional[str] = None 

    model_config = ConfigDict(from_attributes=True)
from pydantic import BaseModel, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

class PickingInstructionBase(BaseModel):
    instruction_code: str
    picking_line_id: Optional[UUID] = None
    part_number: str
    part_name: Optional[str] = None
    quantity_target: int = 1
    priority: str = "Normal"
    status: str = "Pending"

class PickingInstructionCreate(PickingInstructionBase):
    pass

class PickingInstructionRead(PickingInstructionBase):
    id: UUID
    quantity_picked: int
    scheduled_date: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    
    # Helper UI untuk nama Picking Line (dihandle di backend atau frontend)
    picking_line_code: Optional[str] = None 

    model_config = ConfigDict(from_attributes=True)
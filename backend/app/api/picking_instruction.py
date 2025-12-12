from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from uuid import uuid4, UUID
from datetime import datetime

from app.database.db import get_db_session
from app.models.models import PickingInstruction, PickingLine
from app.schemas.picking_instruction import PickingInstructionCreate, PickingInstructionRead

router = APIRouter()

# GET ALL
@router.get("/", response_model=List[PickingInstructionRead])
async def get_instructions(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingInstruction).options(selectinload(PickingInstruction.picking_line)).order_by(PickingInstruction.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    instructions = result.scalars().all()
    
    # Manual inject picking_line_code untuk display
    for i in instructions:
        if i.picking_line:
            i.picking_line_code = i.picking_line.code
            
    return instructions

# CREATE
@router.post("/", response_model=PickingInstructionRead, status_code=201)
async def create_instruction(payload: PickingInstructionCreate, db: AsyncSession = Depends(get_db_session)):
    new_item = PickingInstruction(**payload.model_dump())
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    return new_item

# UPDATE STATUS (e.g. Mark as Completed)
@router.put("/{id}/status")
async def update_status(id: UUID, status: str, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingInstruction).where(PickingInstruction.id == id)
    result = await db.execute(query)
    item = result.scalars().first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Instruction not found")
        
    item.status = status
    if status == "Completed":
        item.completed_at = datetime.now()
        item.quantity_picked = item.quantity_target # Auto fill picked qty
        
    await db.commit()
    return {"message": "Status updated"}

# GENERATE DUMMY DATA (Agar UI tidak kosong)
@router.post("/generate-dummy")
async def generate_dummy(db: AsyncSession = Depends(get_db_session)):
    # Ambil salah satu picking line yg ada
    line_res = await db.execute(select(PickingLine))
    line = line_res.scalars().first()
    line_id = line.id if line else None
    
    dummies = [
        {"code": f"PICK-{uuid4().hex[:5].upper()}", "pn": "BP-001", "name": "BUMPER FRONT", "qty": 50, "prio": "High"},
        {"code": f"PICK-{uuid4().hex[:5].upper()}", "pn": "DR-102", "name": "DOOR HANDLE", "qty": 200, "prio": "Normal"},
    ]
    
    for d in dummies:
        new_ins = PickingInstruction(
            instruction_code=d["code"],
            picking_line_id=line_id,
            part_number=d["pn"],
            part_name=d["name"],
            quantity_target=d["qty"],
            priority=d["prio"]
        )
        db.add(new_ins)
    
    await db.commit()
    return {"message": "Dummy instructions created"}

# DELETE
@router.delete("/{id}")
async def delete_instruction(id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingInstruction).where(PickingInstruction.id == id)
    result = await db.execute(query)
    item = result.scalars().first()
    if item:
        await db.delete(item)
        await db.commit()
    return {"message": "Deleted"}
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from uuid import uuid4, UUID
from datetime import datetime

from app.database.db import get_db_session
from app.models.models import PackingInstruction, PackingLine
from app.schemas.packing_instruction import PackingInstructionCreate, PackingInstructionRead

router = APIRouter()

# GET ALL
@router.get("/", response_model=List[PackingInstructionRead])
async def get_instructions(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingInstruction).options(selectinload(PackingInstruction.packing_line)).order_by(PackingInstruction.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    instructions = result.scalars().all()
    
    # Inject line code manual untuk display
    for i in instructions:
        if i.packing_line:
            i.packing_line_code = i.packing_line.code
            
    return instructions

# CREATE
@router.post("/", response_model=PackingInstructionRead, status_code=201)
async def create_instruction(payload: PackingInstructionCreate, db: AsyncSession = Depends(get_db_session)):
    new_item = PackingInstruction(**payload.model_dump())
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    return new_item

# UPDATE STATUS (Start/Finish Packing)
@router.put("/{id}/status")
async def update_status(id: UUID, status: str, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingInstruction).where(PackingInstruction.id == id)
    result = await db.execute(query)
    item = result.scalars().first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Instruction not found")
        
    item.status = status
    if status == "Completed":
        item.completed_at = datetime.now()
        item.quantity_packed = item.quantity_target # Auto finish quantity
        
    await db.commit()
    return {"message": "Status updated"}

# DELETE
@router.delete("/{id}")
async def delete_instruction(id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingInstruction).where(PackingInstruction.id == id)
    result = await db.execute(query)
    item = result.scalars().first()
    if item:
        await db.delete(item)
        await db.commit()
    return {"message": "Deleted"}

# GENERATE DUMMY DATA
@router.post("/generate-dummy")
async def generate_dummy(db: AsyncSession = Depends(get_db_session)):
    # Ambil packing line random yg ada
    line_res = await db.execute(select(PackingLine))
    line = line_res.scalars().first()
    line_id = line.id if line else None
    
    dummies = [
        {"code": f"PACK-{uuid4().hex[:5].upper()}", "pn": "BOX-001", "name": "ENGINE KIT", "qty": 10, "box": "Pallet A"},
        {"code": f"PACK-{uuid4().hex[:5].upper()}", "pn": "BOX-002", "name": "WHEEL SET", "qty": 4, "box": "Carton XL"},
    ]
    
    for d in dummies:
        new_ins = PackingInstruction(
            instruction_code=d["code"],
            packing_line_id=line_id,
            part_number=d["pn"],
            part_name=d["name"],
            quantity_target=d["qty"],
            box_type=d["box"],
            priority="Normal"
        )
        db.add(new_ins)
    
    await db.commit()
    return {"message": "Dummy packing instructions created"}
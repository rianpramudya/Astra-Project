from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import PackingLine
from app.schemas.packing_status import PackingLineCreate, PackingLineRead, PackingLineUpdate 

router = APIRouter()

# CREATE
@router.post("/", response_model=PackingLineRead, status_code=status.HTTP_201_CREATED)
async def create_packing_line(payload: PackingLineCreate, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingLine).where(PackingLine.code == payload.code)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail=f"Packing Line code '{payload.code}' already exists.")

    new_item = PackingLine(**payload.model_dump())
    db.add(new_item)
    try:
        await db.commit()
        await db.refresh(new_item)
        return new_item
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# READ ALL
@router.get("/", response_model=List[PackingLineRead])
async def list_packing_lines(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingLine).offset(skip).limit(limit).order_by(PackingLine.category.asc(), PackingLine.name.asc())
    result = await db.execute(query)
    return result.scalars().all()

# READ ONE
@router.get("/{line_id}", response_model=PackingLineRead)
async def get_packing_line(line_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingLine).where(PackingLine.id == line_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Packing Line not found")
    return item

# UPDATE
@router.put("/{line_id}", response_model=PackingLineRead)
async def update_packing_line(line_id: UUID, payload: PackingLineUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingLine).where(PackingLine.id == line_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Packing Line not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)
    
    await db.commit()
    await db.refresh(item)
    return item

# DELETE
@router.delete("/{line_id}", status_code=204)
async def delete_packing_line(line_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(PackingLine).where(PackingLine.id == line_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Packing Line not found")
    
    await db.delete(item)
    await db.commit()
    return None

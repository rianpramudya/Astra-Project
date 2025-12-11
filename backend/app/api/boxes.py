from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Box 
from app.schemas.box import BoxCreate, BoxRead, BoxUpdate 

router = APIRouter()

# 1. CREATE Box
@router.post("/", response_model=BoxRead, status_code=status.HTTP_201_CREATED)
async def create_box(payload: BoxCreate, db: AsyncSession = Depends(get_db_session)):
    
    new_box = Box(**payload.model_dump()) # Mapping payload ke model Box
    
    db.add(new_box)
    try:
        await db.commit()
        await db.refresh(new_box)
        return new_box
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                            detail=f"Database Error: Failed to create box. Details: {str(e)}")

# 2. READ All Boxes (List)
@router.get("/", response_model=List[BoxRead])
async def list_boxes(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Box).offset(skip).limit(limit)
    result = await db.execute(query)
    boxes = result.scalars().all()
    return boxes

# 3. READ One Box (Detail)
@router.get("/{box_id}", response_model=BoxRead)
async def get_box(box_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Box).where(Box.id == box_id)
    result = await db.execute(query)
    box = result.scalars().first()
    
    if not box:
        raise HTTPException(status_code=404, detail="Box not found")
    return box

# 4. UPDATE Box
@router.put("/{box_id}", response_model=BoxRead)
async def update_box(box_id: UUID, payload: BoxUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Box).where(Box.id == box_id)
    result = await db.execute(query)
    box = result.scalars().first()

    if not box:
        raise HTTPException(status_code=404, detail="Box not found")

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        if hasattr(box, key):
            setattr(box, key, value)
    
    await db.commit()
    await db.refresh(box)
    return box

# 5. DELETE Box
@router.delete("/{box_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_box(box_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Box).where(Box.id == box_id)
    result = await db.execute(query)
    box = result.scalars().first()

    if not box:
        raise HTTPException(status_code=404, detail="Box not found")

    await db.delete(box)
    await db.commit()
    return None
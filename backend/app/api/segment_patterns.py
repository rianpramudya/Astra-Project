# app/api/segment_patterns.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import SegmentPattern
from app.schemas.segment_pattern import SegmentPatternCreate, SegmentPatternRead, SegmentPatternUpdate

router = APIRouter()

# CREATE
@router.post("/", response_model=SegmentPatternRead, status_code=status.HTTP_201_CREATED)
async def create_pattern(payload: SegmentPatternCreate, db: AsyncSession = Depends(get_db_session)):
    # Cek duplikasi nama
    query = select(SegmentPattern).where(SegmentPattern.name == payload.name)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail=f"Pattern with name '{payload.name}' already exists.")

    new_pattern = SegmentPattern(**payload.model_dump())
    db.add(new_pattern)
    try:
        await db.commit()
        await db.refresh(new_pattern)
        return new_pattern
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# READ ALL
@router.get("/", response_model=List[SegmentPatternRead])
async def list_patterns(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(SegmentPattern).offset(skip).limit(limit).order_by(SegmentPattern.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()

# READ ONE
@router.get("/{pattern_id}", response_model=SegmentPatternRead)
async def get_pattern(pattern_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(SegmentPattern).where(SegmentPattern.id == pattern_id)
    result = await db.execute(query)
    pattern = result.scalars().first()
    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")
    return pattern

# UPDATE
@router.put("/{pattern_id}", response_model=SegmentPatternRead)
async def update_pattern(pattern_id: UUID, payload: SegmentPatternUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(SegmentPattern).where(SegmentPattern.id == pattern_id)
    result = await db.execute(query)
    pattern = result.scalars().first()
    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(pattern, key, value)
    
    await db.commit()
    await db.refresh(pattern)
    return pattern

# DELETE
@router.delete("/{pattern_id}", status_code=204)
async def delete_pattern(pattern_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(SegmentPattern).where(SegmentPattern.id == pattern_id)
    result = await db.execute(query)
    pattern = result.scalars().first()
    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")
    
    await db.delete(pattern)
    await db.commit()
    return None

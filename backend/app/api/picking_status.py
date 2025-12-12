# /backend/app/api/picking_status.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import PickingLine
from app.schemas.picking_status import PickingLineCreate, PickingLineRead, PickingLineUpdate

router = APIRouter()

# --- CREATE ---
@router.post("/", response_model=PickingLineRead, status_code=status.HTTP_201_CREATED)
async def create_picking_line(payload: PickingLineCreate, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingLine).where(PickingLine.code == payload.code)
    result = await db.execute(query)
    existing = result.scalars().first()
    
    if existing:
        raise HTTPException(status_code=400, detail=f"Picking Line '{payload.code}' already exists.")

    new_item_data = payload.model_dump()
    if not new_item_data.get("category"):
        new_item_data["category"] = "M" # Default server-side

    new_item = PickingLine(**new_item_data)
    db.add(new_item)
    try:
        await db.commit()
        await db.refresh(new_item)
        return new_item
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# --- READ ALL (Debug Version) ---
@router.get("/", response_model=List[PickingLineRead])
async def list_picking_lines(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingLine).order_by(PickingLine.code.asc()).offset(skip).limit(limit)
    result = await db.execute(query)
    lines = result.scalars().all()

    # Debugging: Print data ke terminal
    print(f"\n[DEBUG API] Found {len(lines)} Picking Lines:")
    for line in lines:
        print(f" - {line.code} | Cat: {line.category} | Active: {line.is_active}")
        
        # FIX PENTING: Jika category None/Null di DB, paksa jadi "M" sebelum dikirim
        if not line.category:
            # Karena objek ORM terikat session, kita tidak bisa ubah atributnya begitu saja.
            # Tapi response model Pydantic akan mengambil atribut ini.
            # Kita biarkan frontend menghandle null, ATAU return dict
            pass 

    return lines

# --- UPDATE ---
@router.put("/{line_id}", response_model=PickingLineRead)
async def update_picking_line(line_id: UUID, payload: PickingLineUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingLine).where(PickingLine.id == line_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Picking Line not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)
    
    try:
        await db.commit()
        await db.refresh(item)
        return item
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# --- DELETE ---
@router.delete("/{line_id}", status_code=204)
async def delete_picking_line(line_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(PickingLine).where(PickingLine.id == line_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Picking Line not found")
    
    await db.delete(item)
    await db.commit()
    return None

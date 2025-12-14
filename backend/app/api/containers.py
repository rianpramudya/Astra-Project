# backend/app/api/containers.py

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Container, ContainerItem, ContainerBoxPlacement
from app.schemas.container import ContainerCreate, ContainerRead, ContainerUpdate

router = APIRouter()

# CREATE
@router.post("", response_model=ContainerRead, status_code=status.HTTP_201_CREATED)
async def create_container(payload: ContainerCreate, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.code == payload.code)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail=f"Container code '{payload.code}' exists.")
    new_container = Container(**payload.model_dump())
    db.add(new_container)
    try:
        await db.commit()
        await db.refresh(new_container)
        return new_container
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# READ ALL (OPTIMIZED)
@router.get("", response_model=List[ContainerRead])
async def list_containers(
    skip: int = 0, 
    limit: int = 100, 
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    mode: str = Query("live", description="Mode: 'live' for full stats, 'master' for basic info"),
    db: AsyncSession = Depends(get_db_session)
):
    # 1. Base Query
    query = select(Container)

    # 2. Apply Filters
    if search:
        query = query.where(Container.code.ilike(f"%{search}%"))
    if status_filter and status_filter != "All":
        query = query.where(Container.status == status_filter)

    # 3. Sorting & Pagination
    # Sorting berbeda tergantung kebutuhan
    if mode == "live":
        query = query.order_by(Container.updated_at.desc())
    else:
        query = query.order_by(Container.code.asc())
        
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    containers = result.scalars().all()
    
    # 4. Inject Dynamic Data (Hanya dijalankan jika mode 'live')
    if mode == "live":
        for c in containers:
            # A. Cari Active Arrangement (Plan)
            q_item = select(ContainerItem).where(ContainerItem.container_id == c.id).order_by(ContainerItem.created_at.desc()).options(
                selectinload(ContainerItem.pattern)
            ).limit(1)
            res_item = await db.execute(q_item)
            active_item = res_item.scalars().first()
            
            # B. Hitung Volume Real-time (Box Placements)
            q_boxes = select(ContainerBoxPlacement).where(ContainerBoxPlacement.container_id == c.id)
            res_boxes = await db.execute(q_boxes)
            boxes = res_boxes.scalars().all()
            
            # Hitung Volume (cm3 -> m3)
            # Default ke 0 jika inner dimension null/0 untuk menghindari division by zero error
            c_len = c.inner_length or 0
            c_wid = c.inner_width or 0
            c_hgt = c.inner_height or 0
            
            total_vol_cm3 = c_len * c_wid * c_hgt
            used_vol_cm3 = sum([b.length * b.width * b.height for b in boxes])
            
            c.volume_total = round(total_vol_cm3 / 1_000_000, 2) # Convert ke m3
            c.volume_used = round(used_vol_cm3 / 1_000_000, 2)   # Convert ke m3
            
            if total_vol_cm3 > 0:
                c.active_progress = round((used_vol_cm3 / total_vol_cm3) * 100, 1)
            else:
                c.active_progress = 0.0

            # C. Cari Last Activity
            if boxes:
                valid_dates = [b.created_at for b in boxes if b.created_at]
                if valid_dates:
                    c.last_activity = max(valid_dates)
                else:
                    c.last_activity = c.updated_at or c.created_at
            else:
                c.last_activity = c.updated_at or c.created_at

            # D. Mapping Data Arrangement
            if active_item:
                c.active_destination = active_item.destination
                c.active_pattern_name = active_item.pattern.name if active_item.pattern else "Unknown"
                c.active_segments = active_item.pattern.pattern_config if active_item.pattern else []
            else:
                c.active_destination = "-"
                c.active_pattern_name = "-"
                c.active_segments = []
    
    return containers

# READ ONE
@router.get("/{container_id}", response_model=ContainerRead)
async def get_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Container not found")
    return item

# UPDATE
@router.put("/{container_id}", response_model=ContainerRead)
async def update_container(container_id: UUID, payload: ContainerUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(container, key, value)
    
    await db.commit()
    await db.refresh(container)
    return container

# DELETE
@router.delete("/{container_id}", status_code=204)
async def delete_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    
    await db.delete(container)
    await db.commit()
    return None
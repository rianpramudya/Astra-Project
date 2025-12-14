# backend/app/api/containers.py

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
from uuid import UUID

from app.database.db import get_db_session
# Update Import Models: Menambahkan ContainerArrangement dan SegmentPattern
from app.models.models import (
    Container, 
    ContainerItem, 
    ContainerBoxPlacement, 
    ContainerArrangement, 
    SegmentPattern
)
from app.schemas.container import ContainerCreate, ContainerRead, ContainerUpdate

router = APIRouter()

# ==============================================================================
# 1. CREATE CONTAINER
# ==============================================================================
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

# ==============================================================================
# 2. LIST CONTAINERS (WITH LIVE MONITORING LOGIC)
# ==============================================================================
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

# ==============================================================================
# 3. GET SINGLE CONTAINER
# ==============================================================================
@router.get("/{container_id}", response_model=ContainerRead)
async def get_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Container not found")
    return item

# ==============================================================================
# 4. APPLY PATTERN (ENDPOINT BARU - PERBAIKAN UTAMA)
# ==============================================================================
@router.post("/{container_id}/apply-pattern", status_code=status.HTTP_200_OK)
async def apply_container_pattern(
    container_id: UUID,
    payload: dict, # Expects: {"pattern_id": "uuid..."}
    db: AsyncSession = Depends(get_db_session)
):
    """
    Endpoint untuk menerapkan Segment Pattern ke Container.
    Jika container belum punya ContainerItem, akan dibuatkan Arrangement dummy.
    """
    pattern_id = payload.get("pattern_id")
    if not pattern_id:
        raise HTTPException(status_code=400, detail="Pattern ID is required")

    # A. Cek Container
    container = await db.get(Container, container_id)
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")

    # B. Cek Pattern
    pattern = await db.get(SegmentPattern, pattern_id)
    if not pattern:
        raise HTTPException(status_code=404, detail="Pattern not found")

    # C. Cek apakah Container ini sudah punya 'ContainerItem' (Link ke Pattern)
    stmt = select(ContainerItem).where(ContainerItem.container_id == container_id).order_by(ContainerItem.created_at.desc()).limit(1)
    result = await db.execute(stmt)
    active_item = result.scalars().first()

    if active_item:
        # KASUS 1: Sudah ada item, kita update pattern-nya saja
        active_item.pattern_id = pattern_id
        await db.commit()
        return {"message": "Pattern updated successfully", "mode": "updated"}
    else:
        # KASUS 2: Container ini Idle/Kosong (belum masuk plan apapun)
        # Buatkan 'Arrangement' dummy/direct agar bisa menyimpan pattern
        
        # Cek apakah sudah ada Arrangement khusus "Direct Manual Assignment"
        stmt_arr = select(ContainerArrangement).where(ContainerArrangement.name == "Direct Manual Assignment").limit(1)
        res_arr = await db.execute(stmt_arr)
        direct_arrangement = res_arr.scalars().first()

        if not direct_arrangement:
            direct_arrangement = ContainerArrangement(
                name="Direct Manual Assignment",
                total_containers=0,
                total_destinations=1
            )
            db.add(direct_arrangement)
            await db.flush() # Flush untuk generate ID

        # Buat ContainerItem baru
        new_item = ContainerItem(
            arrangement_id=direct_arrangement.id,
            container_id=container_id,
            pattern_id=pattern_id,
            destination="Manual Set",
            renban_no="MANUAL",
            position=1
        )
        db.add(new_item)
        await db.commit()
        return {"message": "Pattern applied (New assignment created)", "mode": "created"}

# ==============================================================================
# 5. UPDATE CONTAINER
# ==============================================================================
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

# ==============================================================================
# 6. DELETE CONTAINER
# ==============================================================================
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
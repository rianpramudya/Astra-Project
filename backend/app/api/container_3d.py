# backend/app/api/container_3d.py

from uuid import UUID
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.database.db import get_db_session
from app.models.models import (
    Container, 
    Segment, 
    ContainerBoxPlacement, 
    Asset, 
    AssetStatus
)

router = APIRouter()


# ==================== PYDANTIC SCHEMAS ====================

class BoxPlacementCreate(BaseModel):
    container_id: str
    segment_id: Optional[str] = None
    asset_id: str
    x: float
    y: float
    z: float
    length: float
    width: float
    height: float
    rotation: str = "0"

class BoxPlacementUpdate(BaseModel):
    x: Optional[float] = None
    y: Optional[float] = None
    z: Optional[float] = None
    rotation: Optional[str] = None
    segment_id: Optional[str] = None


# =====================================================
# ENDPOINT 1: List Containers untuk Dropdown 3D View
# =====================================================

@router.get("/containers-for-3d")
async def get_containers_for_3d(db: AsyncSession = Depends(get_db_session)):
    """
    List semua container untuk dropdown 3D View.
    Return: [{ id, code, type, utilization }]
    """
    result = await db.execute(select(Container))
    containers = result.scalars().all()
    
    container_list = []
    for c in containers:
        # Hitung utilization dari placements
        place_result = await db.execute(
            select(ContainerBoxPlacement)
            .where(ContainerBoxPlacement.container_id == c.id)
        )
        placements = place_result.scalars().all()
        
        # Volume container (dalam CM3)
        total_vol = c.inner_length * c.inner_width * c.inner_height
        
        # Volume terpakai
        used_vol = sum([
            p.length * p.width * p.height for p in placements
        ])
        
        utilization = (used_vol / total_vol * 100) if total_vol > 0 else 0
        
        container_list.append({
            "id": str(c.id),
            "code": c.code,
            "type": c.type,
            "utilization": round(utilization, 1)
        })
    
    return container_list


# =====================================================
# ENDPOINT 2: Detail 3D View Container (dengan Boxes)
# =====================================================

@router.get("/{container_id}")
async def get_container_3d_view(
    container_id: UUID, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    API untuk 3D View: Return segments + box placements untuk render Three.js.
    Response format sesuai kebutuhan frontend:
    {
      "container": { id, code, inner_length, inner_width, inner_height },
      "container_id": "uuid",
      "segments": [{ id, name, fill_percentage }],
      "boxes": [{ placement_id, asset_id, segment_id, box_code, type, x, y, z, length, width, height }],
      "utilization": 78.5
    }
    """
    # 1. Load container
    result = await db.execute(
        select(Container).where(Container.id == container_id)
    )
    container = result.scalar_one_or_none()
    if not container:
        raise HTTPException(404, "Container not found")
    
    # 2. Load segments
    seg_result = await db.execute(
        select(Segment)
        .where(Segment.container_id == container_id)
        .order_by(Segment.name)
    )
    segments = seg_result.scalars().all()
    
    # 3. Load box placements dengan relasi asset
    place_result = await db.execute(
        select(ContainerBoxPlacement)
        .options(selectinload(ContainerBoxPlacement.asset))
        .where(ContainerBoxPlacement.container_id == container_id)
        .order_by(ContainerBoxPlacement.created_at)
    )
    placements = place_result.scalars().all()
    
    # 4. Format boxes untuk frontend
    boxes = []
    for p in placements:
        boxes.append({
            "placement_id": str(p.id),  # ← PENTING: untuk delete/update
            "asset_id": str(p.asset_id),
            "segment_id": str(p.segment_id) if p.segment_id else None,
            "box_code": p.asset.asset_tag if p.asset else "Unknown",
            "type": p.asset.meta_data.get("commodity", "Unknown") if (p.asset and p.asset.meta_data) else "Unknown",
            "x": p.x, 
            "y": p.y, 
            "z": p.z,
            "length": p.length, 
            "width": p.width, 
            "height": p.height,
            "rotation": p.rotation
        })
    
    # 5. Hitung utilization
    total_vol = container.inner_length * container.inner_width * container.inner_height
    used_vol = sum([b["length"] * b["width"] * b["height"] for b in boxes])
    utilization = (used_vol / total_vol * 100) if total_vol > 0 else 0
    
    return {
        "container": {
            "id": str(container.id),
            "code": container.code,
            "inner_length": container.inner_length,
            "inner_width": container.inner_width,
            "inner_height": container.inner_height
        },
        "container_id": str(container.id),
        "segments": [
            {
                "id": str(s.id), 
                "name": s.name, 
                "fill_percentage": round(s.fill_percentage, 1)
            }
            for s in segments
        ],
        "boxes": boxes,
        "utilization": round(utilization, 1)
    }


# =====================================================
# ENDPOINT 3: CREATE - Tambah Box Manual
# =====================================================

@router.post("/placements", status_code=201)
async def add_box_to_container(
    payload: BoxPlacementCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    ✅ CREATE: Tambah box manual ke container
    """
    try:
        # Validasi container exists
        stmt = select(Container).where(Container.id == payload.container_id)
        result = await db.execute(stmt)
        container = result.scalar_one_or_none()
        if not container:
            raise HTTPException(status_code=404, detail="Container not found")
        
        # Validasi asset exists
        stmt = select(Asset).where(Asset.id == payload.asset_id)
        result = await db.execute(stmt)
        asset = result.scalar_one_or_none()
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")
        
        # Auto-assign segment jika tidak ada
        segment_id = payload.segment_id
        if not segment_id:
            # Cari segment berdasarkan posisi X
            stmt = select(Segment).where(
                Segment.container_id == payload.container_id
            ).order_by(Segment.name)
            result = await db.execute(stmt)
            segments = result.scalars().all()
            
            if segments:
                # Hitung segment index berdasarkan posisi X
                container_length = container.inner_length
                segment_width = container_length / len(segments)
                segment_index = min(int(payload.x / segment_width), len(segments) - 1)
                segment_id = segments[segment_index].id
        
        # Buat placement baru
        new_placement = ContainerBoxPlacement(
            container_id=payload.container_id,
            segment_id=segment_id,
            asset_id=payload.asset_id,
            x=payload.x,
            y=payload.y,
            z=payload.z,
            length=payload.length,
            width=payload.width,
            height=payload.height,
            rotation=payload.rotation,
            meta_data={"manual_entry": True, "created_at": datetime.now().isoformat()}
        )
        
        db.add(new_placement)
        await db.commit()
        await db.refresh(new_placement)
        
        return {
            "success": True,
            "message": "Box added successfully",
            "placement_id": str(new_placement.id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# ENDPOINT 4: UPDATE - Edit Posisi Box
# =====================================================

@router.put("/placements/{placement_id}")
async def update_box_position(
    placement_id: UUID,
    payload: BoxPlacementUpdate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    ✅ UPDATE: Edit posisi/rotasi box
    """
    try:
        stmt = select(ContainerBoxPlacement).where(ContainerBoxPlacement.id == placement_id)
        result = await db.execute(stmt)
        placement = result.scalar_one_or_none()
        
        if not placement:
            raise HTTPException(status_code=404, detail="Placement not found")
        
        # Update fields yang dikirim
        if payload.x is not None:
            placement.x = payload.x
        if payload.y is not None:
            placement.y = payload.y
        if payload.z is not None:
            placement.z = payload.z
        if payload.rotation is not None:
            placement.rotation = payload.rotation
        if payload.segment_id is not None:
            placement.segment_id = payload.segment_id
        
        # Update metadata
        current_meta = placement.meta_data or {}
        placement.meta_data = {
            **current_meta,
            "last_updated": datetime.now().isoformat(),
            "manual_edit": True
        }
        
        await db.commit()
        await db.refresh(placement)
        
        return {
            "success": True,
            "message": "Box updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# ENDPOINT 5: DELETE - Hapus Box
# =====================================================

@router.delete("/placements/{placement_id}")
async def delete_box_from_container(
    placement_id: UUID,
    db: AsyncSession = Depends(get_db_session)
):
    """
    ✅ DELETE: Hapus box dari container
    """
    try:
        stmt = select(ContainerBoxPlacement).where(ContainerBoxPlacement.id == placement_id)
        result = await db.execute(stmt)
        placement = result.scalar_one_or_none()
        
        if not placement:
            raise HTTPException(status_code=404, detail="Placement not found")
        
        await db.delete(placement)
        await db.commit()
        
        return {
            "success": True,
            "message": "Box deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# ENDPOINT 6: GET Available Assets (untuk dropdown)
# =====================================================

@router.get("/assets/available")
async def get_available_assets(
    skip: int = 0,
    limit: int = 50,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    ✅ GET: List asset yang bisa ditambahkan ke container
    Query params:
    - skip: offset pagination
    - limit: max results
    - search: filter by asset_tag or name
    """
    try:
        stmt = select(Asset).where(Asset.status == AssetStatus.registered)
        
        if search:
            stmt = stmt.where(
                or_(
                    Asset.asset_tag.ilike(f"%{search}%"),
                    Asset.name.ilike(f"%{search}%")
                )
            )
        
        stmt = stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        assets = result.scalars().all()
        
        return [
            {
                "id": str(a.id),
                "asset_tag": a.asset_tag,
                "name": a.name,
                "length": a.length,
                "width": a.width,
                "height": a.height,
                "weight": a.weight,
                "type": a.meta_data.get("commodity", "Unknown") if a.meta_data else "Unknown"
            }
            for a in assets
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

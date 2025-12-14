# backend/app/api/container_3d.py

from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional, List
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
    AssetStatus,
    ContainerItem,    # ✅ PENTING: Untuk cek Pattern yang dipakai
    SegmentPattern    # ✅ PENTING: Untuk baca config segmen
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
# ENDPOINT 2: Detail 3D View (LOGIC BARU & DINAMIS)
# =====================================================

@router.get("/{container_id}")
async def get_container_3d_view(
    container_id: UUID, 
    db: AsyncSession = Depends(get_db_session)
):
    """
    API untuk 3D View.
    """
    # 1. Load container
    result = await db.execute(select(Container).where(Container.id == container_id))
    container = result.scalar_one_or_none()
    if not container:
        raise HTTPException(404, "Container not found")

    # 2. Cari Pattern via ContainerItem
    item_query = select(ContainerItem).options(
        selectinload(ContainerItem.pattern)
    ).where(ContainerItem.container_id == container_id)
    
    item_res = await db.execute(item_query)
    container_item = item_res.scalars().first()
    
    # Config Default
    active_segments_config = [] # Kosongkan dulu
    pattern_name = "No Pattern Assigned"
    
    if container_item and container_item.pattern:
        pattern = container_item.pattern
        pattern_name = pattern.name
        raw_config = pattern.pattern_config 
        if raw_config:
            active_segments_config = [c for c in raw_config] # Ambil SEMUA termasuk yang kosong/strip

    # Fallback jika tidak ada pattern atau config kosong -> Default 7 Segmen "A" s/d "G"
    # Agar sesuai dengan logika simulasi yang membagi rata 7 segmen
    if not active_segments_config or len(active_segments_config) == 0:
        active_segments_config = ["Full"] # Atau ["-", "-", "-", "-", "-", "-", "-"]
        # TAPI LEBIH BAIK KITA PAKSA 7 SEGMEN AGAR KONSISTEN DENGAN SIMULASI
        num_segments = 7
    else:
        num_segments = len(active_segments_config) 
        # Jika user definisikan < 7 di config, simulasi mungkin tetap pakai 7.
        # Mari kita asumsikan simulasi selalu pakai 7 segmen jika pattern aktif.
        if num_segments < 7: num_segments = 7

    segment_length = container.inner_length / num_segments
    
    virtual_segments = []
    for idx in range(num_segments):
        # Ambil nama config jika ada, jika tidak pakai huruf A-G
        seg_name_config = active_segments_config[idx] if idx < len(active_segments_config) else "-"
        # Nama Label: "A (M1)" atau "B (-)"
        label_char = chr(65 + idx) # A, B, C...
        
        display_name = f"{label_char} ({seg_name_config})" if seg_name_config and seg_name_config != "-" else label_char

        # ID harus unik per segmen
        seg_id = f"seg-{container_id}-{idx}" 
        
        virtual_segments.append({
            "id": seg_id,
            "index": idx,
            "name": display_name,
            "start_x": idx * segment_length,
            "end_x": (idx + 1) * segment_length,
            "used_volume": 0.0,
            "total_volume": segment_length * container.inner_width * container.inner_height
        })

    # 4. Load Box Placements
    place_result = await db.execute(
        select(ContainerBoxPlacement)
        .options(selectinload(ContainerBoxPlacement.asset))
        .where(ContainerBoxPlacement.container_id == container_id)
        .order_by(ContainerBoxPlacement.x)
    )
    placements = place_result.scalars().all()
    
    boxes_formatted = []
    
    # 5. Mapping Box ke Virtual Segment (STRICT METADATA)
    for p in placements:
        box_mid_x = p.x + (p.length / 2)
        box_vol = p.length * p.width * p.height
        
        assigned_seg_id = None
        
        # --- LOGIKA BARU: PRIORITAS MUTLAK PADA METADATA ---
        # Kita baca data 'intended_segment' yang disimpan saat simulasi
        intended = p.meta_data.get("intended_segment", "") if p.meta_data else ""
        
        if intended: 
            # Parse "Segment C" atau "C" -> Index 2
            # Ambil karakter huruf terakhir
            char = intended.strip().upper()[-1]
            if 'A' <= char <= 'Z':
                idx = ord(char) - ord('A')
                if 0 <= idx < len(virtual_segments):
                    target_seg = virtual_segments[idx]
                    
                    # KITA PAKSA ASSIGN KE SEGMEN ASLINYA
                    # Walaupun posisinya ada di ujung dunia (overflow)
                    assigned_seg_id = target_seg["id"]
                    
                    # Tambahkan volume usage ke segmen ASLINYA
                    target_seg["used_volume"] += box_vol 

        # --- FALLBACK: Geometris (Hanya jika metadata tidak ada) ---
        if not assigned_seg_id:
            for seg in virtual_segments:
                if (seg["start_x"] - 0.1) <= box_mid_x < (seg["end_x"] + 0.1):
                    assigned_seg_id = seg["id"]
                    seg["used_volume"] += box_vol
                    break
            
            # Fallback Terakhir
            if not assigned_seg_id and virtual_segments:
                if box_mid_x >= virtual_segments[-1]["end_x"]:
                     assigned_seg_id = virtual_segments[-1]["id"]
                     virtual_segments[-1]["used_volume"] += box_vol

        boxes_formatted.append({
            "placement_id": str(p.id),
            "asset_id": str(p.asset_id),
            "segment_id": assigned_seg_id, # ID ini sekarang sesuai Plan, bukan Posisi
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

    # 6. Format Output Segmen
    final_segments = []
    total_used_all = 0
    
    for seg in virtual_segments:
        total_used_all += seg["used_volume"]
        fill_pct = (seg["used_volume"] / seg["total_volume"] * 100) if seg["total_volume"] > 0 else 0
        
        final_segments.append({
            "id": seg["id"],
            "name": seg["name"],
            "fill_percentage": round(fill_pct, 1),
            "weight_balance": 0 
        })

    cont_vol = container.inner_length * container.inner_width * container.inner_height
    cont_util = (total_used_all / cont_vol * 100) if cont_vol > 0 else 0

    return {
        "container": {
            "id": str(container.id),
            "code": container.code,
            "inner_length": container.inner_length,
            "inner_width": container.inner_width,
            "inner_height": container.inner_height,
            "pattern_name": pattern_name 
        },
        "container_id": str(container.id),
        "segments": final_segments,
        "boxes": boxes_formatted,
        "utilization": round(cont_util, 1)
    }


# =====================================================
# ENDPOINT 3: CREATE BOX (Manual)
# =====================================================

@router.post("/placements", status_code=201)
async def add_box_to_container(
    payload: BoxPlacementCreate,
    db: AsyncSession = Depends(get_db_session)
):
    try:
        # Validasi Container & Asset
        container = await db.get(Container, payload.container_id)
        if not container: raise HTTPException(404, "Container not found")
        
        asset = await db.get(Asset, payload.asset_id)
        if not asset: raise HTTPException(404, "Asset not found")
        
        # Kita simpan tanpa segment_id di DB, karena segment dihitung dinamis saat GET
        new_placement = ContainerBoxPlacement(
            container_id=payload.container_id,
            segment_id=None, 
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
        
        return {"success": True, "message": "Box added", "placement_id": str(new_placement.id)}
    except Exception as e:
        await db.rollback()
        raise HTTPException(500, str(e))


# =====================================================
# ENDPOINT 4: UPDATE BOX
# =====================================================

@router.put("/placements/{placement_id}")
async def update_box_position(
    placement_id: UUID,
    payload: BoxPlacementUpdate,
    db: AsyncSession = Depends(get_db_session)
):
    try:
        placement = await db.get(ContainerBoxPlacement, placement_id)
        if not placement: raise HTTPException(404, "Placement not found")
        
        if payload.x is not None: placement.x = payload.x
        if payload.y is not None: placement.y = payload.y
        if payload.z is not None: placement.z = payload.z
        if payload.rotation is not None: placement.rotation = payload.rotation
        
        await db.commit()
        return {"success": True, "message": "Box updated"}
    except Exception as e:
        await db.rollback()
        raise HTTPException(500, str(e))


# =====================================================
# ENDPOINT 5: DELETE BOX
# =====================================================

@router.delete("/placements/{placement_id}")
async def delete_box_from_container(
    placement_id: UUID, 
    db: AsyncSession = Depends(get_db_session)
):
    try:
        placement = await db.get(ContainerBoxPlacement, placement_id)
        if not placement: raise HTTPException(404, "Placement not found")
        
        await db.delete(placement)
        await db.commit()
        return {"success": True, "message": "Box deleted"}
    except Exception as e:
        await db.rollback()
        raise HTTPException(500, str(e))


# =====================================================
# ENDPOINT 6: ASSETS AVAILABLE
# =====================================================

@router.get("/assets/available")
async def get_available_assets(
    skip: int = 0, 
    limit: int = 50, 
    search: Optional[str] = None, 
    db: AsyncSession = Depends(get_db_session)
):
    stmt = select(Asset).where(Asset.status == AssetStatus.registered)
    if search:
        stmt = stmt.where(or_(
            Asset.asset_tag.ilike(f"%{search}%"),
            Asset.name.ilike(f"%{search}%")
        ))
    
    result = await db.execute(stmt.offset(skip).limit(limit))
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
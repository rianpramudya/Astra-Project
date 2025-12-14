# backend/app/api/simulation_3d.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from sqlalchemy.orm import selectinload
from typing import List
from uuid import UUID, uuid4
from pydantic import BaseModel
from datetime import datetime
import json

from app.database.db import get_db_session
from app.models.models import (
    ContainerArrangement, 
    ContainerItem, 
    ItemMapping, 
    Asset,
    ContainerSimulationPart,
    ContainerBoxPlacement,
    Container,
    Segment,
    SimulationRunLog # ✅ MODEL BARU (Pastikan sudah ada di models.py)
)
from app.schemas.simulation_3d import ArrangementCreate, ArrangementRead

router = APIRouter()

# ==========================================
# --- 1. CREATE NEW ARRANGEMENT (POST) ---
# ==========================================
@router.post("/", response_model=ArrangementRead, status_code=status.HTTP_201_CREATED)
async def create_arrangement(payload: ArrangementCreate, db: AsyncSession = Depends(get_db_session)):
    # 1. Buat Header
    new_arr = ContainerArrangement(
        name=payload.name,
        total_containers=len(payload.items),
        total_destinations=len(set([i.destination for i in payload.items])) 
    )
    db.add(new_arr)
    await db.flush() 

    # 2. Buat Items & Parts
    for item_data in payload.items:
        item_dict = item_data.model_dump()
        parts_data = item_dict.pop("simulation_parts", [])
        
        new_item = ContainerItem(arrangement_id=new_arr.id, **item_dict)
        db.add(new_item)
        await db.flush()
        
        for part in parts_data:
            new_part = ContainerSimulationPart(
                container_item_id=new_item.id,
                asset_id=part['asset_id'],
                target_segment=part['target_segment'],
                quantity=part['quantity'],
                priority=part.get('priority', 0),
                meta_data={"added_by": "form_create"}
            )
            db.add(new_part)
    
    await db.commit()
    return await get_arrangement_by_id(new_arr.id, db)


# ==========================================
# --- 2. GET ALL ARRANGEMENTS (GET) ---
# ==========================================
@router.get("/", response_model=List[ArrangementRead])
async def list_arrangements(db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerArrangement).order_by(ContainerArrangement.created_at.desc()).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.pattern),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.simulation_parts).selectinload(ContainerSimulationPart.asset)
    )
    result = await db.execute(query)
    arrs = result.scalars().all()
    
    for arr in arrs:
        for item in arr.items:
            item.container_code = item.container.code if item.container else None
            item.pattern_name = item.pattern.name if item.pattern else None
            
    return arrs


# ==========================================
# --- 3. GET SINGLE ARRANGEMENT (GET) ---
# ==========================================
@router.get("/{arrangement_id}", response_model=ArrangementRead)
async def get_arrangement(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    arr = await get_arrangement_by_id(arrangement_id, db)
    if not arr:
        raise HTTPException(status_code=404, detail="Arrangement not found")
    return arr


# ==========================================
# --- 4. UPDATE ARRANGEMENT (PUT) ---
# ==========================================
@router.put("/{arrangement_id}", response_model=ArrangementRead)
async def update_arrangement(arrangement_id: UUID, payload: ArrangementCreate, db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id)
    result = await db.execute(query)
    existing_arr = result.scalars().first()
    
    if not existing_arr:
        raise HTTPException(status_code=404, detail="Plan not found")

    existing_arr.name = payload.name
    existing_arr.total_containers = len(payload.items)
    existing_arr.total_destinations = len(set([i.destination for i in payload.items]))

    # Hapus Items Lama
    old_items_query = select(ContainerItem.id).where(ContainerItem.arrangement_id == arrangement_id)
    old_items_res = await db.execute(old_items_query)
    old_item_ids = old_items_res.scalars().all()
    
    if old_item_ids:
        await db.execute(delete(ContainerSimulationPart).where(ContainerSimulationPart.container_item_id.in_(old_item_ids)))
    
    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    
    # Masukkan Items Baru
    for item_data in payload.items:
        item_dict = item_data.model_dump()
        parts_data = item_dict.pop("simulation_parts", [])
        
        new_item = ContainerItem(arrangement_id=arrangement_id, **item_dict)
        db.add(new_item)
        await db.flush()
        
        for part in parts_data:
            new_part = ContainerSimulationPart(
                container_item_id=new_item.id,
                asset_id=part['asset_id'],
                target_segment=part['target_segment'],
                quantity=part['quantity'],
                priority=part.get('priority', 0),
                meta_data={"added_by": "form_update"}
            )
            db.add(new_part)

    await db.commit()
    return await get_arrangement_by_id(arrangement_id, db)


# ==========================================
# --- 5. DELETE ARRANGEMENT (DELETE) ---
# ==========================================
@router.delete("/{arrangement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_arrangement(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id).options(
        selectinload(ContainerArrangement.items)
    )
    result = await db.execute(query)
    existing_arr = result.scalars().first()
    
    if not existing_arr:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # Hapus Data Relasi & Hasil Simulasi
    for item in existing_arr.items:
        if item.container_id:
            await db.execute(delete(ContainerBoxPlacement).where(ContainerBoxPlacement.container_id == item.container_id))

    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    await db.execute(delete(ItemMapping).where(ItemMapping.arrangement_id == arrangement_id))
    
    # Hapus juga log history terkait plan ini (Agar bersih)
    await db.execute(delete(SimulationRunLog).where(SimulationRunLog.arrangement_id == arrangement_id))

    await db.delete(existing_arr)
    await db.commit()
    return None


# ==========================================
# --- 6. RUN SIMULATION & SAVE LOG ---
# ==========================================

class SimulationItemInput(BaseModel):
    part_id: UUID
    quantity: int

class SimulationInput(BaseModel):
    items: List[SimulationItemInput]

@router.post("/{arrangement_id}/run", status_code=status.HTTP_201_CREATED)
async def run_simulation_logic(
    arrangement_id: UUID, 
    payload: SimulationInput, 
    db: AsyncSession = Depends(get_db_session)
):
    start_time = datetime.now() # ✅ Mulai timer

    # 1. Ambil Data
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.pattern),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.simulation_parts)
    )
    result = await db.execute(query)
    plan = result.scalars().first()
    
    if not plan or not plan.items:
        raise HTTPException(status_code=404, detail="Plan not found")

    container_item = plan.items[0]
    physical_container_id = container_item.container_id
    pattern = container_item.pattern
    
    if not physical_container_id:
        raise HTTPException(status_code=400, detail="Plan belum dihubungkan ke Container Fisik.")

    # 2. Ambil Dimensi
    cont_res = await db.execute(select(Container).where(Container.id == physical_container_id))
    container = cont_res.scalars().first()
    CONT_L, CONT_W, CONT_H = container.inner_length, container.inner_width - 2, container.inner_height - 2

    # 3. Hitung Segmen
    num_segments = 7 
    if pattern and pattern.pattern_config:
        clean_conf = [c for c in pattern.pattern_config if c and c not in ["-", ""]]
        if clean_conf: num_segments = 7 
    segment_length = CONT_L / num_segments
    
    def get_segment_index(seg_char: str):
        if not seg_char: return 0
        char = seg_char.strip().upper()[-1] 
        if 'A' <= char <= 'Z': return ord(char) - ord('A')
        return 0

    # 4. Grouping Parts
    db_parts = container_item.simulation_parts
    parts_by_segment = {}
    used_segments_indices = set()
    
    for part in db_parts:
        seg_idx = get_segment_index(part.target_segment)
        if seg_idx >= num_segments: seg_idx = num_segments - 1
        
        if seg_idx not in parts_by_segment: parts_by_segment[seg_idx] = []
        parts_by_segment[seg_idx].append(part)
        used_segments_indices.add(seg_idx)

    # 5. Reset Placement
    await db.execute(delete(ContainerBoxPlacement).where(ContainerBoxPlacement.container_id == physical_container_id))
    
    total_processed = 0
    skipped_items = [] 
    global_max_x = 0.0

    # 6. Stacking Loop
    for seg_idx in range(num_segments):
        IDEAL_START_X = seg_idx * segment_length
        curr_x = max(IDEAL_START_X, global_max_x)
        curr_y = 0.0
        curr_z = 0.0
        
        if seg_idx not in parts_by_segment:
            global_max_x = max(global_max_x, curr_x)
            continue
            
        parts_in_seg = parts_by_segment[seg_idx]
        
        for part in parts_in_seg:
            asset = await db.get(Asset, part.asset_id)
            if not asset: continue
            
            qty = part.quantity
            loaded_count = 0 
            
            for _ in range(qty):
                if curr_z + asset.width > CONT_W:
                    curr_z = 0
                    curr_y += asset.height
                if curr_y + asset.height > CONT_H:
                    curr_y = 0
                    curr_z = 0
                    curr_x += asset.length
                
                if curr_x + asset.length > CONT_L: break 
                
                placement = ContainerBoxPlacement(
                    container_id=physical_container_id,
                    segment_id=None,
                    asset_id=asset.id,
                    x=curr_x, y=curr_y, z=curr_z,
                    length=asset.length, width=asset.width, height=asset.height,
                    rotation="0",
                    meta_data={
                        "type": asset.meta_data.get("commodity", "General"),
                        "intended_segment": part.target_segment 
                    }
                )
                db.add(placement)
                total_processed += 1
                loaded_count += 1
                curr_z += asset.width
                global_max_x = max(global_max_x, curr_x + asset.length)

            if loaded_count < qty:
                failed_qty = qty - loaded_count
                
                # Cari Segmen Kosong untuk rekomendasi
                empty_seg_names = []
                for i in range(num_segments):
                    seg_start = i * segment_length
                    if i not in used_segments_indices and seg_start >= (global_max_x - 10):
                        empty_seg_names.append(chr(65+i))
                
                recommendation = ""
                if empty_seg_names:
                    recommendation = f"Split remaining {failed_qty} pcs to empty Segment: {', '.join(empty_seg_names)}"
                elif failed_qty == qty:
                    recommendation = "Container completely full."
                else:
                    recommendation = f"Reduce quantity to {loaded_count}."

                skipped_items.append({
                    "part_name": asset.name,
                    "target_segment": part.target_segment,
                    "requested_qty": qty,
                    "loaded_qty": loaded_count,
                    "failed_qty": failed_qty,
                    "recommendation": recommendation
                })

        global_max_x += 5.0 

    # ✅ 7. SIMPAN LOG HISTORY (Logic Baru)
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds() * 1000 # ms

    run_status = "Success"
    if len(skipped_items) > 0:
        run_status = "Partial Warning"
    
    new_log = SimulationRunLog(
        arrangement_id=arrangement_id,
        triggered_by="Super Admin",
        status=run_status,
        total_items=total_processed + sum(item['failed_qty'] for item in skipped_items),
        success_items=total_processed,
        failed_items=sum(item['failed_qty'] for item in skipped_items),
        execution_time_ms=duration,
        log_message=json.dumps(skipped_items) if skipped_items else "All items loaded successfully."
    )
    db.add(new_log)

    await db.commit() # Commit Placement + Log
    
    return {
        "message": "Simulation completed.",
        "success": len(skipped_items) == 0,
        "container_code": container.code,
        "total_items_processed": total_processed,
        "skipped_items": skipped_items
    }


# ==========================================
# ✅ 8. NEW ENDPOINT: GET SIMULATION HISTORY LOGS
# ==========================================

class SimulationLogRead(BaseModel):
    id: UUID
    arrangement_name: str
    timestamp: datetime
    status: str
    total_items: int
    success_items: int
    failed_items: int
    execution_time: float
    
    class Config:
        from_attributes = True

@router.get("/logs/history", response_model=List[SimulationLogRead])
async def get_simulation_history(db: AsyncSession = Depends(get_db_session)):
    query = select(SimulationRunLog).order_by(SimulationRunLog.created_at.desc()).options(
        selectinload(SimulationRunLog.arrangement)
    )
    result = await db.execute(query)
    logs = result.scalars().all()
    
    response = []
    for log in logs:
        response.append({
            "id": log.id,
            "arrangement_name": log.arrangement.name if log.arrangement else "Unknown Plan",
            "timestamp": log.created_at,
            "status": log.status,
            "total_items": log.total_items,
            "success_items": log.success_items,
            "failed_items": log.failed_items,
            "execution_time": log.execution_time_ms
        })
    return response


# ==========================================
# ✅ PART ASSIGNMENT ENDPOINTS
# ==========================================

class SimulationPartCreate(BaseModel):
    asset_id: UUID
    target_segment: str = "A"
    quantity: int = 1
    priority: int = 0

class SimulationPartRead(BaseModel):
    id: UUID
    container_item_id: UUID
    asset_id: UUID
    target_segment: str
    quantity: int
    priority: int
    asset_tag: str | None = None
    asset_name: str | None = None
    asset_dimensions: str | None = None
    class Config:
        from_attributes = True

@router.post("/items/{item_id}/parts", response_model=SimulationPartRead, status_code=status.HTTP_201_CREATED)
async def add_part_to_container_item(item_id: UUID, payload: SimulationPartCreate, db: AsyncSession = Depends(get_db_session)):
    item = await db.get(ContainerItem, item_id)
    if not item: raise HTTPException(404, "Container item not found")
    asset = await db.get(Asset, payload.asset_id)
    if not asset: raise HTTPException(404, "Asset not found")
    
    new_part = ContainerSimulationPart(
        container_item_id=item_id,
        asset_id=payload.asset_id,
        target_segment=payload.target_segment.upper(),
        quantity=payload.quantity,
        priority=payload.priority,
        meta_data={"added_by": "manual"}
    )
    db.add(new_part)
    await db.commit()
    await db.refresh(new_part)
    return SimulationPartRead(
        id=new_part.id, container_item_id=new_part.container_item_id, asset_id=new_part.asset_id,
        target_segment=new_part.target_segment, quantity=new_part.quantity, priority=new_part.priority,
        asset_tag=asset.asset_tag, asset_name=asset.name, asset_dimensions=f"{asset.length}x{asset.width}x{asset.height}"
    )

@router.get("/items/{item_id}/parts", response_model=List[SimulationPartRead])
async def get_parts_in_container_item(item_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerSimulationPart).where(ContainerSimulationPart.container_item_id == item_id).options(selectinload(ContainerSimulationPart.asset))
    result = await db.execute(query)
    parts = result.scalars().all()
    return [SimulationPartRead(
        id=p.id, container_item_id=p.container_item_id, asset_id=p.asset_id,
        target_segment=p.target_segment, quantity=p.quantity, priority=p.priority,
        asset_tag=p.asset.asset_tag if p.asset else None, asset_name=p.asset.name if p.asset else None,
        asset_dimensions=f"{p.asset.length}x{p.asset.width}x{p.asset.height}" if p.asset else None
    ) for p in parts]

@router.delete("/parts/{part_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_part_assignment(part_id: UUID, db: AsyncSession = Depends(get_db_session)):
    part = await db.get(ContainerSimulationPart, part_id)
    if not part: raise HTTPException(404, "Part not found")
    await db.delete(part)
    await db.commit()
    return None

async def get_arrangement_by_id(arr_id: UUID, db: AsyncSession):
    query = select(ContainerArrangement).where(ContainerArrangement.id == arr_id).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.pattern),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.simulation_parts).selectinload(ContainerSimulationPart.asset)
    )
    result = await db.execute(query)
    arr_loaded = result.scalars().first()
    
    if arr_loaded:
        for item in arr_loaded.items:
            item.container_code = item.container.code if item.container else None
            item.pattern_name = item.pattern.name if item.pattern else None
            
    return arr_loaded
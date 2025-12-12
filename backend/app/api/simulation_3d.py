# backend/app/api/simulation_3d.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from sqlalchemy.orm import selectinload
from typing import List
from uuid import UUID, uuid4 # Tambahkan uuid4
from pydantic import BaseModel # Tambahkan BaseModel

from app.database.db import get_db_session
# Tambahkan ItemMapping dan Asset ke import models
from app.models.models import ContainerArrangement, ContainerItem, ItemMapping, Asset
from app.schemas.simulation_3d import ArrangementCreate, ArrangementRead

router = APIRouter()

# --- 1. CREATE NEW ARRANGEMENT (POST) ---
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

    # 2. Buat Items
    for item_data in payload.items:
        data = item_data.model_dump()
        new_item = ContainerItem(
            arrangement_id=new_arr.id,
            **data 
        )
        db.add(new_item)
    
    await db.commit()
    
    # 3. Reload & Return
    return await get_arrangement_by_id(new_arr.id, db)


# --- 2. GET ALL ARRANGEMENTS (GET) ---
@router.get("/", response_model=List[ArrangementRead])
async def list_arrangements(db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerArrangement).order_by(ContainerArrangement.created_at.desc()).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.pattern)
    )
    result = await db.execute(query)
    arrs = result.scalars().all()
    
    # Inject Display Names manually
    for arr in arrs:
        for item in arr.items:
            item.container_code = item.container.code if item.container else None
            item.pattern_name = item.pattern.name if item.pattern else None
            
    return arrs


# --- 3. GET SINGLE ARRANGEMENT (GET) ---
@router.get("/{arrangement_id}", response_model=ArrangementRead)
async def get_arrangement(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    arr = await get_arrangement_by_id(arrangement_id, db)
    if not arr:
        raise HTTPException(status_code=404, detail="Arrangement not found")
    return arr


# --- 4. UPDATE ARRANGEMENT (PUT) ---
@router.put("/{arrangement_id}", response_model=ArrangementRead)
async def update_arrangement(arrangement_id: UUID, payload: ArrangementCreate, db: AsyncSession = Depends(get_db_session)):
    # 1. Cek Data Lama
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id)
    result = await db.execute(query)
    existing_arr = result.scalars().first()
    
    if not existing_arr:
        raise HTTPException(status_code=404, detail="Plan not found")

    # 2. Update Header/Parent info
    existing_arr.name = payload.name
    existing_arr.total_containers = len(payload.items)
    existing_arr.total_destinations = len(set([i.destination for i in payload.items]))

    # 3. Strategi Update Items: Hapus Semua Items Lama, Masukkan Items Baru (Full Replace)
    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    
    # 4. Masukkan Items Baru
    for item_data in payload.items:
        data = item_data.model_dump()
        new_item = ContainerItem(
            arrangement_id=arrangement_id,
            **data 
        )
        db.add(new_item)

    await db.commit()
    
    # 5. Reload data untuk response
    return await get_arrangement_by_id(arrangement_id, db)


# --- 5. DELETE ARRANGEMENT (DELETE) ---
@router.delete("/{arrangement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_arrangement(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    # 1. Cek Data
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id)
    result = await db.execute(query)
    existing_arr = result.scalars().first()
    
    if not existing_arr:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # 2. Hapus Data Items dulu
    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    
    # 3. Hapus ItemMapping (History) jika ada, agar bersih
    await db.execute(delete(ItemMapping).where(ItemMapping.arrangement_id == arrangement_id))

    # 4. Hapus Parent
    await db.delete(existing_arr)
    await db.commit()
    return None


# ==========================================
# --- 6. RUN SIMULATION (LOGIC BARU) ---
# ==========================================

# Schema input khusus untuk endpoint ini (Inline agar praktis)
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
    # 1. Cek Rencana Ada atau Tidak
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id)
    result = await db.execute(query)
    plan = result.scalars().first()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    # 2. Hapus Mapping Lama (Reset jika simulasi dijalankan ulang pada plan yang sama)
    await db.execute(delete(ItemMapping).where(ItemMapping.arrangement_id == arrangement_id))
    
    # 3. Loop Item yang dikirim dari Frontend
    processed_count = 0
    
    for item_input in payload.items:
        # Ambil detail part dari database Assets berdasarkan ID yang dikirim
        asset_query = select(Asset).where(Asset.id == item_input.part_id)
        asset_res = await db.execute(asset_query)
        asset = asset_res.scalars().first()
        
        if asset:
            # Simpan ke ItemMapping (History)
            # Logic: Ini simulasi sederhana mapping item ke container
            new_mapping = ItemMapping(
                arrangement_id=arrangement_id,
                container_number=f"CONT-{plan.name or 'AUTO'}", # Simulasi nama container
                box_id=f"BOX-{uuid4().hex[:6].upper()}",        # Generate dummy Box ID
                part_number=asset.sku or "UNKNOWN",             # Pastikan Asset punya SKU
                part_name=asset.name,
                quantity=item_input.quantity,
                position_x=0, position_y=0, position_z=0        # Nanti diisi algoritma 3D
            )
            db.add(new_mapping)
            processed_count += 1

    await db.commit()
    
    return {
        "message": "Simulation completed successfully", 
        "total_items_requested": len(payload.items),
        "total_items_processed": processed_count
    }


# --- HELPER FUNCTION ---
async def get_arrangement_by_id(arr_id: UUID, db: AsyncSession):
    """Helper untuk mengambil data lengkap dengan relasi agar code tidak duplikat"""
    query = select(ContainerArrangement).where(ContainerArrangement.id == arr_id).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container),
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.pattern)
    )
    result = await db.execute(query)
    arr_loaded = result.scalars().first()
    
    if arr_loaded:
        for item in arr_loaded.items:
            item.container_code = item.container.code if item.container else None
            item.pattern_name = item.pattern.name if item.pattern else None
            
    return arr_loaded
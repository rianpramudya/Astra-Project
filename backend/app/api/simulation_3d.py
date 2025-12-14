# backend/app/api/simulation_3d.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from sqlalchemy.orm import selectinload
from typing import List
from uuid import UUID, uuid4
from pydantic import BaseModel

from app.database.db import get_db_session
from app.models.models import (
    ContainerArrangement, 
    ContainerItem, 
    ItemMapping, 
    Asset,
    ContainerSimulationPart,
    ContainerBoxPlacement, # ✅ PENTING: Untuk 3D View
    Container,             # ✅ PENTING: Untuk ambil dimensi
    Segment                # ✅ PENTING: Untuk mapping segment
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
        # Pisahkan data parts dari data item
        item_dict = item_data.model_dump()
        parts_data = item_dict.pop("simulation_parts", []) # ✅ Ambil parts
        
        new_item = ContainerItem(
            arrangement_id=new_arr.id,
            **item_dict 
        )
        db.add(new_item)
        await db.flush() # Butuh ID item untuk parts
        
        # ✅ Simpan Parts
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
        # ✅ Load simulation_parts relationship agar tidak error lazy load
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.simulation_parts).selectinload(ContainerSimulationPart.asset)
    )
    result = await db.execute(query)
    arrs = result.scalars().all()
    
    # Inject Display Names manually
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

    # Hapus Items Lama (Cascade delete akan menghapus parts juga jika dikonfigurasi di models)
    # Jika tidak cascade, manual delete parts dulu
    
    # Ambil semua item ID lama untuk hapus parts
    old_items_query = select(ContainerItem.id).where(ContainerItem.arrangement_id == arrangement_id)
    old_items_res = await db.execute(old_items_query)
    old_item_ids = old_items_res.scalars().all()
    
    if old_item_ids:
        await db.execute(delete(ContainerSimulationPart).where(ContainerSimulationPart.container_item_id.in_(old_item_ids)))
    
    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    
    # Masukkan Items Baru + Parts
    for item_data in payload.items:
        item_dict = item_data.model_dump()
        parts_data = item_dict.pop("simulation_parts", []) # ✅ Ambil parts
        
        new_item = ContainerItem(
            arrangement_id=arrangement_id,
            **item_dict 
        )
        db.add(new_item)
        await db.flush()
        
        # ✅ Simpan Parts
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
    # 1. Cek Data
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id).options(
        selectinload(ContainerArrangement.items)
    )
    result = await db.execute(query)
    existing_arr = result.scalars().first()
    
    if not existing_arr:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # 2. Hapus Data Relasi & Hasil Simulasi (Box Placements)
    # Kita harus mencari container mana yang dipakai oleh plan ini untuk membersihkan hasil 3D-nya
    for item in existing_arr.items:
        if item.container_id:
            # Hapus box placement yang terkait dengan container ini
            # (Opsional: Jika ingin strict, bisa filter berdasarkan session/run, 
            # tapi untuk saat ini logicnya 1 container = 1 active plan simulation)
            await db.execute(delete(ContainerBoxPlacement).where(ContainerBoxPlacement.container_id == item.container_id))

    # Hapus Items (Cascade akan menghapus parts, tapi ItemMapping perlu manual jika tidak cascade di DB)
    await db.execute(delete(ContainerItem).where(ContainerItem.arrangement_id == arrangement_id))
    await db.execute(delete(ItemMapping).where(ItemMapping.arrangement_id == arrangement_id))

    # 3. Hapus Parent
    await db.delete(existing_arr)
    await db.commit()
    return None


# ==========================================
# --- 6. RUN SIMULATION (CALCULATE 3D) ---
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
    """
    Menjalankan Kalkulasi Stacking (3D) dan menyimpannya ke database
    agar bisa dilihat di menu 3D Views.
    """
    # 1. Ambil Data Arrangement & Container Fisik yang dipakai
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id).options(
        selectinload(ContainerArrangement.items).selectinload(ContainerItem.container)
    )
    result = await db.execute(query)
    plan = result.scalars().first()
    
    if not plan or not plan.items:
        raise HTTPException(status_code=404, detail="Plan not found or empty")

    # Ambil Container Fisik dari Item pertama
    container_item = plan.items[0]
    physical_container_id = container_item.container_id
    
    if not physical_container_id:
        raise HTTPException(status_code=400, detail="Plan ini belum dihubungkan ke Container Fisik. Edit Plan -> Pilih Container.")

    # 2. BERSIHKAN DATA LAMA DI CONTAINER TERSEBUT
    # Agar saat run ulang, tumpukan box direset dan tidak menumpuk dobel
    await db.execute(delete(ContainerBoxPlacement).where(ContainerBoxPlacement.container_id == physical_container_id))
    
    # 3. ALGORITMA STACKING SEDERHANA (Looping X, Y, Z)
    # Ambil dimensi container fisik
    cont_query = select(Container).where(Container.id == physical_container_id).options(selectinload(Container.segments))
    cont_res = await db.execute(cont_query)
    container = cont_res.scalars().first()
    
    MAX_L = container.inner_length - 2 # Buffer 2cm
    MAX_W = container.inner_width - 2
    MAX_H = container.inner_height - 2
    
    current_x = 0.0
    current_y = 0.0
    current_z = 0.0
    
    total_processed = 0
    
    # Ambil Segmen untuk mapping posisi otomatis
    segments = container.segments
    segments.sort(key=lambda x: x.name) # Sort A, B, C...
    
    # 4. Loop Item yang dikirim dari Frontend (Payload)
    for item_input in payload.items:
        # Ambil detail part (dimensi)
        asset = await db.get(Asset, item_input.part_id)
        if not asset:
            continue
            
        qty = item_input.quantity
        
        for _ in range(qty):
            # Logika Tumpuk: Cek Z (Lebar) -> Y (Tinggi) -> X (Panjang)
            
            # Cek muat di Z?
            if current_z + asset.width > MAX_W:
                current_z = 0
                current_y += asset.height # Pindah ke layer atas
            
            # Cek muat di Y?
            if current_y + asset.height > MAX_H:
                current_y = 0
                current_z = 0
                current_x += asset.length # Pindah ke baris depan
            
            # Cek muat di X?
            if current_x + asset.length > MAX_L:
                break # Container Penuh Mentok
            
            # Tentukan Segment ID (Logic Simple bagi rata panjang)
            # Asumsi container dibagi rata jumlah segmennya
            seg_len = MAX_L / len(segments) if segments else MAX_L
            seg_idx = min(int(current_x // seg_len), len(segments) - 1)
            target_segment = segments[seg_idx] if segments else None
            
            # SIMPAN KE DATABASE (Agar 3D View bisa baca)
            placement = ContainerBoxPlacement(
                container_id=physical_container_id,
                segment_id=target_segment.id if target_segment else None,
                asset_id=asset.id,
                x=current_x,
                y=current_y,
                z=current_z,
                length=asset.length,
                width=asset.width,
                height=asset.height,
                rotation="0",
                meta_data={"type": asset.meta_data.get("commodity", "General")}
            )
            db.add(placement)
            total_processed += 1
            
            # Geser Z untuk box selanjutnya
            current_z += asset.width

    await db.commit()
    
    return {
        "message": "Simulation completed successfully. 3D View Updated.", 
        "container_code": container.code,
        "total_items_processed": total_processed
    }


# ==========================================
# ✅ 7. PART ASSIGNMENT ENDPOINTS
# ==========================================

class SimulationPartCreate(BaseModel):
    asset_id: UUID
    target_segment: str = "A"
    quantity: int = 1
    priority: int = 0

class SimulationPartUpdate(BaseModel):
    target_segment: str | None = None
    quantity: int | None = None
    priority: int | None = None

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
async def add_part_to_container_item(
    item_id: UUID,
    payload: SimulationPartCreate,
    db: AsyncSession = Depends(get_db_session)
):
    item_query = select(ContainerItem).where(ContainerItem.id == item_id)
    item_result = await db.execute(item_query)
    item = item_result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Container item not found")
    
    asset_query = select(Asset).where(Asset.id == payload.asset_id)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset/Part not found")
    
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
        id=new_part.id,
        container_item_id=new_part.container_item_id,
        asset_id=new_part.asset_id,
        target_segment=new_part.target_segment,
        quantity=new_part.quantity,
        priority=new_part.priority,
        asset_tag=asset.asset_tag,
        asset_name=asset.name,
        asset_dimensions=f"{asset.length}x{asset.width}x{asset.height}"
    )


@router.get("/items/{item_id}/parts", response_model=List[SimulationPartRead])
async def get_parts_in_container_item(item_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerSimulationPart).where(
        ContainerSimulationPart.container_item_id == item_id
    ).options(selectinload(ContainerSimulationPart.asset))
    
    result = await db.execute(query)
    parts = result.scalars().all()
    
    parts_read = []
    for part in parts:
        asset = part.asset
        parts_read.append(SimulationPartRead(
            id=part.id,
            container_item_id=part.container_item_id,
            asset_id=part.asset_id,
            target_segment=part.target_segment,
            quantity=part.quantity,
            priority=part.priority,
            asset_tag=asset.asset_tag if asset else None,
            asset_name=asset.name if asset else None,
            asset_dimensions=f"{asset.length}x{asset.width}x{asset.height}" if asset else None
        ))
    return parts_read


@router.delete("/parts/{part_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_part_assignment(part_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(ContainerSimulationPart).where(ContainerSimulationPart.id == part_id)
    result = await db.execute(query)
    part = result.scalar_one_or_none()
    
    if not part:
        raise HTTPException(status_code=404, detail="Part assignment not found")
    
    await db.delete(part)
    await db.commit()
    return None


# ==========================================
# --- HELPER FUNCTION ---
# ==========================================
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
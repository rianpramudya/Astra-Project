# backend/app/api/shipment_headers.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload # PENTING: Untuk load relasi items
from typing import List
from uuid import UUID
from datetime import datetime, timedelta
import random

from app.database.db import get_db_session
# PENTING: Import ContainerArrangement untuk mengambil data sumber
from app.models.models import ShipmentHeader, ContainerArrangement
from app.schemas.shipment_header import ShipmentHeaderCreate, ShipmentHeaderRead, ShipmentHeaderUpdate

router = APIRouter()

# ==============================================================================
# 1. FITUR BARU: GENERATE OTOMATIS DARI HASIL SIMULASI
# ==============================================================================
@router.post("/generate/{arrangement_id}", response_model=ShipmentHeaderRead)
async def generate_from_simulation(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    """
    API ini menghubungkan 'Container Arrangement' (Simulasi) dengan 'Shipment Header'.
    Mengambil data dari simulasi, lalu membuat Header Pengiriman secara otomatis.
    """
    
    # A. Ambil Data Arrangement (Sumber Data)
    # Kita perlu load 'items' untuk tahu berapa container & tujuannya ke mana
    query = select(ContainerArrangement).where(ContainerArrangement.id == arrangement_id).options(
        selectinload(ContainerArrangement.items)
    )
    result = await db.execute(query)
    arrangement = result.scalars().first()

    # B. Validasi / Cek Kondisi
    if not arrangement:
        raise HTTPException(status_code=404, detail="Data Simulasi (Arrangement) tidak ditemukan.")
    
    if not arrangement.items:
        raise HTTPException(status_code=400, detail="Simulasi ini masih kosong, belum ada container.")

    # C. Cek apakah sudah pernah digenerate sebelumnya (Optional)
    # query_check = select(ShipmentHeader).where(ShipmentHeader.header_id.like(f"%{arrangement.name}%"))
    # ... logic check ...

    # D. LOGIK MAPPING DATA (Memindahkan data dari Code Lain ke Code Ini)
    
    # 1. Ambil Destination dari item pertama (Asumsi 1 shipment = 1 tujuan utama)
    destination_value = arrangement.items[0].destination if arrangement.items else "Unknown"

    # 2. Hitung Volume (Logic Estimasi: 1 Container 20ft ~= 33 CBM)
    total_containers = len(arrangement.items)
    estimated_volume = total_containers * 33.2 

    # 3. Generate ID Unik (Misal: SH-TGL-RANDOM)
    generated_id = f"SH-{datetime.now().strftime('%d%m')}-{random.randint(100, 999)}"

    # E. Buat Object ShipmentHeader Baru
    new_shipment = ShipmentHeader(
        header_id=generated_id,
        destination=destination_value,     # Data dari Simulasi
        lead_time=datetime.now() + timedelta(days=14), # Estimasi 2 minggu
        volume=estimated_volume,           # Data hasil hitungan simulasi
        shipping_box_suggestion=f"{total_containers}x Container 20ft", # Rekomendasi
        total_items=total_containers,
        total_pcs=total_containers * 50,   # Contoh logic dummy per container
        status="Calculated"                # Status awal otomatis
    )

    db.add(new_shipment)
    
    try:
        await db.commit()
        await db.refresh(new_shipment)
        return new_shipment
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=f"Gagal generate shipment: {str(e)}")


# ==============================================================================
# 2. CRUD STANDAR (CODE LAMA ANDA)
# ==============================================================================

# GET ALL (List untuk Tabel UI)
@router.get("/", response_model=List[ShipmentHeaderRead])
async def list_headers(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(ShipmentHeader).order_by(ShipmentHeader.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

# CREATE MANUAL (Jika user ingin input sendiri tanpa simulasi)
@router.post("/", response_model=ShipmentHeaderRead, status_code=status.HTTP_201_CREATED)
async def create_header(payload: ShipmentHeaderCreate, db: AsyncSession = Depends(get_db_session)):
    q_check = select(ShipmentHeader).where(ShipmentHeader.header_id == payload.header_id)
    existing = await db.execute(q_check)
    if existing.scalars().first():
        raise HTTPException(status_code=400, detail=f"Header ID '{payload.header_id}' already exists.")

    new_header = ShipmentHeader(**payload.model_dump())
    db.add(new_header)
    try:
        await db.commit()
        await db.refresh(new_header)
        return new_header
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# DELETE
@router.delete("/{header_id}", status_code=204)
async def delete_header(header_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(ShipmentHeader).where(ShipmentHeader.id == header_id)
    result = await db.execute(query)
    header = result.scalars().first()
    if not header:
        raise HTTPException(status_code=404, detail="Header not found")
    
    await db.delete(header)
    await db.commit()
    return None
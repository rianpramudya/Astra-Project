from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import ItemMapping, ContainerArrangement
from app.schemas.item_mapping import ItemMappingRead, ItemMappingCreate

# --- INI BAGIAN YANG HILANG SEBELUMNYA ---
router = APIRouter() 
# -----------------------------------------

# GET ALL MAPPINGS (History)
@router.get("/", response_model=List[ItemMappingRead])
async def get_item_mappings(
    skip: int = 0, 
    limit: int = 100, 
    search: str = "",
    db: AsyncSession = Depends(get_db_session)
):
    # Query dasar join dengan Arrangement untuk dapat nama plannya (opsional)
    query = select(ItemMapping).join(ContainerArrangement).order_by(ItemMapping.created_at.desc())
    
    # Filter search sederhana
    if search:
        search_lower = f"%{search.lower()}%"
        query = query.where(
            (ItemMapping.part_name.ilike(search_lower)) | 
            (ItemMapping.part_number.ilike(search_lower)) |
            (ItemMapping.container_number.ilike(search_lower))
        )
        
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    mappings = result.scalars().all()
    
    return mappings

# POST DUMMY DATA (Untuk Testing Saja)
@router.post("/generate-dummy/{arrangement_id}", status_code=201)
async def generate_dummy_mappings(arrangement_id: UUID, db: AsyncSession = Depends(get_db_session)):
    """Membuat data palsu agar tabel di frontend tidak kosong"""
    dummies = [
        {"cn": "CONT-01", "pn": "66012-0K010", "name": "DOOR FR RH", "box": "BOX-001"},
        {"cn": "CONT-01", "pn": "66013-0K010", "name": "DOOR FR LH", "box": "BOX-002"},
        {"cn": "CONT-02", "pn": "77012-AB100", "name": "BUMPER REAR", "box": "BOX-003"},
    ]
    
    for d in dummies:
        new_map = ItemMapping(
            arrangement_id=arrangement_id,
            container_number=d["cn"],
            part_number=d["pn"],
            part_name=d["name"],
            box_id=d["box"],
            quantity=10
        )
        db.add(new_map)
    
    await db.commit()
    return {"message": "Dummy data created"}
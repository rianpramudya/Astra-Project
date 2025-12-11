# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/api/assets.py (FIXED)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Asset
from app.schemas.asset import AssetCreate, AssetRead, AssetUpdate

router = APIRouter()

# 1. CREATE Asset
@router.post("/", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
async def create_asset(payload: AssetCreate, db: AsyncSession = Depends(get_db_session)):
    
    # ----------------------------------------------------
    # PERBAIKAN: Mapping SEMUA field dari payload ke model Asset
    # ----------------------------------------------------
    new_asset = Asset(
        asset_tag=payload.asset_tag,
        name=payload.name,          
        sku=payload.sku,            
        description=payload.description,
        # Mapping Dimensi
        weight=payload.weight,      
        length=payload.length,      
        width=payload.width,        
        height=payload.height,      
        meta_data=payload.meta_data,
        category_id=payload.category_id,
        owner_id=payload.owner_id
    )
    db.add(new_asset)
    try:
        await db.commit()
        await db.refresh(new_asset)
        return new_asset
    except Exception as e:
        await db.rollback()
        # Mengembalikan error detail yang lebih spesifik
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Database Error: Failed to create asset. Details: {str(e)}")

# 2. READ All Assets (List)
@router.get("/", response_model=List[AssetRead])
async def list_assets(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).offset(skip).limit(limit)
    result = await db.execute(query)
    assets = result.scalars().all()
    return assets

# 3. READ One Asset (Detail)
@router.get("/{asset_id}", response_model=AssetRead)
async def get_asset(asset_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(query)
    asset = result.scalars().first()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

# 4. UPDATE Asset
@router.put("/{asset_id}", response_model=AssetRead)
async def update_asset(asset_id: UUID, payload: AssetUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(query)
    asset = result.scalars().first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    # update_data = payload.dict(exclude_unset=True) # Gunakan model_dump() jika Pydantic V2
    update_data = payload.model_dump(exclude_unset=True) # Pydantic V2 (lebih modern)

    # Catatan: Karena frontend Svelte selalu mengirim data lengkap (meskipun nilainya 0),
    # `exclude_unset=True` mungkin tidak diperlukan, tapi kita pertahankan.
    # Jika Svelte menggunakan PUT (mengirim semua data), Anda bisa menggunakan:
    # update_data = payload.model_dump()
    
    for key, value in update_data.items():
        # Memastikan tidak mengupdate id, created_at, dll.
        if hasattr(asset, key):
            setattr(asset, key, value)
    
    # Atur updated_at secara manual jika diperlukan oleh model ORM Anda
    # setattr(asset, "updated_at", datetime.now())

    await db.commit()
    await db.refresh(asset)
    return asset

# 5. DELETE Asset
@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(asset_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(query)
    asset = result.scalars().first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    await db.delete(asset)
    await db.commit()
    return None
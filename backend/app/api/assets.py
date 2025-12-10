# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/api/assets.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Asset
from app.schemas.asset import AssetCreate, AssetRead, AssetUpdate

router = APIRouter()

# [cite_start]1. CREATE Asset [cite: 252]
@router.post("/", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
async def create_asset(payload: AssetCreate, db: AsyncSession = Depends(get_db_session)):
    new_asset = Asset(
        asset_tag=payload.asset_tag,
        description=payload.description,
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
        raise HTTPException(status_code=400, detail=f"Error creating asset: {str(e)}")

# [cite_start]2. READ All Assets (List) [cite: 252]
@router.get("/", response_model=List[AssetRead])
async def list_assets(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).offset(skip).limit(limit)
    result = await db.execute(query)
    assets = result.scalars().all()
    return assets

# [cite_start]3. READ One Asset (Detail) [cite: 252]
@router.get("/{asset_id}", response_model=AssetRead)
async def get_asset(asset_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(query)
    asset = result.scalars().first()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

# [cite_start]4. UPDATE Asset [cite: 218]
@router.put("/{asset_id}", response_model=AssetRead)
async def update_asset(asset_id: UUID, payload: AssetUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(query)
    asset = result.scalars().first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    # Update field yang dikirim saja
    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(asset, key, value)

    await db.commit()
    await db.refresh(asset)
    return asset

# [cite_start]5. DELETE Asset [cite: 218]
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
# app/api/containers.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Container, ContainerItem
from app.schemas.container import ContainerCreate, ContainerRead, ContainerUpdate

router = APIRouter()

# CREATE
# Fix: String kosong "" agar URL match dengan frontend
@router.post("", response_model=ContainerRead, status_code=status.HTTP_201_CREATED)
async def create_container(payload: ContainerCreate, db: AsyncSession = Depends(get_db_session)):
    # Cek duplikasi code
    query = select(Container).where(Container.code == payload.code)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail=f"Container with code '{payload.code}' already exists.")

    new_container = Container(**payload.model_dump())
    db.add(new_container)
    try:
        await db.commit()
        await db.refresh(new_container)
        return new_container
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# READ ALL
# Fix: String kosong ""
@router.get("", response_model=List[ContainerRead])
async def list_containers(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).offset(skip).limit(limit).order_by(Container.created_at.desc())
    result = await db.execute(query)
    containers = result.scalars().all()
    
    # Logic Active Arrangement
    for c in containers:
        q_item = select(ContainerItem).where(ContainerItem.container_id == c.id).order_by(ContainerItem.created_at.desc()).options(
            selectinload(ContainerItem.pattern)
        ).limit(1)
        
        res_item = await db.execute(q_item)
        active_item = res_item.scalars().first()
        
        if active_item:
            c.active_destination = active_item.destination
            c.active_pattern_name = active_item.pattern.name if active_item.pattern else "Unknown Pattern"
            c.active_segments = active_item.pattern.pattern_config if active_item.pattern else []
            c.active_progress = 85.0 
        else:
            c.active_destination = "-"
            c.active_pattern_name = "-"
            c.active_segments = []
            c.active_progress = 0.0

    return containers


# READ ONE
@router.get("/{container_id}", response_model=ContainerRead)
async def get_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail="Container not found")
    return item


# UPDATE
@router.put("/{container_id}", response_model=ContainerRead)
async def update_container(container_id: UUID, payload: ContainerUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(container, key, value)
    
    await db.commit()
    await db.refresh(container)
    return container


# DELETE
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

# app/api/containers.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Container
from app.schemas.container import ContainerCreate, ContainerRead, ContainerUpdate

router = APIRouter()

# CREATE
@router.post("/", response_model=ContainerRead, status_code=status.HTTP_201_CREATED)
async def create_container(payload: ContainerCreate, db: AsyncSession = Depends(get_db_session)):
    # Cek duplikasi code
    query = select(Container).where(Container.code == payload.code)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail=f"Container with type '{payload.code}' already exists.")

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
@router.get("/", response_model=List[ContainerRead])
async def list_containers(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).offset(skip).limit(limit).order_by(Container.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()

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

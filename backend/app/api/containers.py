# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/api/containers.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import Container
from app.schemas.container import ContainerCreate, ContainerRead, ContainerUpdate

router = APIRouter()

# 1. CREATE Container
@router.post("/", response_model=ContainerRead, status_code=status.HTTP_201_CREATED)
async def create_container(payload: ContainerCreate, db: AsyncSession = Depends(get_db_session)):
    new_container = Container(
        code=payload.code,
        type=payload.type,
        inner_length=payload.inner_length,
        inner_width=payload.inner_width,
        inner_height=payload.inner_height
    )
    db.add(new_container)
    try:
        await db.commit()
        await db.refresh(new_container)
        return new_container
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=f"Error creating container: {str(e)}")

# 2. READ All Containers
@router.get("/", response_model=List[ContainerRead])
async def list_containers(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

# 3. READ One Container
@router.get("/{container_id}", response_model=ContainerRead)
async def get_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    return container

# 4. UPDATE Container
@router.put("/{container_id}", response_model=ContainerRead)
async def update_container(container_id: UUID, payload: ContainerUpdate, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")

    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(container, key, value)

    await db.commit()
    await db.refresh(container)
    return container

# 5. DELETE Container
@router.delete("/{container_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_container(container_id: UUID, db: AsyncSession = Depends(get_db_session)):
    query = select(Container).where(Container.id == container_id)
    result = await db.execute(query)
    container = result.scalars().first()
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")

    await db.delete(container)
    await db.commit()
    return None
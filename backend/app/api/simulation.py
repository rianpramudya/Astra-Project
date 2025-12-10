# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/api/simulation.py

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.database.db import get_db_session
from app.models.models import SimulationSession, SimulationResult
from app.schemas.simulation import SimulationRequest
from app.workers.packing_worker import run_packing_algorithm

router = APIRouter()

@router.post("/fit", status_code=202)
async def run_simulation(
    payload: SimulationRequest, 
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session)
):
    # 1. Buat Session Baru (Status: running)
    new_session = SimulationSession(
        container_id=payload.container_id,
        # Biarkan kosong agar default database (func.now()) bekerja
        status="running"
    )
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    # 2. Jalankan Algoritma di Background
    # PERBAIKAN: Jangan kirim 'db' ke sini. Worker akan buat sesi sendiri.
    background_tasks.add_task(
        run_packing_algorithm, 
        new_session.id, 
        payload.container_id, 
        payload.asset_ids
    )

    return {
        "message": "Simulation started",
        "session_id": new_session.id,
        "status": "running"
    }

@router.get("/{session_id}/results")
async def get_simulation_results(session_id: UUID, db: AsyncSession = Depends(get_db_session)):
    # Cek Session
    session_q = await db.execute(select(SimulationSession).where(SimulationSession.id == session_id))
    session = session_q.scalars().first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Ambil Hasil Placement
    results_q = await db.execute(select(SimulationResult).where(SimulationResult.session_id == session_id))
    placements = results_q.scalars().all()

    return {
        "session_id": session.id,
        "status": session.status,
        "count": len(placements),
        "placements": placements
    }
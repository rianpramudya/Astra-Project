# backend/app/api/container_3d.py
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database.db import get_db_session
from app.models import models as m
from app.schemas.container_3d import (
    Container3DView,
    SegmentRead,
    BoxPlacement,
)

router = APIRouter()

@router.get("/{container_id}", response_model=Container3DView)
async def get_container_3d_view(
    container_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    # 1. Ambil data Container
    q_container = select(m.Container).where(m.Container.id == container_id)
    res_container = await db.execute(q_container)
    container = res_container.scalars().first()
    
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")

    # 2. Hitung Utilization (Logika sederhana berdasarkan volume item di session aktif)
    # Kita cari session terakhir yang 'completed' atau 'draft' untuk container ini
    q_session = (
        select(m.SimulationSession)
        .where(m.SimulationSession.container_id == container_id)
        .order_by(m.SimulationSession.created_at.desc())
        .limit(1)
    )
    session = (await db.execute(q_session)).scalars().first()

    used_volume = 0.0
    boxes_data = []

    # Jika ada sesi simulasi, ambil item dan hasil posisinya
    if session:
        # Query kompleks: Result -> Item -> Asset (untuk nama/tag)
        # Kita ambil Result (posisi) dan Item (dimensi)
        q_results = (
            select(m.SimulationResult, m.SimulationItem, m.Asset)
            .join(m.SimulationItem, m.SimulationResult.item_id == m.SimulationItem.id)
            .outerjoin(m.Asset, m.SimulationItem.asset_id == m.Asset.id)
            .where(m.SimulationResult.session_id == session.id)
        )
        results = (await db.execute(q_results)).all()

        for res, item, asset in results:
            # Hitung volume
            vol = item.length * item.width * item.height
            used_volume += vol

            # Siapkan data box untuk 3D view
            boxes_data.append(
                BoxPlacement(
                    asset_id=item.asset_id,
                    box_code=asset.asset_tag if asset else "ITEM-NO-TAG",
                    type=asset.meta_data.get("commodity", "General") if asset and asset.meta_data else "General",
                    # TODO: Logic penentuan segment_id berdasarkan koordinat X/Y/Z belum ada di DB result.
                    # Untuk sementara kita biarkan None atau assign ke segment pertama nanti di Frontend logic.
                    segment_id=None, 
                    x=res.x,
                    y=res.y,
                    z=res.z,
                    length=item.length,
                    width=item.width,
                    height=item.height
                )
            )

    # Hitung Persentase
    container_volume = (
        container.inner_length * container.inner_width * container.inner_height
    )
    # Hindari pembagian nol
    utilization = (used_volume / container_volume * 100) if container_volume > 0 else 0.0

    # 3. Ambil Data Segmen (A-H)
    q_segments = select(m.Segment).where(m.Segment.container_id == container_id).order_by(m.Segment.name)
    segments_db = (await db.execute(q_segments)).scalars().all()

    segments = [
        SegmentRead(
            id=s.id,
            name=s.name,
            fill_percentage=getattr(s, "fill_percentage", 0.0),
            weight_balance=getattr(s, "weight_balance", 0.0),
        )
        for s in segments_db
    ]

    # LOGIC TAMBAHAN: Mapping Box ke Segment (Mocking sederhana untuk UI)
    # Jika frontend butuh filter per segment, kita bisa assign box ke segment berdasarkan urutan/koordinat.
    # Di sini kita assign semua box ke segment pertama jika ada, supaya muncul di UI saat diklik.
    if segments and boxes_data:
        first_segment_id = segments[0].id
        for box in boxes_data:
            box.segment_id = first_segment_id

    return Container3DView(
        container_id=container.id,
        container_code=container.code,
        utilization=utilization,
        segments=segments,
        boxes=boxes_data,
    )
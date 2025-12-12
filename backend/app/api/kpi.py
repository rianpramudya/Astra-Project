from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, cast, String
from app.database.db import get_db_session
from app.models.models import ShipmentHeader, Container, SimulationRun, Asset
import datetime

router = APIRouter()

@router.get("/summary")
async def get_kpi_summary(db: AsyncSession = Depends(get_db_session)):
    """API untuk Kartu KPI Sederhana (Tetap dipertahankan untuk kebutuhan masa depan)"""
    res_assets = await db.execute(select(func.count(Asset.id)))
    total_assets = res_assets.scalar() or 0

    res_containers = await db.execute(select(func.count(Container.id)))
    total_containers = res_containers.scalar() or 0

    res_sims = await db.execute(select(func.count(SimulationRun.id)))
    total_simulations = res_sims.scalar() or 0

    return {
        "total_assets": total_assets,
        "total_containers": total_containers,
        "total_simulations": total_simulations
    }

@router.get("/dashboard-analytics")
async def get_dashboard_analytics(db: AsyncSession = Depends(get_db_session)):
    """
    API Dashboard Kompleks yang mengagregasi data dari berbagai modul
    untuk visualisasi High-Level Management sesuai Mockup Enterprise.
    """
    
    # Setup tanggal (7 hari terakhir)
    today = datetime.date.today()
    seven_days_ago = today - datetime.timedelta(days=7)
    
    # 1. Total Header (Group by Date - Last 7 Days)
    # Tren volume pengiriman harian
    q_header = (
        select(
            func.to_char(ShipmentHeader.created_at, 'DD/MM').label('date'),
            func.count(ShipmentHeader.id)
        )
        .where(ShipmentHeader.created_at >= seven_days_ago)
        .group_by('date')
        .order_by('date')
    )
    res_header = await db.execute(q_header)
    chart_header = [{"label": row[0], "value": row[1]} for row in res_header.all()]

    # 2. Destination Distribution (Top 8 Destinations)
    # Distribusi lokasi tujuan pengiriman
    q_dest = (
        select(ShipmentHeader.destination, func.count(ShipmentHeader.id))
        .group_by(ShipmentHeader.destination)
        .order_by(desc(func.count(ShipmentHeader.id)))
        .limit(8)
    )
    res_dest = await db.execute(q_dest)
    chart_dest = [{"label": row[0] or "UNK", "value": row[1]} for row in res_dest.all()]

    # 3. Shipping Box Mix (Group by Meta Data / Type)
    # Analisis tipe box/packing dari metadata Asset
    # Menggunakan cast ke String agar kompatibel jika meta_data kosong
    q_box = (
        select(
            func.coalesce(Asset.meta_data['packing_line'].astext, 'Other'), 
            func.count(Asset.id)
        )
        .group_by(func.coalesce(Asset.meta_data['packing_line'].astext, 'Other'))
        .limit(8)
    )
    res_box = await db.execute(q_box)
    chart_box = [{"label": row[0], "value": row[1]} for row in res_box.all()]

    # 4. Container Utilization Trend (Avg Efficiency per Day)
    # Tren efisiensi rata-rata dari simulasi 3D
    q_util = (
        select(
            func.to_char(SimulationRun.created_at, 'DD/MM'),
            func.avg(SimulationRun.efficiency_score)
        )
        .where(SimulationRun.created_at >= seven_days_ago)
        .group_by(func.to_char(SimulationRun.created_at, 'DD/MM'))
        .order_by(func.to_char(SimulationRun.created_at, 'DD/MM'))
    )
    res_util = await db.execute(q_util)
    chart_utilization = [{"label": row[0], "value": round(row[1] or 0, 1)} for row in res_util.all()]

    # 5. Performance Line (Weight Balance Score per Day)
    # Tren keseimbangan beban container
    q_perf = (
        select(
            func.to_char(SimulationRun.created_at, 'DD/MM'),
            func.avg(SimulationRun.weight_balance_score)
        )
        .where(SimulationRun.created_at >= seven_days_ago)
        .group_by(func.to_char(SimulationRun.created_at, 'DD/MM'))
        .order_by(func.to_char(SimulationRun.created_at, 'DD/MM'))
    )
    res_perf = await db.execute(q_perf)
    chart_performance = [{"label": row[0], "value": round(row[1] or 0, 1)} for row in res_perf.all()]

    # Failsafe: Jika data kosong (untuk awal deploy), berikan struktur dummy agar UI Dashboard tidak crash
    if not chart_header:
        dates = [(today - datetime.timedelta(days=i)).strftime('%d/%m') for i in range(7, 0, -1)]
        # Dummy data flat (0) untuk semua chart berbasis waktu
        chart_header = [{"label": d, "value": 0} for d in dates]
        chart_utilization = [{"label": d, "value": 0} for d in dates]
        chart_performance = [{"label": d, "value": 0} for d in dates]

    return {
        "chart_header": chart_header,
        "chart_dest": chart_dest,
        "chart_box": chart_box,
        "chart_utilization": chart_utilization,
        "chart_performance": chart_performance
    }
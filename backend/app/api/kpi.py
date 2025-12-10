from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.database.db import get_db_session
from app.models.models import Asset, Container, ShipmentHeader, SimulationRun

router = APIRouter()

@router.get("/summary")
async def get_kpi_summary(db: AsyncSession = Depends(get_db_session)):
    """API untuk Kartu KPI Sederhana"""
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
    """API Analitik: 100% Real Data dari Database"""
    
    # 1. CHART: Total Header (Group by Date)
    query_header = select(
        func.to_char(ShipmentHeader.created_at, 'DD/MM').label('date'),
        func.count(ShipmentHeader.id)
    ).group_by('date').limit(7)
    res_header = await db.execute(query_header)
    chart_header = [{"label": row[0], "value": row[1]} for row in res_header.all()]

    # 2. CHART: Destination
    query_dest = select(ShipmentHeader.destination, func.count(ShipmentHeader.id)).group_by(ShipmentHeader.destination).limit(6)
    res_dest = await db.execute(query_dest)
    chart_dest = [{"label": row[0] or "Unknown", "value": row[1]} for row in res_dest.all()]

    # 3. CHART: Container Types
    query_box = select(Container.type, func.count(Container.id)).group_by(Container.type).limit(6)
    res_box = await db.execute(query_box)
    chart_box = [{"label": row[0], "value": row[1]} for row in res_box.all()]

    # 4. CHART: Line Charts (Mengambil dari History Simulasi)
    # Kita ambil 7 data simulasi terakhir untuk membentuk grafik garis
    query_sim = select(
        SimulationRun.efficiency_score,
        SimulationRun.weight_balance_score
    ).order_by(SimulationRun.created_at.desc()).limit(7)
    
    res_sim = await db.execute(query_sim)
    sim_rows = res_sim.all()

    if sim_rows:
        # Balik urutan agar timeline dari kiri (lama) ke kanan (baru)
        sim_rows = sim_rows[::-1] 
        chart_utilization = [row[0] for row in sim_rows] # Efficiency Score
        chart_performance = [row[1] for row in sim_rows] # Weight Score
    else:
        # Jika belum ada simulasi, return array 0 (Bukan data palsu)
        chart_utilization = [0, 0, 0, 0, 0, 0, 0]
        chart_performance = [0, 0, 0, 0, 0, 0, 0]

    return {
        "chart_header": chart_header,
        "chart_dest": chart_dest,
        "chart_box": chart_box,
        "chart_utilization": chart_utilization,
        "chart_performance": chart_performance
    }
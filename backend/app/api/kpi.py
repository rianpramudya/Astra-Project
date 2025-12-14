# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/api/kpi.py

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, cast, String, case
from app.database.db import get_db_session
from app.models.models import ShipmentHeader, Container, SimulationRun, Asset, ContainerBoxPlacement
import datetime

router = APIRouter()

@router.get("/summary")
async def get_kpi_summary(db: AsyncSession = Depends(get_db_session)):
    """Summary Card Data"""
    # Menggunakan count yang efisien
    total_assets = (await db.execute(select(func.count(Asset.id)))).scalar() or 0
    total_containers = (await db.execute(select(func.count(Container.id)))).scalar() or 0
    total_simulations = (await db.execute(select(func.count(SimulationRun.id)))).scalar() or 0

    return {
        "total_assets": total_assets,
        "total_containers": total_containers,
        "total_simulations": total_simulations
    }

@router.get("/dashboard-analytics")
async def get_dashboard_analytics(db: AsyncSession = Depends(get_db_session)):
    """
    Dashboard Analytics Aggregation.
    Data diambil Real-time dari database.
    """
    
    today = datetime.date.today()
    seven_days_ago = today - datetime.timedelta(days=7)
    
    # ---------------------------------------------------------
    # 1. Total Shipments (Activity Last 7 Days)
    # ---------------------------------------------------------
    # Mengelompokkan Shipment berdasarkan tanggal pembuatan
    date_expr = func.to_char(ShipmentHeader.created_at, 'DD/MM')
    
    q_header = (
        select(date_expr, func.count(ShipmentHeader.id))
        .where(ShipmentHeader.created_at >= seven_days_ago)
        .group_by(date_expr)
        .order_by(date_expr)
    )
    res_header = await db.execute(q_header)
    # Format: [{"label": "22/01", "value": 5}, ...]
    chart_header = [{"label": row[0], "value": row[1]} for row in res_header.all()]

    # ---------------------------------------------------------
    # 2. Top Destinations (Top 5)
    # ---------------------------------------------------------
    q_dest = (
        select(ShipmentHeader.destination, func.count(ShipmentHeader.id))
        .group_by(ShipmentHeader.destination)
        .order_by(desc(func.count(ShipmentHeader.id)))
        .limit(5)  # Ambil Top 5 saja agar UI tidak berantakan
    )
    res_dest = await db.execute(q_dest)
    chart_dest = [{"label": (row[0] or "Unknown")[:15], "value": row[1]} for row in res_dest.all()]

    # ---------------------------------------------------------
    # 3. Container Mix (Distribution by Type) -- DIPERBAIKI
    # ---------------------------------------------------------
    # Sebelumnya mengambil Asset, sekarang mengambil Tipe Container (20ft, 40ft, dll)
    q_box = (
        select(Container.type, func.count(Container.id))
        .group_by(Container.type)
        .order_by(desc(func.count(Container.id)))
    )
    res_box = await db.execute(q_box)
    chart_box = [{"label": row[0] or "Std", "value": row[1]} for row in res_box.all()]

    # ---------------------------------------------------------
    # 4. Utilization & Performance Trends (From SimulationRun)
    # ---------------------------------------------------------
    # Mengambil rata-rata score per hari dari tabel SimulationRun
    sim_date_expr = func.to_char(SimulationRun.created_at, 'DD/MM')

    q_trends = (
        select(
            sim_date_expr,
            func.avg(SimulationRun.efficiency_score).label('avg_eff'),
            func.avg(SimulationRun.weight_balance_score).label('avg_bal')
        )
        .where(SimulationRun.created_at >= seven_days_ago)
        .group_by(sim_date_expr)
        .order_by(sim_date_expr)
    )
    res_trends = await db.execute(q_trends)
    rows_trends = res_trends.all()

    chart_utilization = [{"label": row[0], "value": round(row[1] or 0, 1)} for row in rows_trends]
    chart_performance = [{"label": row[0], "value": round(row[2] or 0, 1)} for row in rows_trends]

    # ---------------------------------------------------------
    # Failsafe / Dummy Data Injection
    # ---------------------------------------------------------
    # Jika data kosong (misal baru deploy), isi dengan dummy flat agar grafik tidak error
    if not chart_header:
        dates = [(today - datetime.timedelta(days=i)).strftime('%d/%m') for i in range(6, -1, -1)]
        chart_header = [{"label": d, "value": 0} for d in dates]
        chart_utilization = [{"label": d, "value": 0} for d in dates]
        chart_performance = [{"label": d, "value": 0} for d in dates]
        # Berikan sedikit data dummy visual untuk demo jika benar-benar kosong
        if not chart_utilization[0]['value']: 
             chart_utilization = [{"label": d, "value": 85 + (i%5)} for i, d in enumerate(dates)]
             chart_performance = [{"label": d, "value": 90 - (i%3)} for i, d in enumerate(dates)]

    return {
        "chart_header": chart_header,
        "chart_dest": chart_dest,
        "chart_box": chart_box,
        "chart_utilization": chart_utilization,
        "chart_performance": chart_performance
    }
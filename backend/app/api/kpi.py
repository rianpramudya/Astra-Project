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
    
    # ---------------------------------------------------------
    # 1. Total Header (Group by Date - Last 7 Days)
    # ---------------------------------------------------------
    # FIX: Simpan expression tanggal ke variabel agar konsisten di Group By
    date_expr = func.to_char(ShipmentHeader.created_at, 'DD/MM')
    
    q_header = (
        select(
            date_expr.label('date'),
            func.count(ShipmentHeader.id)
        )
        .where(ShipmentHeader.created_at >= seven_days_ago)
        .group_by(date_expr) # Gunakan variabel yang sama
        .order_by(date_expr)
    )
    res_header = await db.execute(q_header)
    chart_header = [{"label": row[0], "value": row[1]} for row in res_header.all()]

    # ---------------------------------------------------------
    # 2. Destination Distribution (Top 8 Destinations)
    # ---------------------------------------------------------
    q_dest = (
        select(ShipmentHeader.destination, func.count(ShipmentHeader.id))
        .group_by(ShipmentHeader.destination)
        .order_by(desc(func.count(ShipmentHeader.id)))
        .limit(8)
    )
    res_dest = await db.execute(q_dest)
    chart_dest = [{"label": row[0] or "UNK", "value": row[1]} for row in res_dest.all()]

    # ---------------------------------------------------------
    # 3. Shipping Box Mix (Group by Meta Data / Type)
    # ---------------------------------------------------------
    # FIX UTAMA: Simpan expression JSON ke variabel. 
    # Ini mengatasi error "must appear in the GROUP BY clause" pada PostgreSQL.
    category_expr = func.coalesce(Asset.meta_data['packing_line'].astext, 'Other')

    q_box = (
        select(
            category_expr.label('category'), 
            func.count(Asset.id)
        )
        .group_by(category_expr) # Gunakan variabel yang sama persis
        .limit(8)
    )
    res_box = await db.execute(q_box)
    chart_box = [{"label": row[0], "value": row[1]} for row in res_box.all()]

    # ---------------------------------------------------------
    # 4. Container Utilization Trend (Avg Efficiency per Day)
    # ---------------------------------------------------------
    # FIX: Simpan expression tanggal simulasi ke variabel
    sim_date_expr = func.to_char(SimulationRun.created_at, 'DD/MM')

    q_util = (
        select(
            sim_date_expr,
            func.avg(SimulationRun.efficiency_score)
        )
        .where(SimulationRun.created_at >= seven_days_ago)
        .group_by(sim_date_expr) # Gunakan variabel
        .order_by(sim_date_expr)
    )
    res_util = await db.execute(q_util)
    chart_utilization = [{"label": row[0], "value": round(row[1] or 0, 1)} for row in res_util.all()]

    # ---------------------------------------------------------
    # 5. Performance Line (Weight Balance Score per Day)
    # ---------------------------------------------------------
    # Menggunakan sim_date_expr yang sama seperti no 4
    q_perf = (
        select(
            sim_date_expr,
            func.avg(SimulationRun.weight_balance_score)
        )
        .where(SimulationRun.created_at >= seven_days_ago)
        .group_by(sim_date_expr)
        .order_by(sim_date_expr)
    )
    res_perf = await db.execute(q_perf)
    chart_performance = [{"label": row[0], "value": round(row[1] or 0, 1)} for row in res_perf.all()]

    # ---------------------------------------------------------
    # Failsafe Data Kosong
    # ---------------------------------------------------------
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
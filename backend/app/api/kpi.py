# /backend/app/api/kpi.py

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, case, cast, Float
from datetime import date, timedelta, datetime

from app.database.db import get_db_session
from app.models.models import (
    ShipmentHeader, 
    Container, 
    SimulationRunLog, 
    Asset, 
    ContainerBoxPlacement,
    ItemMapping,
    Box
)

router = APIRouter()

@router.get("/dashboard-analytics")
async def get_dashboard_analytics(db: AsyncSession = Depends(get_db_session)):
    """
    Dashboard Analytics - Optimized & Hybrid Logic
    """
    
    today = date.today()
    seven_days_ago = today - timedelta(days=6)
    thirty_days_ago = today - timedelta(days=30)
    
    # =========================================================================
    # A. LOGIC UTAMA (REUSABLE EXPRESSIONS)
    # =========================================================================
    
    # 1. Hybrid Utilization Logic
    # Prioritas 1: Gunakan kolom 'volume_utilization' jika ada datanya (> 0)
    # Prioritas 2: Fallback ke hitungan (success_items / total_items) * 100 jika volume nol (misal data seed)
    hybrid_utilization_expr = case(
        (SimulationRunLog.volume_utilization > 0, SimulationRunLog.volume_utilization),
        else_=case(
            (SimulationRunLog.total_items > 0, 
             (cast(SimulationRunLog.success_items, Float) / cast(SimulationRunLog.total_items, Float)) * 100),
            else_=0
        )
    )

    # =========================================================================
    # B. SUMMARY CARDS (TOTAL KESELURUHAN)
    # =========================================================================
    
    # 1. Total Header (All Time)
    q_total_ship = select(func.count(ShipmentHeader.id))
    total_shipments = (await db.execute(q_total_ship)).scalar() or 0

    # 2. Active Destinations (All Time)
    q_total_dest = select(func.count(func.distinct(ShipmentHeader.destination)))
    total_destinations = (await db.execute(q_total_dest)).scalar() or 0

    # 3. Total Box Types (All Time) - Distinct Box ID used in Mappings
    q_total_box = select(func.count(func.distinct(ItemMapping.box_id)))
    total_box_types = (await db.execute(q_total_box)).scalar() or 0
    # Fallback: Jika belum ada mapping sama sekali, hitung master box
    if total_box_types == 0: 
        total_box_types = (await db.execute(select(func.count(Box.id)))).scalar() or 0

    # 4. Simulation Performance (All Time)
    q_sim_metrics = select(
        func.avg(SimulationRunLog.execution_time_ms),
        func.count(case((SimulationRunLog.status != 'Success', 1)))
    )
    res_sim = (await db.execute(q_sim_metrics)).first()
    avg_perf_all = round(res_sim[0], 0) if res_sim and res_sim[0] else 0
    total_issues_all = res_sim[1] if res_sim else 0

    # 5. Current Utilization (Avg Last 30 Days) using Hybrid Logic
    q_util_avg = select(func.avg(hybrid_utilization_expr)).where(SimulationRunLog.created_at >= thirty_days_ago)
    avg_utilization = (await db.execute(q_util_avg)).scalar() or 0


    # =========================================================================
    # C. CHARTS DATA (TREN 7 HARI TERAKHIR)
    # =========================================================================
    
    # 1. Chart: Header (Daily Trend)
    # Menggunakan to_char untuk grouping tanggal yang presisi di PostgreSQL
    date_expr = func.to_char(ShipmentHeader.created_at, 'DD/MM')
    
    q_header_chart = (
        select(date_expr, func.count(ShipmentHeader.id))
        .where(ShipmentHeader.created_at >= seven_days_ago)
        .group_by(date_expr)
        .order_by(date_expr)
    )
    res_header_chart = await db.execute(q_header_chart)
    rows_header = res_header_chart.all()
    
    # Mapping agar tanggal yang kosong tetap muncul (0 value)
    chart_header = []
    for i in range(7):
        d_obj = seven_days_ago + timedelta(days=i)
        d_str = d_obj.strftime('%d/%m')
        val = next((r[1] for r in rows_header if r[0] == d_str), 0)
        chart_header.append({"label": d_str, "value": val})

    # 2. Chart: Destination (Top 6 Overall)
    q_dest_chart = (
        select(ShipmentHeader.destination, func.count(ShipmentHeader.id))
        .group_by(ShipmentHeader.destination)
        .order_by(desc(func.count(ShipmentHeader.id)))
        .limit(6)
    )
    res_dest_chart = await db.execute(q_dest_chart)
    chart_dest = [{"label": (row[0] or "Unknown")[:15], "value": row[1]} for row in res_dest_chart.all()]

    # 3. Chart: Box Usage (Smart Join)
    # Logic: Join ItemMapping ke Box Master. Jika cocok, ambil Nama Box. Jika tidak, ambil Kode Box/ID.
    box_label = func.coalesce(Box.name, Box.code, ItemMapping.box_id)
    
    q_box_chart = (
        select(box_label, func.count(ItemMapping.id))
        .outerjoin(Box, Box.code == ItemMapping.box_id) # Left Join agar mapping tanpa master tetap muncul
        .group_by(box_label)
        .order_by(desc(func.count(ItemMapping.id)))
        .limit(6)
    )
    res_box_chart = await db.execute(q_box_chart)
    chart_box = [{"label": row[0] or "Unknown", "value": row[1]} for row in res_box_chart.all()]
    
    # Fallback chart jika mapping kosong (Tampilkan stok master box)
    if not chart_box:
        q_mbox = select(Box.code, func.count(Box.id)).group_by(Box.code).limit(6)
        res_mbox = await db.execute(q_mbox)
        chart_box = [{"label": row[0], "value": row[1]} for row in res_mbox.all()]

    # 4, 5, 6. Chart: Simulation Trends (Daily)
    sim_date_expr = func.to_char(SimulationRunLog.created_at, 'DD/MM')
    
    q_trends = (
        select(
            sim_date_expr,
            # Utilization (Hybrid)
            func.avg(hybrid_utilization_expr),
            # Performance (ms)
            func.avg(SimulationRunLog.execution_time_ms),
            # Late/Issue (Count of Non-Success)
            func.count(case((SimulationRunLog.status != 'Success', 1)))
        )
        .where(SimulationRunLog.created_at >= seven_days_ago)
        .group_by(sim_date_expr)
        .order_by(sim_date_expr)
    )
    res_trends = await db.execute(q_trends)
    rows_trends = res_trends.all()

    chart_utilization = []
    chart_performance = []
    chart_late = []

    for i in range(7):
        d_obj = seven_days_ago + timedelta(days=i)
        d_str = d_obj.strftime('%d/%m')
        
        row = next((r for r in rows_trends if r[0] == d_str), None)
        
        chart_utilization.append({"label": d_str, "value": round(row[1], 1) if row and row[1] else 0})
        chart_performance.append({"label": d_str, "value": round(row[2], 0) if row and row[2] else 0})
        chart_late.append({"label": d_str, "value": row[3] if row and row[3] else 0})

    return {
        "summary": {
            "total_shipments": total_shipments,
            "total_destinations": total_destinations,
            "total_box_types": total_box_types,
            "current_utilization": round(avg_utilization, 1), # Sekarang merefleksikan Volume % jika ada
            "current_performance_ms": avg_perf_all,
            "current_issues": total_issues_all
        },
        "charts": {
            "header": chart_header,
            "destination": chart_dest,
            "box": chart_box,
            "utilization": chart_utilization,
            "performance": chart_performance,
            "late": chart_late
        },
        "meta": {
            "last_updated": datetime.now().strftime("%d %B %Y - %H:%M"),
            "system_status": "Online"
        }
    }
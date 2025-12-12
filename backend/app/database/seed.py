# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/database/seed.py

import asyncio
import random
from datetime import datetime, timedelta
from app.database.db import AsyncSessionLocal, engine
from app.models.models import (
    Base, User, UserRole, 
    Container, Asset, AssetStatus,
    PackingLine, PickingLine,
    SegmentPattern, ShipmentHeader,
    ContainerArrangement, ContainerItem,
    PickingInstruction, PackingInstruction,
    SimulationRun, SimulationMode
)
from passlib.context import CryptContext

# Konfigurasi hashing password
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_data():
    """Script Seeding Terlengkap untuk Seluruh UI Dashboard."""
    print("\n🚀 [START] Memulai Seeding Data Lengkap...\n")
    
    # ---------------------------------------------------------
    # 1. HARD RESET DATABASE
    # ---------------------------------------------------------
    async with engine.begin() as conn:
        print("🔥 [1/8] Menghapus Database Lama...")
        await conn.run_sync(Base.metadata.drop_all)
        print("✨ [1/8] Membuat Tabel Baru...")
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # ---------------------------------------------------------
            # 2. SEED USER (ADMIN)
            # ---------------------------------------------------------
            print("👤 [2/8] Creating Admin User...")
            admin = User(
                name="Super Admin",
                email="admin@astra.co.id",
                password_hash=pwd_context.hash("admin123"),
                role=UserRole.admin
            )
            db.add(admin)
            await db.flush() # Flush agar ID admin terbentuk

            # ---------------------------------------------------------
            # 3. SEED MASTER DATA (Container, Parts, Lines, Pattern)
            # ---------------------------------------------------------
            print("📦 [3/8] Creating Master Data (Containers, Parts, Lines)...")
            
            # --- Containers ---
            containers = [
                Container(code="20GP", type="20ft", inner_length=5.89, inner_width=2.35, inner_height=2.39, outer_length=6.06, outer_width=2.44, outer_height=2.59, max_weight=24000, status="Available"),
                Container(code="40HC", type="40ft HC", inner_length=12.03, inner_width=2.35, inner_height=2.69, outer_length=12.19, outer_width=2.44, outer_height=2.90, max_weight=29000, status="Available")
            ]
            db.add_all(containers)
            
            # --- Picking Lines ---
            pick_lines = [
                PickingLine(code="PICK-A", description="Zone A - Fast Moving", category="S"),
                PickingLine(code="PICK-B", description="Zone B - Heavy Parts", category="XL"),
                PickingLine(code="PICK-C", description="Zone C - Electronic", category="M")
            ]
            db.add_all(pick_lines)
            
            # --- Packing Lines ---
            pack_lines = [
                PackingLine(code="PL-S-01", name="Small Line 1", category="S"),
                PackingLine(code="PL-M-01", name="Medium Line 1", category="M"),
                PackingLine(code="PL-L-01", name="Large Line 1", category="L")
            ]
            db.add_all(pack_lines)

            # --- Segment Patterns ---
            patterns = [
                SegmentPattern(name="P1-Standard", description="Standard 7 Segments", pattern_config=["P1", "2UL", "MU", "-", "-", "-", "-"]),
                SegmentPattern(name="P2-Heavy", description="Heavy Duty Config", pattern_config=["P2", "P2", "MU", "2UL", "-", "-", "-"]),
            ]
            db.add_all(patterns)

            # --- Assets (Parts Database) ---
            # Kita buat agak banyak biar tabel terlihat penuh
            assets = []
            asset_data = [
                ("PN-BUMP-001", "Front Bumper Yaris", "SKU-B01", "Plastic", "Large", 4500),
                ("PN-HEAD-002", "Headlamp Assy LED", "SKU-H02", "Electronic", "Small", 1200),
                ("PN-TIRE-003", "Radial Tire R17", "SKU-T03", "Rubber", "Medium", 9000),
                ("PN-DOOR-004", "Side Door Panel RH", "SKU-D04", "Metal", "Large", 15000),
                ("PN-WIPER-005", "Wiper Blade Set", "SKU-W05", "Rubber", "Small", 300),
                ("PN-ECU-006", "Engine Control Unit", "SKU-E06", "Electronic", "Small", 800),
                ("PN-SEAT-007", "Front Seat Leather", "SKU-S07", "Leather", "Medium", 12000),
            ]
            
            for code, name, sku, comm, line, w in asset_data:
                assets.append(Asset(
                    asset_tag=code, name=name, sku=sku,
                    weight=w, length=random.uniform(0.5, 2.0), width=0.5, height=0.4,
                    meta_data={"commodity": comm, "packing_line": line, "mu": 1, "u": random.randint(5, 50)},
                    status=AssetStatus.registered
                ))
            db.add_all(assets)
            await db.flush() # Butuh ID Pick/Pack lines nanti

            # ---------------------------------------------------------
            # 4. SEED SHIPMENT HEADERS (Untuk Halaman Shipment Header)
            # ---------------------------------------------------------
            print("🚢 [4/8] Creating Shipment Headers...")
            headers = []
            destinations = ["Port of Manila", "Toyota Thailand", "Port of Singapore", "Astra Honda Vietnam"]
            
            for i in range(15):
                vol = random.uniform(20.0, 100.0)
                item_count = random.randint(5, 20)
                headers.append(ShipmentHeader(
                    header_id=f"SH-2025-{100+i}",
                    destination=random.choice(destinations),
                    lead_time=datetime.now() + timedelta(days=random.randint(5, 30)),
                    volume=round(vol, 2),
                    shipping_box_suggestion=f"{random.randint(1,5)}x 40HC",
                    total_items=item_count,
                    total_pcs=item_count * 50,
                    status=random.choice(["Open", "Calculated", "Completed"])
                ))
            db.add_all(headers)

            # ---------------------------------------------------------
            # 5. SEED INSTRUCTIONS (Picking & Packing History)
            # ---------------------------------------------------------
            print("📋 [5/8] Creating Instruction History (Picking/Packing)...")
            
            # Picking Instructions
            for i in range(20):
                line = random.choice(pick_lines)
                part = random.choice(assets)
                db.add(PickingInstruction(
                    instruction_code=f"PICK-{datetime.now().strftime('%m')}-{1000+i}",
                    picking_line_id=line.id,
                    part_number=part.asset_tag,
                    part_name=part.name,
                    quantity_target=random.randint(10, 100),
                    quantity_picked=random.randint(0, 100),
                    status=random.choice(["Pending", "In Progress", "Completed"]),
                    priority=random.choice(["Normal", "High"])
                ))

            # Packing Instructions
            for i in range(20):
                line = random.choice(pack_lines)
                part = random.choice(assets)
                db.add(PackingInstruction(
                    instruction_code=f"PACK-{datetime.now().strftime('%m')}-{2000+i}",
                    packing_line_id=line.id,
                    part_number=part.asset_tag,
                    part_name=part.name,
                    box_type="Carton Box A",
                    quantity_target=random.randint(10, 100),
                    quantity_packed=random.randint(0, 100),
                    status=random.choice(["Pending", "Packing", "Completed"]),
                    priority=random.choice(["Normal", "High"])
                ))

            # ---------------------------------------------------------
            # 6. SEED CONTAINER ARRANGEMENT & ITEMS (3D Simulation Data)
            # ---------------------------------------------------------
            print("🧊 [6/8] Creating 3D Simulation Data...")
            
            # Arrangement 1 (Contoh)
            arr1 = ContainerArrangement(
                name="Plan Export TPCAP 01",
                total_containers=2,
                total_destinations=1,
                created_by=admin.id
            )
            db.add(arr1)
            await db.flush()

            # Item dalam Arrangement
            c_item1 = ContainerItem(
                arrangement_id=arr1.id,
                destination="TPCAP", renban_no="SPD1", sa="ONE", container_size="40HC",
                pattern_id=patterns[0].id, # P1-Standard
                si_no="SI-2023-001", seal_no="SL-999", tare=3800
            )
            c_item2 = ContainerItem(
                arrangement_id=arr1.id,
                destination="TPCAP", renban_no="SPD2", sa="ONE", container_size="40HC",
                pattern_id=patterns[1].id, # P2-Heavy
                si_no="SI-2023-002", seal_no="SL-888", tare=3850
            )
            db.add_all([c_item1, c_item2])

            # ---------------------------------------------------------
            # 7. SEED SIMULATION RUNS (KPI Dashboard Data)
            # ---------------------------------------------------------
            print("📊 [7/8] Creating KPI Dummy Data...")
            
            # Buat data mundur 7 hari ke belakang untuk grafik
            base_time = datetime.now()
            for i in range(10):
                run_date = base_time - timedelta(days=i)
                db.add(SimulationRun(
                    user_id=admin.id,
                    mode=SimulationMode.packing,
                    efficiency_score=random.uniform(70.0, 98.0),
                    weight_balance_score=random.uniform(60.0, 95.0),
                    duration_seconds=random.uniform(1.5, 5.0),
                    created_at=run_date
                ))

            # ---------------------------------------------------------
            # 8. COMMIT FINAL
            # ---------------------------------------------------------
            await db.commit()
            print("\n✅ [8/8] SEEDING COMPLETE! Database Ready.")
            print("👉 Login Admin: admin@astra.co.id / admin123")
            print("==========================================\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR saat seeding: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(seed_data())
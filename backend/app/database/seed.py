# /backend/app/database/seed.py

import asyncio
import random
from datetime import datetime, timedelta
from sqlalchemy import select
from passlib.context import CryptContext

# Import Database & Models
from app.database.db import AsyncSessionLocal, engine
from app.models.models import (
    Base, User, UserRole,
    AssetCategory, Asset, AssetStatus,
    Container, Box, 
    SegmentPattern, Segment,
    PickingLine, PackingLine,
    Location, LocationType,
    SimulationRun, SimulationMode,
    MiddlewareDevice,
    ContainerArrangement, ContainerItem,
    ShipmentHeader,
    PickingInstruction, PackingInstruction,
    ContainerBoxPlacement
)

# ==============================================================================
# CONFIGURATION
# ==============================================================================
TOTAL_ASSETS_TO_GENERATE = 500  
TOTAL_KPI_DAYS = 365            
TOTAL_SHIPMENTS = 50            
PWD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==============================================================================
# DATA DICTIONARIES
# ==============================================================================
CAR_MODELS = ["Avanza", "Veloz", "Innova Zenix", "Fortuner", "Rush", "Raize", "Agya", "Calya", "Hilux", "Vios"]
PART_TYPES = [
    ("Bumper Front", "Plastic", 8.5, 180, 50, 45),
    ("Bumper Rear", "Plastic", 7.2, 175, 45, 40),
    ("Headlamp Assy LH", "Electronic", 3.5, 60, 40, 35),
    ("Headlamp Assy RH", "Electronic", 3.5, 60, 40, 35),
    ("Door Panel FR-RH", "Metal", 12.0, 110, 15, 90),
    ("Door Panel FR-LH", "Metal", 12.0, 110, 15, 90),
    ("Engine Hood", "Metal", 15.5, 140, 10, 100),
    ("Fender LH", "Metal", 4.5, 90, 10, 70),
    ("Radiator Assy", "Metal", 6.8, 70, 15, 50),
    ("ECU Engine Control", "Electronic", 1.2, 25, 20, 5),
    ("Shock Absorber Front", "Metal", 5.5, 60, 15, 15),
    ("Fuel Tank Assy", "Metal", 18.0, 100, 60, 30),
    ("Dashboard Assy", "Plastic", 22.0, 160, 50, 60),
    ("Steering Wheel", "Plastic", 2.5, 40, 40, 15),
]

DESTINATIONS = [
    "Toyota Motor Philippines", "Toyota Motor Thailand", "Toyota Motor Vietnam",
    "Port of Tanjung Priok", "Port of Patimban", "Port of Singapore", "Port of Nagoya"
]

CONTAINER_PREFIXES = ["TCNU", "MSKU", "MAEU", "COSU", "SUDU", "TEMU"]

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def generate_sku(model, part_name):
    prefix = str(random.randint(10000, 99999))
    suffix = str(random.randint(10000, 99999))
    short_model = model[:3].upper()
    return f"{prefix}-{short_model}-{suffix}"

def random_date(start_date, end_date):
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    return start_date + timedelta(days=random_number_of_days)

async def seed_data():
    print("\n" + "█"*80)
    print("🚀 ASTRA PROJECT ULTIMATE SEEDER INITIATED (FIXED VERSION)")
    print("   Target: Full Professional UI Population")
    print("█"*80 + "\n")

    # ------------------------------------------------------------------
    # 1. DATABASE RESET (NUCLEAR OPTION)
    # ------------------------------------------------------------------
    async with engine.begin() as conn:
        print("🔥 [1/15] Wiping Database schema (DROP ALL)...")
        # Force drop cascade untuk memastikan bersih
        await conn.run_sync(Base.metadata.drop_all)
        print("🏗️  [2/15] Rebuilding Database schema (CREATE ALL)...")
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # ------------------------------------------------------------------
            # 2. USERS (FIXED & RANDOM) - NOW WITH CHECK
            # ------------------------------------------------------------------
            print("👤 [3/15] Seeding Users...")
            
            # List user yang akan dibuat
            users_to_create = [
                {"name": "Super Admin", "email": "admin@astra.co.id", "role": UserRole.admin},
                {"name": "Rian Pramudya", "email": "rian@astra.co.id", "role": UserRole.admin},
                {"name": "Logistics Operator", "email": "op@astra.co.id", "role": UserRole.operator},
                {"name": "Viewer Dashboard", "email": "view@astra.co.id", "role": UserRole.viewer},
                # Random Users (Hardcoded biar ga duplikat saat random generate)
                {"name": "Budi Santoso", "email": "budi.santoso@astra.co.id", "role": UserRole.operator},
                {"name": "Siti Wijaya", "email": "siti.wijaya@astra.co.id", "role": UserRole.operator},
                {"name": "Agus Pratama", "email": "agus.pratama@astra.co.id", "role": UserRole.operator},
            ]
            
            created_users = []
            for u_data in users_to_create:
                # Cek dulu apakah email sudah ada (Safety check)
                existing = await db.execute(select(User).where(User.email == u_data["email"]))
                if not existing.scalars().first():
                    new_user = User(
                        name=u_data["name"],
                        email=u_data["email"],
                        password_hash=PWD_CONTEXT.hash("password"), # Default pass
                        role=u_data["role"]
                    )
                    db.add(new_user)
                    created_users.append(new_user)
            
            await db.flush() # Simpan user agar dapat ID
            
            # Ambil admin user untuk referensi created_by
            admin_user = created_users[0] if created_users else (await db.execute(select(User).limit(1))).scalars().first()

            # ------------------------------------------------------------------
            # 3. LOCATIONS
            # ------------------------------------------------------------------
            print("📍 [4/15] Seeding Warehouse Locations...")
            
            wh_main = Location(name="Main Warehouse Sunter", type=LocationType.warehouse, coordinate_x=0, coordinate_y=0, coordinate_z=0)
            db.add(wh_main)
            await db.flush()

            zones = ["Inbound Area", "Rack A (Plastic)", "Rack B (Metal)", "Rack C (Elec)", "Outbound Staging", "Quarantine"]
            for idx, zone in enumerate(zones):
                loc = Location(name=zone, type=LocationType.room, parent_id=wh_main.id, coordinate_x=idx*100, coordinate_y=0)
                db.add(loc)
            await db.flush()

            # ------------------------------------------------------------------
            # 4. MASTER DATA (Categories, Lines, Patterns)
            # ------------------------------------------------------------------
            print("🏭 [5/15] Seeding Master Data Configuration...")
            
            # Categories
            cats = {
                "Plastic": AssetCategory(name="Plastic Parts", description="Injection molding parts"),
                "Metal": AssetCategory(name="Metal Parts", description="Stamping parts"),
                "Electronic": AssetCategory(name="Electronic Parts", description="Wiring harness, ECU"),
                "Chemical": AssetCategory(name="Fluids & Chemicals", description="Oils, coolants")
            }
            db.add_all(cats.values())
            await db.flush()

            # Picking Lines
            pick_lines = []
            for i in range(1, 4):
                pick_lines.append(PickingLine(code=f"PK-L{i:02d}", description=f"Picking Lane {i}", category="S"))
            db.add_all(pick_lines)

            # Packing Lines
            pack_lines = []
            for i in range(1, 4):
                pack_lines.append(PackingLine(code=f"PCK-A{i:02d}", name=f"Packing Station Alpha {i}", category="M"))
            db.add_all(pack_lines)

            # Segment Patterns
            patterns = [
                SegmentPattern(name="STD-7-SEG", description="Standard 7 Segments", pattern_config=["A", "B", "C", "D", "E", "F", "G"], is_active=True),
                SegmentPattern(name="HVY-MIX", description="Heavy Mixed", pattern_config=["M1", "M2", "-", "P1", "P2", "-", "E1"], is_active=True),
            ]
            db.add_all(patterns)
            await db.flush()

            # ------------------------------------------------------------------
            # 5. ASSETS (PARTS DATABASE)
            # ------------------------------------------------------------------
            print(f"⚙️  [6/15] Generating {TOTAL_ASSETS_TO_GENERATE} Assets...")
            
            # Asset Spesifik untuk Simulasi
            sim_assets = [
                Asset(asset_tag="SIM-BOX-STD", name="Standard Simulation Box", sku="SIM-001",
                      weight=25.0, length=58.0, width=58.0, height=58.0,
                      meta_data={"commodity": "General", "color": "#3b82f6"},
                      category_id=cats["Plastic"].id, status=AssetStatus.registered, owner_id=admin_user.id),
                Asset(asset_tag="SIM-BOX-SML", name="Small Simulation Box", sku="SIM-002",
                      weight=10.0, length=29.0, width=29.0, height=29.0,
                      meta_data={"commodity": "Electronic", "color": "#eab308"},
                      category_id=cats["Electronic"].id, status=AssetStatus.registered, owner_id=admin_user.id)
            ]
            db.add_all(sim_assets)
            
            # Asset Random
            generated_assets = []
            for i in range(TOTAL_ASSETS_TO_GENERATE):
                model = random.choice(CAR_MODELS)
                p_name, p_type, weight_base, l_base, w_base, h_base = random.choice(PART_TYPES)
                l, w, h = l_base + random.uniform(-2, 2), w_base + random.uniform(-2, 2), h_base + random.uniform(-2, 2)
                
                asset = Asset(
                    asset_tag=f"PN-{random.randint(1000,9999)}-{i}",
                    name=f"{p_name} - {model}",
                    sku=generate_sku(model, p_name),
                    description=f"OEM Part for {model}",
                    weight=round(weight_base, 2),
                    length=round(l, 1), width=round(w, 1), height=round(h, 1),
                    meta_data={"commodity": p_type, "supplier": "Astra Vendor"},
                    category_id=cats[p_type].id,
                    status=random.choice(list(AssetStatus)),
                    owner_id=admin_user.id
                )
                generated_assets.append(asset)
            
            db.add_all(generated_assets)
            await db.flush()

            # ------------------------------------------------------------------
            # 6. BOXES & CONTAINERS
            # ------------------------------------------------------------------
            print("📦 [7/15] Seeding Containers & Boxes...")
            
            boxes = [Box(code="BOX-S", name="Small Carton", type="carton", inner_length=30, inner_width=30, inner_height=30)]
            db.add_all(boxes)

            # Container Full 3D
            cont_full_3d = Container(
                code="CONT-FULL-3D", type="20ft",
                inner_length=589, inner_width=235, inner_height=239,
                outer_length=606, outer_width=244, outer_height=259,
                max_weight=24000, status="Loading"
            )
            db.add(cont_full_3d)
            
            # Random Containers
            for i in range(10):
                c = Container(
                    code=f"{random.choice(CONTAINER_PREFIXES)} {random.randint(100000, 999999)}-{random.randint(0,9)}",
                    type=random.choice(["20ft", "40ft", "40HC"]),
                    inner_length=1203, inner_width=235, inner_height=269,
                    status=random.choice(["Empty", "Full", "In Transit"])
                )
                db.add(c)
            await db.flush()

            # ------------------------------------------------------------------
            # 7. SEGMENTS FOR 3D
            # ------------------------------------------------------------------
            print("🧩 [9/15] Configuring Segments...")
            segments_3d = []
            seg_len = 589 / 7
            for i, name in enumerate(["A", "B", "C", "D", "E", "F", "G"]):
                seg = Segment(
                    container_id=cont_full_3d.id, name=name,
                    fill_percentage=0.0, weight_balance=0.0,
                    meta_data={"start_x": i * seg_len, "end_x": (i + 1) * seg_len}
                )
                segments_3d.append(seg)
                db.add(seg)
            await db.flush()

            # ------------------------------------------------------------------
            # 8. [CRITICAL] 3D SIMULATION FILLING
            # ------------------------------------------------------------------
            print("🧊 [10/15] Running 3D Packing Simulation...")
            placements = []
            current_x = 0.0
            max_x, max_y, max_z = 589.0 - 2, 239.0 - 2, 235.0 - 2
            assets_pool = [sim_assets[0], sim_assets[1], sim_assets[0]] # Std & Small box
            
            count_box = 0 # Initialize count_box here

            while current_x < max_x - 50:
                current_asset = assets_pool[int(current_x) % len(assets_pool)]
                box_l, box_w, box_h = current_asset.length, current_asset.width, current_asset.height
                
                current_y = 0.0
                while current_y < max_y - box_h:
                    current_z = 0.0
                    while current_z < max_z - box_w:
                        seg_index = min(int(current_x / seg_len), 6)
                        target_seg = segments_3d[seg_index]
                        
                        placement = ContainerBoxPlacement(
                            container_id=cont_full_3d.id,
                            segment_id=target_seg.id,
                            asset_id=current_asset.id,
                            x=current_x, y=current_y, z=current_z,
                            length=box_l, width=box_w, height=box_h, rotation="0",
                            meta_data={"type": current_asset.meta_data.get("commodity")}
                        )
                        placements.append(placement)
                        count_box += 1 # Increment box count
                        current_z += box_w + 1.0
                    current_y += box_h + 1.0
                current_x += box_l + 1.0
            
            db.add_all(placements)

            # ------------------------------------------------------------------
            # 9. ARRANGEMENT & MAPPINGS
            # ------------------------------------------------------------------
            print("📑 [11/15] Creating Arrangement...")
            arrangement = ContainerArrangement(
                name=f"Plan Export {datetime.now().strftime('%B %Y')}",
                total_containers=1, total_destinations=1, created_by=admin_user.id
            )
            db.add(arrangement)
            await db.flush()
            
            c_item = ContainerItem(
                arrangement_id=arrangement.id,
                destination="Toyota Motor Thailand", renban_no="RBN-2025-001",
                container_id=cont_full_3d.id, pattern_id=patterns[0].id
            )
            db.add(c_item)

            # ------------------------------------------------------------------
            # 10. SHIPMENT HEADERS (FIXED UNIQUE ID LOGIC)
            # ------------------------------------------------------------------
            print(f"🚢 [12/15] Creating {TOTAL_SHIPMENTS} Shipment Headers...")
            
            generated_header_ids = set() # Keep track of generated IDs
            shipment_headers = []
            statuses = ["Open", "Allocated", "Vanning", "Gate In", "Shipped", "Completed"]
            
            for i in range(TOTAL_SHIPMENTS):
                date_created = random_date(datetime.now() - timedelta(days=90), datetime.now())
                dest = random.choice(DESTINATIONS)
                
                # Generate UNIQUE header_id
                while True:
                    hid = f"SH-{date_created.strftime('%y%m')}-{random.randint(1000,9999)}"
                    if hid not in generated_header_ids:
                        generated_header_ids.add(hid)
                        break
                
                sh = ShipmentHeader(
                    header_id=hid,
                    destination=dest,
                    lead_time=date_created + timedelta(days=random.randint(7, 45)),
                    volume=random.uniform(15.0, 65.0),
                    shipping_box_suggestion=f"{random.randint(1,4)}x 40HC",
                    total_items=random.randint(50, 500),
                    total_pcs=random.randint(500, 5000),
                    status=random.choice(statuses),
                    created_at=date_created
                )
                shipment_headers.append(sh)
            db.add_all(shipment_headers)

            # ------------------------------------------------------------------
            # 11. KPI DATA
            # ------------------------------------------------------------------
            print(f"📊 [13/15] Generating KPI Data...")
            curr_date = datetime.now() - timedelta(days=TOTAL_KPI_DAYS)
            kpi_data = [] # List to hold simulation runs
            for i in range(TOTAL_KPI_DAYS):
                if i % 2 == 0: # Generate tiap 2 hari biar ga kebanyakan
                    kpi_data.append(SimulationRun(
                        user_id=admin_user.id,
                        mode=SimulationMode.packing,
                        efficiency_score=random.uniform(70, 99),
                        weight_balance_score=random.uniform(60, 95),
                        duration_seconds=random.uniform(1.5, 8.0),
                        created_at=curr_date
                    ))
                curr_date += timedelta(days=1)
            
            db.add_all(kpi_data)

            # ------------------------------------------------------------------
            # 12. MIDDLEWARE & TASKS
            # ------------------------------------------------------------------
            print("📡 [14/15] Finalizing Tasks & IoT Devices...")
            db.add(MiddlewareDevice(name="RFID Gate 01", type="RFID", status="online"))
            
            for i in range(50):
                db.add(PickingInstruction(
                    instruction_code=f"PK-{i:03d}",
                    picking_line_id=pick_lines[0].id,
                    part_number=generated_assets[i].sku,
                    quantity_target=100, quantity_picked=random.randint(0,100),
                    status="Pending"
                ))

            # ------------------------------------------------------------------
            # 13. COMMIT
            # ------------------------------------------------------------------
            await db.commit()
            print("\n" + "="*80)
            print("✅ SEEDING COMPLETE SUCCESSFULLY!")
            print("   - Database is clean and populated.")
            print("   - Users: admin@astra.co.id / password")
            print("   - Container 3D: CONT-FULL-3D")
            print(f"   - Total Boxes Packed: {count_box}")
            print("="*80 + "\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR DURING SEEDING: {e}")
            await db.rollback()
            raise e

if __name__ == "__main__":
    asyncio.run(seed_data())
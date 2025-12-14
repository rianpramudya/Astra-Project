# /backend/app/database/seed.py

import asyncio
import random
import json
from datetime import datetime, timedelta
from sqlalchemy import select
from passlib.context import CryptContext

# Import Database
from app.database.db import AsyncSessionLocal, engine

# Import Models
from app.models.models import (
    Base, User, UserRole,
    AssetCategory, Asset, AssetStatus, AssetIdentifier, AssetIdentifierType,
    Container, Box, 
    SegmentPattern, Segment,
    PickingLine, PackingLine,
    Location, LocationType,
    Transaction, TransactionType, AssetLocation,
    SimulationSession, SimulationRun, SimulationMode, SimulationItem, SimulationResult,
    MiddlewareDevice, MiddlewareEvent,
    ContainerArrangement, ContainerItem, ContainerSimulationPart,
    ShipmentHeader, ItemMapping,
    PickingInstruction, PackingInstruction,
    ContainerBoxPlacement
)

# ==============================================================================
# CONFIGURATION
# ==============================================================================
TOTAL_ASSETS_TO_GENERATE = 400
TOTAL_KPI_DAYS = 30
TOTAL_SHIPMENTS = 30
PWD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==============================================================================
# DATA DICTIONARIES
# ==============================================================================
CAR_MODELS = ["Avanza", "Veloz", "Innova Zenix", "Fortuner", "Rush", "Raize", "Hilux"]

# Format: (Name, Category, Weight, L, W, H, HexColor)
PART_TYPES = [
    ("Bumper Front", "Plastic", 8.5, 180, 50, 45, "#EF4444"),      # Red
    ("Bumper Rear", "Plastic", 7.2, 175, 45, 40, "#F87171"),       # Light Red
    ("Headlamp Assy LH", "Electronic", 3.5, 60, 40, 35, "#FBBF24"), # Amber
    ("Headlamp Assy RH", "Electronic", 3.5, 60, 40, 35, "#F59E0B"), # Orange
    ("Door Panel FR-RH", "Metal", 12.0, 110, 15, 90, "#60A5FA"),    # Blue
    ("Door Panel FR-LH", "Metal", 12.0, 110, 15, 90, "#3B82F6"),    # Blue
    ("Engine Hood", "Metal", 15.5, 140, 10, 100, "#1D4ED8"),        # Dark Blue
    ("Radiator Assy", "Metal", 6.8, 70, 15, 50, "#64748B"),         # Slate
    ("ECU Engine Control", "Electronic", 1.2, 25, 20, 5, "#10B981"),# Emerald
    ("Fuel Tank Assy", "Metal", 18.0, 100, 60, 30, "#A855F7"),      # Purple
    ("Dashboard Assy", "Plastic", 22.0, 160, 50, 60, "#EC4899"),    # Pink
]

DESTINATIONS = [
    "Toyota Motor Philippines", "Toyota Motor Thailand", "Toyota Motor Vietnam",
    "Port of Tanjung Priok", "Port of Nagoya"
]

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def generate_sku(model, part_name, unique_id):
    # Tambahkan unique_id ke SKU untuk menghindari duplicate constraint juga
    short_model = model[:3].upper()
    return f"{unique_id}-{short_model}"

def random_date(start_date, end_date):
    days = (end_date - start_date).days
    if days <= 0: return start_date
    return start_date + timedelta(days=random.randrange(days))

async def seed_data():
    print("\n" + "█"*80)
    print("🚀 ASTRA PROJECT ULTIMATE SEEDER V3.1 (FIXED DUPLICATE)")
    print("   Status: Fixing IntegrityError by using sequential IDs")
    print("█"*80 + "\n")

    # ------------------------------------------------------------------
    # 1. DATABASE RESET
    # ------------------------------------------------------------------
    async with engine.begin() as conn:
        print("🔥 [1/14] Resetting Database Schema...")
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # ------------------------------------------------------------------
            # 2. USERS
            # ------------------------------------------------------------------
            print("👤 [2/14] Seeding Users...")
            users = [
                User(name="Super Admin", email="admin@astra.co.id", password_hash=PWD_CONTEXT.hash("password"), role=UserRole.admin),
                User(name="Rian Pramudya", email="rian@astra.co.id", password_hash=PWD_CONTEXT.hash("password"), role=UserRole.admin),
                User(name="Logistics Operator", email="op@astra.co.id", password_hash=PWD_CONTEXT.hash("password"), role=UserRole.operator),
            ]
            db.add_all(users)
            await db.flush()
            admin = users[0]

            # ------------------------------------------------------------------
            # 3. LOCATIONS
            # ------------------------------------------------------------------
            print("📍 [3/14] Seeding Locations...")
            wh_main = Location(name="Main Warehouse Sunter", type=LocationType.warehouse, coordinate_x=0, coordinate_y=0, coordinate_z=0)
            db.add(wh_main)
            await db.flush()

            sub_locs = []
            for z in ["Receiving", "Rack A", "Rack B", "Rack C", "Shipping Area"]:
                sub_locs.append(Location(name=z, type=LocationType.room, parent_id=wh_main.id))
            db.add_all(sub_locs)
            await db.flush()

            # ------------------------------------------------------------------
            # 4. MASTER DATA
            # ------------------------------------------------------------------
            print("🏭 [4/14] Seeding Master Data...")
            
            # Categories
            cats = {
                "Plastic": AssetCategory(name="Plastic Parts", description="Injection molding"),
                "Metal": AssetCategory(name="Metal Parts", description="Stamping"),
                "Electronic": AssetCategory(name="Electronic Parts", description="Wiring/ECU"),
            }
            db.add_all(cats.values())
            await db.flush()

            # Lines
            pick_line = PickingLine(code="PK-01", description="Main Picking Line", category="S")
            pack_line = PackingLine(code="PCK-01", name="Export Packing", category="M")
            db.add_all([pick_line, pack_line])

            # Patterns
            pattern = SegmentPattern(name="STD-7-SEG", description="7 Segments Config", pattern_config=["A", "B", "C", "D", "E", "F", "G"])
            db.add(pattern)

            # Boxes
            box_std = Box(code="BOX-STD", name="Standard Carton", inner_length=58, inner_width=58, inner_height=58, owner_id=admin.id)
            db.add(box_std)
            await db.flush()

            # ------------------------------------------------------------------
            # 5. ASSETS & IDENTIFIERS (FIXED DUPLICATE ISSUE)
            # ------------------------------------------------------------------
            print(f"⚙️  [5/14] Generating {TOTAL_ASSETS_TO_GENERATE} Assets with SEQUENTIAL IDs...")
            
            # Asset Khusus Simulasi
            sim_assets = []
            sim_configs = [
                ("SIM-BOX-BLUE", "Plastic", "#3B82F6"),
                ("SIM-BOX-RED", "Metal", "#EF4444"),
                ("SIM-BOX-YEL", "Electronic", "#EAB308")
            ]
            
            for tag, cat_key, color in sim_configs:
                a = Asset(
                    asset_tag=tag, name=f"Sim Box {cat_key}", sku=f"SIM-{cat_key[:3].upper()}",
                    weight=10, length=58, width=58, height=58,
                    meta_data={"color": color, "commodity": cat_key},
                    category_id=cats[cat_key].id, owner_id=admin.id,
                    current_location_id=wh_main.id
                )
                sim_assets.append(a)
            db.add_all(sim_assets)
            await db.flush()

            # Identifiers for Sim Assets
            for sa in sim_assets:
                db.add(AssetIdentifier(asset_id=sa.id, type=AssetIdentifierType.barcode, identifier=sa.sku))
                db.add(AssetIdentifier(asset_id=sa.id, type=AssetIdentifierType.uhf_rfid, identifier=f"RF-{sa.sku}"))

            # Random Assets (FIX: Menggunakan iterator i untuk memastikan unique)
            generated_assets = []
            start_id = 10001 # Start sequence
            
            for i in range(TOTAL_ASSETS_TO_GENERATE):
                current_id = start_id + i
                model = random.choice(CAR_MODELS)
                p_name, p_type, wgt, l_base, w_base, h_base, hex_c = random.choice(PART_TYPES)
                l, w, h = l_base + random.uniform(-1,1), w_base + random.uniform(-1,1), h_base + random.uniform(-1,1)
                
                # FIX: Gunakan current_id bukan random.randint
                unique_tag = f"AST-{current_id}" 
                unique_sku = generate_sku(model, p_name, current_id)

                asset = Asset(
                    asset_tag=unique_tag,
                    name=f"{p_name} - {model}",
                    sku=unique_sku,
                    weight=round(wgt, 2), length=round(l, 1), width=round(w, 1), height=round(h, 1),
                    meta_data={"color": hex_c, "commodity": p_type},
                    category_id=cats[p_type].id,
                    status=random.choice(list(AssetStatus)),
                    owner_id=admin.id,
                    current_location_id=wh_main.id
                )
                generated_assets.append(asset)
            
            db.add_all(generated_assets)
            await db.flush()

            # Identifiers for Random Assets
            identifiers = []
            for asset in generated_assets:
                # Pastikan identifier juga unik (pakai SKU yg sudah unik)
                identifiers.append(AssetIdentifier(asset_id=asset.id, type=AssetIdentifierType.barcode, identifier=asset.sku))
            db.add_all(identifiers)
            await db.flush()

            # ------------------------------------------------------------------
            # 6. CONTAINER & SEGMENTS
            # ------------------------------------------------------------------
            print("📦 [6/14] Seeding Main 3D Container...")
            
            cont_3d = Container(
                code="CONT-DEMO-3D", type="20ft",
                inner_length=589, inner_width=235, inner_height=239,
                outer_length=606, outer_width=244, outer_height=259,
                max_weight=24000, status="loading"
            )
            db.add(cont_3d)
            await db.flush()

            segments = []
            seg_len = 589 / 7
            for i, name in enumerate(["A", "B", "C", "D", "E", "F", "G"]):
                seg = Segment(
                    container_id=cont_3d.id, name=name,
                    fill_percentage=0.0, weight_balance=0.0,
                    meta_data={"start_x": i * seg_len, "end_x": (i + 1) * seg_len}
                )
                segments.append(seg)
            db.add_all(segments)
            await db.flush()

            # ------------------------------------------------------------------
            # 7. PLANNING
            # ------------------------------------------------------------------
            print("📑 [7/14] Creating Arrangement Plan...")
            arrangement = ContainerArrangement(
                name="Plan Export Thailand Dec 2025",
                total_containers=1, total_destinations=1, created_by=admin.id
            )
            db.add(arrangement)
            await db.flush()

            cont_item = ContainerItem(
                arrangement_id=arrangement.id,
                destination="Toyota Motor Thailand", renban_no="RBN-001",
                container_id=cont_3d.id, pattern_id=pattern.id
            )
            db.add(cont_item)
            await db.flush()

            sim_parts_request = []
            for i in range(50): 
                asset_ref = sim_assets[i % 3] 
                sp = ContainerSimulationPart(
                    container_item_id=cont_item.id,
                    asset_id=asset_ref.id,
                    target_segment=random.choice(["A", "B", "C", "D"]),
                    quantity=random.randint(5, 10),
                    priority=1
                )
                sim_parts_request.append(sp)
            db.add_all(sim_parts_request)
            await db.flush()

            # ------------------------------------------------------------------
            # 8. EXECUTION (3D PLACEMENT)
            # ------------------------------------------------------------------
            print("🧊 [8/14] Placing Boxes in 3D Space...")
            placements = []
            current_x = 0.0
            limit_x = 400.0 
            box_count = 0
            assets_pool = sim_assets 

            while current_x < limit_x:
                curr_asset = assets_pool[int(current_x) % len(assets_pool)]
                l, w, h = curr_asset.length, curr_asset.width, curr_asset.height
                
                curr_y = 0.0
                while curr_y < 239 - h:
                    curr_z = 0.0
                    while curr_z < 235 - w:
                        seg_idx = min(int(current_x / seg_len), 6)
                        pl = ContainerBoxPlacement(
                            container_id=cont_3d.id,
                            segment_id=segments[seg_idx].id,
                            asset_id=curr_asset.id,
                            x=current_x, y=curr_y, z=curr_z,
                            length=l, width=w, height=h, rotation="0",
                            meta_data={"color": curr_asset.meta_data["color"]}
                        )
                        placements.append(pl)
                        box_count += 1
                        curr_z += w + 1
                    curr_y += h + 1
                current_x += l + 1
            
            db.add_all(placements)
            await db.flush()

            # ------------------------------------------------------------------
            # 9. SHIPMENTS (FIXED DUPLICATE ISSUE)
            # ------------------------------------------------------------------
            print(f"🚢 [9/14] Creating {TOTAL_SHIPMENTS} Shipment Headers...")
            shipments = []
            for i in range(TOTAL_SHIPMENTS):
                d_created = random_date(datetime.now()-timedelta(days=60), datetime.now())
                
                # FIX: Sequential Header ID
                header_seq = 1000 + i
                h_id = f"SH-{d_created.strftime('%y%m')}-{header_seq}"
                
                sh = ShipmentHeader(
                    header_id=h_id,
                    destination=random.choice(DESTINATIONS),
                    lead_time=d_created + timedelta(days=15),
                    volume=random.uniform(20, 60),
                    total_items=random.randint(100, 500),
                    status=random.choice(["Open", "Vanning", "Shipped"]),
                    created_at=d_created
                )
                shipments.append(sh)
            db.add_all(shipments)

            # ------------------------------------------------------------------
            # 10. INSTRUCTIONS
            # ------------------------------------------------------------------
            print("📋 [10/14] Generating Task Instructions...")
            instructions = []
            for i in range(30):
                target_asset = generated_assets[i]
                pi = PickingInstruction(
                    instruction_code=f"PK-INST-{100+i}", # Sequential ID
                    picking_line_id=pick_line.id,
                    part_number=target_asset.sku,
                    part_name=target_asset.name,
                    quantity_target=50,
                    quantity_picked=random.randint(0, 50),
                    status=random.choice(["Pending", "In Progress", "Completed"])
                )
                instructions.append(pi)
            db.add_all(instructions)

            # ------------------------------------------------------------------
            # 11. MIDDLEWARE
            # ------------------------------------------------------------------
            print("📡 [11/14] Seeding IoT Devices & Events...")
            mw = MiddlewareDevice(name="RFID Gate Inbound", type="RFID_FIXED", status="online", ip_address="192.168.1.50")
            db.add(mw)
            await db.flush()

            events = []
            for i in range(20):
                events.append(MiddlewareEvent(
                    device_id=mw.id,
                    raw_data="EPC: 30395...",
                    parsed_data={"tag": generated_assets[i].sku, "rssi": -60},
                    timestamp=datetime.now() - timedelta(minutes=i*10)
                ))
            db.add_all(events)

            # ------------------------------------------------------------------
            # 12. TRANSACTIONS
            # ------------------------------------------------------------------
            print("📜 [12/14] Generating Transaction History...")
            txs = []
            for i in range(20):
                txs.append(Transaction(
                    asset_id=generated_assets[i].id,
                    user_id=admin.id,
                    type=TransactionType.in_,
                    to_location=wh_main.id,
                    timestamp=datetime.now() - timedelta(days=i)
                ))
            db.add_all(txs)

            # ------------------------------------------------------------------
            # 13. KPIs
            # ------------------------------------------------------------------
            print("📊 [13/14] Generating KPI Data...")
            runs = []
            curr_d = datetime.now() - timedelta(days=TOTAL_KPI_DAYS)
            for i in range(TOTAL_KPI_DAYS):
                runs.append(SimulationRun(
                    user_id=admin.id,
                    mode=SimulationMode.packing,
                    efficiency_score=random.uniform(75, 98),
                    weight_balance_score=random.uniform(60, 90),
                    duration_seconds=random.uniform(2.0, 10.0),
                    created_at=curr_d
                ))
                curr_d += timedelta(days=1)
            db.add_all(runs)

            # ------------------------------------------------------------------
            # 14. COMMIT
            # ------------------------------------------------------------------
            await db.commit()
            print("\n" + "="*80)
            print("✅ SEEDING COMPLETE SUCCESSFULLY!")
            print(f"   - Assets Generated: {len(generated_assets) + len(sim_assets)}")
            print(f"   - 3D Boxes Placed: {box_count}")
            print(f"   - Container ID: {cont_3d.code}")
            print("="*80 + "\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR: {e}")
            await db.rollback()
            raise e

if __name__ == "__main__":
    asyncio.run(seed_data())
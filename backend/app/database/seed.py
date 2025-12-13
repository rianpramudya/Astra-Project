# /backend/app/database/seed.py

import asyncio
import random
from datetime import datetime, timedelta
from app.database.db import AsyncSessionLocal, engine
from app.models.models import (
    Base, User, UserRole,
    AssetCategory, Asset, AssetStatus, AssetIdentifier, AssetIdentifierType,
    Container, Box, 
    SegmentPattern, Segment,
    PickingLine, PackingLine,
    Location, LocationType,
    Transaction, TransactionType,
    SimulationSession, SimulationRun, SimulationMode,
    MiddlewareDevice, MiddlewareEvent,
    ContainerArrangement, ContainerItem,
    ShipmentHeader, ItemMapping,
    PickingInstruction, PackingInstruction,
    ContainerBoxPlacement, ContainerSimulationPart
)
from passlib.context import CryptContext

# Konfigurasi hashing password
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_data():
    """
    ULTIMATE SEEDER: Full UI Population + 100% Filled 3D Container
    """
    print("\n" + "="*70)
    print("🚀 MEMULAI SEEDING ASTRA PROJECT (TARGET: CONT-FULL-3D PENUH)")
    print("="*70 + "\n")
    
    # ------------------------------------------------------------------
    # 1. HARD RESET (Hapus & Buat Ulang Tabel)
    # ------------------------------------------------------------------
    async with engine.begin() as conn:
        print("🔥 [1/12] Menghapus Database Lama...")
        await conn.run_sync(Base.metadata.drop_all)
        print("✨ [1/12] Membuat Struktur Tabel Baru...")
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # ------------------------------------------------------------------
            # 2. USERS
            # ------------------------------------------------------------------
            print("👤 [2/12] Membuat User Admin...")
            admin = User(
                name="Super Admin", 
                email="admin@astra.co.id", 
                password_hash=pwd_context.hash("admin123"), 
                role=UserRole.admin
            )
            operator = User(
                name="Operator Logistik", 
                email="op@astra.co.id", 
                password_hash=pwd_context.hash("op123"), 
                role=UserRole.operator
            )
            db.add_all([admin, operator])
            await db.flush() # Flush untuk dapat ID

            # ------------------------------------------------------------------
            # 3. MASTER DATA (Categories, Lines, Patterns)
            # ------------------------------------------------------------------
            print("🏭 [3/12] Mengisi Master Data (Lines, Patterns, Categories)...")
            
            # Categories
            cat_plastic = AssetCategory(name="Plastic", description="Bumper, Trim")
            cat_metal = AssetCategory(name="Metal", description="Body, Engine Parts")
            cat_elec = AssetCategory(name="Electronic", description="ECU, Sensors")
            db.add_all([cat_plastic, cat_metal, cat_elec])
            await db.flush()

            # Picking Lines
            pick_lines = [
                PickingLine(code="PICK-A", description="Fast Moving Zone", category="S"),
                PickingLine(code="PICK-B", description="Heavy Duty Zone", category="XL"),
                PickingLine(code="PICK-C", description="Electronic Zone", category="M")
            ]
            db.add_all(pick_lines)

            # Packing Lines
            pack_lines = [
                PackingLine(code="PL-S-01", name="Small Line 1", category="S"),
                PackingLine(code="PL-M-01", name="Medium Line 1", category="M"),
                PackingLine(code="PL-L-01", name="Large Line 1", category="L")
            ]
            db.add_all(pack_lines)

            # Segment Patterns
            patterns = [
                SegmentPattern(name="P1-Standard", description="Standard 7 Segments", pattern_config=["P1", "2UL", "MU", "-", "-", "-", "-"]),
                SegmentPattern(name="P2-Heavy", description="Heavy Load Config", pattern_config=["P2", "P2", "MU", "2UL", "-", "-", "-"]),
            ]
            db.add_all(patterns)
            await db.flush()

            # ------------------------------------------------------------------
            # 4. ASSETS (PARTS)
            # ------------------------------------------------------------------
            print("⚙️ [4/12] Membuat Database Parts (Assets)...")
            
            # Kita buat part khusus yang ukurannya pas untuk algoritma stacking
            # Ukuran Container 20ft ~ 589x235x239 cm
            # Kita buat Box ukuran 50x40x40 cm (Pas tumpuk)
            
            # Asset Khusus Stacking
            stack_asset_1 = Asset(
                asset_tag="PN-BOX-STD-01", name="Std Box Plastic", sku="SKU-STD-01",
                weight=15.0, length=50.0, width=40.0, height=40.0,
                meta_data={"commodity": "Plastic", "packing_line": "M", "color": "blue"},
                category_id=cat_plastic.id, status=AssetStatus.registered, owner_id=admin.id
            )
            stack_asset_2 = Asset(
                asset_tag="PN-BOX-HVY-02", name="Heavy Metal Crate", sku="SKU-MET-02",
                weight=35.0, length=50.0, width=40.0, height=40.0,
                meta_data={"commodity": "Metal", "packing_line": "L", "color": "grey"},
                category_id=cat_metal.id, status=AssetStatus.registered, owner_id=admin.id
            )
            
            # Asset Random Lainnya untuk variasi UI
            random_assets = []
            for i in range(10):
                random_assets.append(Asset(
                    asset_tag=f"PN-RND-{100+i}", name=f"Random Part {i}", sku=f"SKU-RND-{i}",
                    weight=random.uniform(5, 50), length=random.uniform(20, 100), width=random.uniform(20, 80), height=random.uniform(10, 50),
                    meta_data={"commodity": random.choice(["Plastic", "Metal", "Electronic"]), "packing_line": "S"},
                    category_id=cat_elec.id, status=AssetStatus.registered, owner_id=admin.id
                ))

            db.add_all([stack_asset_1, stack_asset_2] + random_assets)
            await db.flush()

            # ------------------------------------------------------------------
            # 5. CONTAINERS
            # ------------------------------------------------------------------
            print("📦 [5/12] Membuat Container (Termasuk CONT-FULL-3D)...")
            
            # Container Khusus 3D View (Akan diisi penuh)
            cont_full = Container(
                code="CONT-FULL-3D", type="20ft",
                inner_length=589, inner_width=235, inner_height=239, # CM
                outer_length=606, outer_width=244, outer_height=259,
                max_weight=24000, status="Loading"
            )
            
            # Container Lain (Kosong/Partial)
            cont_partial = Container(
                code="CONT-PARTIAL-01", type="40HC",
                inner_length=1203, inner_width=235, inner_height=269,
                outer_length=1219, outer_width=244, outer_height=290,
                max_weight=29000, status="Available"
            )
            
            db.add_all([cont_full, cont_partial])
            await db.flush()

            # ------------------------------------------------------------------
            # 6. SEGMENTS (A-G)
            # ------------------------------------------------------------------
            print("🧩 [6/12] Membuat Segmen Container...")
            
            segments_full = [] # Simpan ref untuk logic placement
            
            # Buat segmen untuk Container Full
            seg_names = ["A", "B", "C", "D", "E", "F", "G"]
            # Total panjang 589. Bagi 7 segmen ~ 84 cm per segmen
            for idx, name in enumerate(seg_names):
                seg = Segment(
                    container_id=cont_full.id,
                    name=name,
                    fill_percentage=0.0, # Akan diupdate saat placement
                    weight_balance=0.0,
                    meta_data={"start_x": idx * 84, "end_x": (idx + 1) * 84}
                )
                segments_full.append(seg)
                db.add(seg)
            
            # Buat segmen dummy untuk container lain
            for name in seg_names:
                db.add(Segment(container_id=cont_partial.id, name=name, fill_percentage=0.0, weight_balance=0.0))
            
            await db.flush()

            # ------------------------------------------------------------------
            # 7. [CORE] 3D BOX PLACEMENT LOGIC (Perfect Stacking)
            # ------------------------------------------------------------------
            print("🧊 [7/12] Melakukan Packing 3D (Algoritma Stacking)...")
            
            placements = []
            
            # Dimensi Container (Safety margin -2 cm biar ga nempel dinding)
            MAX_L = 589.0 - 2
            MAX_W = 235.0 - 2
            MAX_H = 239.0 - 2
            
            # Ukuran Box yang kita pakai (dari asset diatas)
            # Kita campur 2 jenis box
            box_types = [stack_asset_1, stack_asset_2]
            
            current_x = 0.0
            current_y = 0.0
            current_z = 0.0
            max_z_in_row = 0.0
            
            # Loop Stacking
            # Z = Lebar (Kiri ke Kanan)
            # X = Panjang (Depan ke Belakang)
            # Y = Tinggi (Bawah ke Atas)
            
            total_volume_boxes = 0
            container_volume = 589 * 235 * 239
            
            while current_x < MAX_L:
                # Pilih box (selang-seling biar warna warni)
                asset = box_types[int(current_x) % 2] 
                
                # Cek apakah muat di Z (Lebar)
                if current_z + asset.width > MAX_W:
                    # Baris Z penuh, pindah ke atas (Y)
                    current_z = 0
                    current_y += asset.height
                
                # Cek apakah muat di Y (Tinggi)
                if current_y + asset.height > MAX_H:
                    # Tumpukan Y penuh, pindah ke depan (X)
                    current_y = 0
                    current_z = 0
                    current_x += asset.length
                    
                    # Cek lagi X setelah maju
                    if current_x + asset.length > MAX_L:
                        break # Container Penuh Mentok
                
                # Tentukan Segment ID berdasarkan posisi X
                # Panjang per segmen ~ 84cm
                seg_idx = min(int(current_x // 84), 6)
                target_segment = segments_full[seg_idx]
                
                # Tambahkan Placement
                placement = ContainerBoxPlacement(
                    container_id=cont_full.id,
                    segment_id=target_segment.id,
                    asset_id=asset.id,
                    x=current_x,
                    y=current_y,
                    z=current_z,
                    length=asset.length,
                    width=asset.width,
                    height=asset.height,
                    rotation="0",
                    meta_data={"type": asset.meta_data["commodity"]} # Untuk warna di frontend
                )
                placements.append(placement)
                
                # Update Stats
                total_volume_boxes += (asset.length * asset.width * asset.height)
                target_segment.fill_percentage = min(100.0, target_segment.fill_percentage + 5.0)
                
                # Geser Z untuk box berikutnya
                current_z += asset.width

            db.add_all(placements)
            
            # Hitung total utilization container
            utilization = (total_volume_boxes / container_volume) * 100
            print(f"   👉 Container {cont_full.code} Terisi: {len(placements)} Box ({utilization:.2f}%)")

            # ------------------------------------------------------------------
            # 8. SHIPMENT HEADER (Manifest Data)
            # ------------------------------------------------------------------
            print("🚢 [8/12] Membuat Shipment Headers...")
            shipments = []
            dests = ["Port of Manila", "Toyota Thailand", "Singapore", "Vietnam"]
            for i in range(10):
                shipments.append(ShipmentHeader(
                    header_id=f"SH-2025-{100+i}",
                    destination=random.choice(dests),
                    lead_time=datetime.now() + timedelta(days=random.randint(5, 30)),
                    volume=random.uniform(20, 60),
                    shipping_box_suggestion=f"{random.randint(1,3)}x 40HC",
                    total_items=random.randint(100, 500),
                    total_pcs=random.randint(1000, 5000),
                    status=random.choice(["Open", "Calculated", "Completed"])
                ))
            db.add_all(shipments)

            # ------------------------------------------------------------------
            # 9. KPI DASHBOARD DATA (Simulation History)
            # ------------------------------------------------------------------
            print("📊 [9/12] Membuat KPI Dashboard Data...")
            base_date = datetime.now()
            for i in range(14): # Data 2 minggu terakhir
                db.add(SimulationRun(
                    user_id=admin.id,
                    mode=SimulationMode.packing,
                    efficiency_score=random.uniform(75.0, 98.0),
                    weight_balance_score=random.uniform(60.0, 95.0),
                    duration_seconds=random.uniform(2.0, 10.0),
                    created_at=base_date - timedelta(days=i)
                ))

            # ------------------------------------------------------------------
            # 10. PICKING & PACKING STATUS
            # ------------------------------------------------------------------
            print("📋 [10/12] Membuat Status Picking & Packing...")
            # Picking Tasks
            for i in range(20):
                db.add(PickingInstruction(
                    instruction_code=f"PICK-{1000+i}",
                    picking_line_id=random.choice(pick_lines).id,
                    part_number=stack_asset_1.asset_tag,
                    part_name=stack_asset_1.name,
                    quantity_target=100,
                    quantity_picked=random.randint(0, 100),
                    status=random.choice(["Pending", "In Progress", "Completed"]),
                    priority=random.choice(["Normal", "High"])
                ))
            
            # Packing Tasks
            for i in range(20):
                db.add(PackingInstruction(
                    instruction_code=f"PACK-{2000+i}",
                    packing_line_id=random.choice(pack_lines).id,
                    part_number=stack_asset_2.asset_tag,
                    part_name=stack_asset_2.name,
                    box_type="Carton Box A",
                    quantity_target=50,
                    quantity_packed=random.randint(0, 50),
                    status=random.choice(["Pending", "Packing", "Completed"]),
                    priority=random.choice(["Normal", "High"])
                ))

            # ------------------------------------------------------------------
            # 11. CONTAINER ARRANGEMENT (Plan Simulation)
            # ------------------------------------------------------------------
            print("📑 [11/12] Membuat Rencana Pengiriman (Arrangement)...")
            arr = ContainerArrangement(
                name="Plan Export TPCAP 2025",
                total_containers=1,
                total_destinations=1,
                created_by=admin.id
            )
            db.add(arr)
            await db.flush()
            
            # Item dalam arrangement (terhubung ke container fisik yang kita isi tadi)
            c_item = ContainerItem(
                arrangement_id=arr.id,
                destination="TPCAP", renban_no="SPD-001", sa="ONE", container_size="20ft",
                container_id=cont_full.id, # Link ke container penuh
                pattern_id=patterns[0].id
            )
            db.add(c_item)

            # ------------------------------------------------------------------
            # 12. COMMIT & FINISH
            # ------------------------------------------------------------------
            await db.commit()
            print("\n✅ [12/12] SEEDING SELESAI! Database Siap.")
            print(f"👉 Login: admin@astra.co.id / admin123")
            print(f"👉 Cek 3D View pada Container Code: {cont_full.code}")
            print("==========================================\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(seed_data())
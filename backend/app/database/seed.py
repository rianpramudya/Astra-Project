# /backend/app/database/seed.py

import asyncio
import random
from datetime import datetime, timedelta, time
from passlib.context import CryptContext
from sqlalchemy import select, func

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
    Transaction, TransactionType,
    AssetLocation,
    SimulationRunLog,
    MiddlewareDevice, MiddlewareEvent,
    ContainerArrangement, ContainerItem, ContainerSimulationPart,
    ShipmentHeader, ItemMapping,
    PickingInstruction, PackingInstruction,
    ContainerBoxPlacement
)

# ==============================================================================
# CONFIGURATION
# ==============================================================================
SEED_CONFIG = {
    "total_assets": 200,
    "total_containers": 5,
    "days_history": 7,
    "daily_min_shipments": 8,
    "daily_max_shipments": 15,
    "weekend_multiplier": 0.3,
    "success_rate": 0.80,
    "partial_rate": 0.15,
    "failed_rate": 0.05,
    "utilization_min": 70.0,
    "utilization_max": 98.5,
    "performance_min_ms": 800,
    "performance_max_ms": 3500,
    "performance_failed_ms": 100,
}

PWD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Volume Container 20ft (approx)
CONTAINER_INNER_L = 589  # cm
CONTAINER_INNER_W = 235  # cm
CONTAINER_INNER_H = 239  # cm
CONTAINER_VOLUME_M3 = (CONTAINER_INNER_L * CONTAINER_INNER_W * CONTAINER_INNER_H) / 1000000.0  # ~33.15 m3
SEGMENTS_COUNT = 7
SEGMENT_CAPACITY_M3 = CONTAINER_VOLUME_M3 / SEGMENTS_COUNT

# ==============================================================================
# DATA DICTIONARIES
# ==============================================================================
CAR_MODELS = ["Avanza", "Veloz", "Innova Zenix", "Fortuner", "Rush", "Raize", "Alphard", "Voxy"]

PART_TYPES = [
    ("Bumper Front", "Plastic", 8.5, 180, 50, 45, "#EF4444"),
    ("Headlamp Assy", "Electronic", 3.5, 60, 40, 35, "#FBBF24"),
    ("Door Panel", "Metal", 12.0, 110, 15, 90, "#60A5FA"),
    ("Engine Hood", "Metal", 15.5, 140, 10, 100, "#1D4ED8"),
    ("Radiator Grille", "Plastic", 5.0, 120, 8, 60, "#10B981"),
    ("Tail Light", "Electronic", 2.5, 45, 35, 30, "#F59E0B"),
    ("Roof Rack", "Metal", 18.0, 180, 120, 15, "#8B5CF6"),
    ("Side Mirror", "Electronic", 1.2, 25, 20, 30, "#EC4899"),
]

DESTINATIONS = [
    "Toyota Motor Philippines",
    "Toyota Motor Thailand", 
    "Toyota Motor Vietnam",
    "Port of Tanjung Priok",
    "Port of Nagoya",
    "Daihatsu Malaysia",
    "Hino Motors Japan",
    "Toyota Assembly Indonesia"
]

BOX_TYPES = [
    ("BOX-S", "Small Carton", 30, 30, 30, 5.0),
    ("BOX-M", "Medium Carton", 50, 50, 50, 15.0),
    ("BOX-L", "Large Carton", 80, 60, 60, 35.0),
    ("BOX-XL", "Jumbo Crate", 120, 80, 80, 65.0),
    ("PALLET-STD", "Standard Pallet", 120, 100, 150, 120.0)
]

CONTAINER_TYPES = [
    ("20ft", 589, 235, 239),
    ("40ft", 1203, 235, 239),
    ("40ft-HC", 1203, 235, 269)
]

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def random_time_in_day(date_obj):
    """Menghasilkan timestamp acak dalam satu hari tertentu"""
    random_hour = random.randint(7, 18)
    random_minute = random.randint(0, 59)
    random_second = random.randint(0, 59)
    return datetime.combine(date_obj, time(random_hour, random_minute, random_second))


def calculate_box_volume_m3(length_cm, width_cm, height_cm):
    """Menghitung volume box dalam m3"""
    return (length_cm * width_cm * height_cm) / 1000000.0


async def seed_data():
    print("\n" + "█"*80)
    print("🚀 ASTRA SEEDER V7.0 - COMPREHENSIVE DATA POPULATION")
    print("   Target: Complete database seeding with realistic relationships")
    print("█"*80 + "\n")

    # 1. RESET DATABASE
    async with engine.begin() as conn:
        print("🔥 [1/15] Resetting Database Schema...")
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # ================================================================
            # 2. USERS
            # ================================================================
            print("👤 [2/15] Creating Users...")
            users = [
                User(name="Rian Pramudya", email="admin@astra.co.id", 
                     password_hash=PWD_CONTEXT.hash("password"), role=UserRole.admin),
                User(name="Operator Warehouse", email="operator@astra.co.id", 
                     password_hash=PWD_CONTEXT.hash("password"), role=UserRole.operator),
                User(name="Viewer Dashboard", email="viewer@astra.co.id", 
                     password_hash=PWD_CONTEXT.hash("password"), role=UserRole.viewer),
            ]
            db.add_all(users)
            await db.flush()
            admin_user = users[0]
            operator_user = users[1]

            # ================================================================
            # 3. LOCATIONS (HIERARCHICAL)
            # ================================================================
            print("📍 [3/15] Creating Location Hierarchy...")
            wh_main = Location(name="Main WH Sunter", type=LocationType.warehouse)
            db.add(wh_main)
            await db.flush()
            
            # Sub-locations
            locations = [
                Location(name="Zone A - Receiving", type=LocationType.warehouse, parent_id=wh_main.id),
                Location(name="Zone B - Storage", type=LocationType.warehouse, parent_id=wh_main.id),
                Location(name="Zone C - Picking", type=LocationType.picking_line, parent_id=wh_main.id),
                Location(name="Zone D - Packing", type=LocationType.packing_line, parent_id=wh_main.id),
                Location(name="Zone E - Shipping", type=LocationType.container, parent_id=wh_main.id),
                Location(name="Truck Bay 1", type=LocationType.truck),
                Location(name="Truck Bay 2", type=LocationType.truck),
            ]
            db.add_all(locations)
            await db.flush()
            
            zone_storage = locations[1]
            zone_picking = locations[2]
            zone_packing = locations[3]
            zone_shipping = locations[4]

            # ================================================================
            # 4. MASTER DATA (CATEGORIES, BOXES, PATTERNS, LINES)
            # ================================================================
            print("📦 [4/15] Creating Master Data...")
            
            # Asset Categories
            categories = {}
            for name in ["Plastic", "Metal", "Electronic"]:
                c = AssetCategory(
                    name=f"{name} Parts", 
                    description=f"Automotive {name.lower()} components"
                )
                db.add(c)
                categories[name] = c
            await db.flush()
            
            # Boxes
            box_refs = {}
            for b_code, b_name, l, w, h, max_w in BOX_TYPES:
                box = Box(
                    code=b_code, name=b_name, type="carton",
                    inner_length=l, inner_width=w, inner_height=h,
                    outer_length=l+2, outer_width=w+2, outer_height=h+2,
                    max_weight=max_w,
                    status="available",
                    owner_id=admin_user.id
                )
                db.add(box)
                box_refs[b_code] = box
            await db.flush()

            # Picking Lines
            picking_lines = [
                PickingLine(code="PK-A", description="Line A - Small Parts", category="S"),
                PickingLine(code="PK-B", description="Line B - Medium Parts", category="M"),
                PickingLine(code="PK-C", description="Line C - Large Parts", category="L"),
            ]
            db.add_all(picking_lines)
            await db.flush()
            
            # Packing Lines
            packing_lines = [
                PackingLine(code="PCK-X", name="Line X - Export", category="L"),
                PackingLine(code="PCK-Y", name="Line Y - Domestic", category="M"),
            ]
            db.add_all(packing_lines)
            await db.flush()

            # Segment Pattern
            pattern_std = SegmentPattern(
                name="STD-7-ZONE", 
                pattern_config=["A", "B", "C", "D", "E", "F", "G"],
                description="Standard 7-segment division for 20ft container",
                is_active=True
            )
            db.add(pattern_std)
            await db.flush()

            # ================================================================
            # 5. ASSETS (PARTS WITH IDENTIFIERS)
            # ================================================================
            print(f"⚙️  [5/15] Generating {SEED_CONFIG['total_assets']} Assets with Identifiers...")
            assets = []
            identifiers = []
            
            for i in range(SEED_CONFIG['total_assets']):
                model = random.choice(CAR_MODELS)
                p_name, p_type, wgt, l, w, h, hex_c = random.choice(PART_TYPES)
                
                asset = Asset(
                    asset_tag=f"AST-{1000+i}",
                    name=f"{p_name} {model}",
                    sku=f"SKU-{model[:3].upper()}-{1000+i}",
                    description=f"OEM part for {model}",
                    weight=wgt + random.uniform(-1.0, 1.0),
                    length=l + random.uniform(-5, 5),
                    width=w + random.uniform(-3, 3),
                    height=h + random.uniform(-3, 3),
                    category_id=categories[p_type].id,
                    owner_id=admin_user.id,
                    current_location_id=zone_storage.id,
                    status=AssetStatus.stored,
                    meta_data={"color": hex_c, "car_model": model}
                )
                assets.append(asset)
            
            db.add_all(assets)
            await db.flush()
            
            # Create Identifiers for all assets
            for asset in assets:
                # Barcode
                identifiers.append(AssetIdentifier(
                    asset_id=asset.id,
                    type=AssetIdentifierType.barcode,
                    identifier=f"BAR-{asset.asset_tag}",
                    meta_data={"format": "CODE128"}
                ))
                # QR Code (50% of assets)
                if random.random() < 0.5:
                    identifiers.append(AssetIdentifier(
                        asset_id=asset.id,
                        type=AssetIdentifierType.qr,
                        identifier=f"QR-{asset.asset_tag}",
                        meta_data={"version": "2"}
                    ))
            
            db.add_all(identifiers)
            await db.flush()

            # ================================================================
            # 6. CONTAINERS WITH SEGMENTS
            # ================================================================
            print(f"🧊 [6/15] Creating {SEED_CONFIG['total_containers']} Containers with Segments...")
            containers = []
            all_segments = {}
            
            for i in range(SEED_CONFIG['total_containers']):
                cont_type, inner_l, inner_w, inner_h = random.choice(CONTAINER_TYPES)
                
                container = Container(
                    code=f"CONT-{2025}-{1000+i}",
                    type=cont_type,
                    inner_length=inner_l, inner_width=inner_w, inner_height=inner_h,
                    outer_length=inner_l + 10, outer_width=inner_w + 5, outer_height=inner_h + 5,
                    max_weight=28000.0 if cont_type == "20ft" else 32000.0,
                    status="empty" if i > 0 else "loading"
                )
                containers.append(container)
            
            db.add_all(containers)
            await db.flush()
            
            # Create segments for each container
            for container in containers:
                segments = []
                for seg_name in ["A", "B", "C", "D", "E", "F", "G"]:
                    seg = Segment(
                        container_id=container.id,
                        name=seg_name,
                        fill_percentage=0.0,
                        weight_balance=0.0,
                        meta_data={"capacity_m3": SEGMENT_CAPACITY_M3}
                    )
                    segments.append(seg)
                db.add_all(segments)
                await db.flush()
                all_segments[container.id] = {s.name: s for s in segments}

            # Primary container for 3D demo
            primary_container = containers[0]

            # ================================================================
            # 7. MIDDLEWARE DEVICES & EVENTS
            # ================================================================
            print("🔌 [7/15] Creating Middleware Devices...")
            devices = [
                MiddlewareDevice(
                    name="RFID Reader - Gate A",
                    type="uhf_rfid",
                    serial_number="RFID-2025-001",
                    ip_address="192.168.1.101",
                    connection="tcp",
                    status="online",
                    last_seen=datetime.now()
                ),
                MiddlewareDevice(
                    name="Barcode Scanner - Zone C",
                    type="barcode",
                    serial_number="BC-2025-002",
                    ip_address="192.168.1.102",
                    connection="usb",
                    status="online",
                    last_seen=datetime.now()
                ),
            ]
            db.add_all(devices)
            await db.flush()
            
            # Sample events
            events = []
            for i, asset in enumerate(assets[:20]):  # First 20 assets
                events.append(MiddlewareEvent(
                    device_id=devices[0].id,
                    raw_data=f"RFID_TAG:{asset.asset_tag}",
                    parsed_data={"asset_tag": asset.asset_tag, "signal_strength": random.randint(60, 100)},
                    timestamp=datetime.now() - timedelta(minutes=random.randint(10, 500))
                ))
            db.add_all(events)

            # ================================================================
            # 8. TRANSACTIONS (ASSET MOVEMENT HISTORY)
            # ================================================================
            print("📊 [8/15] Creating Asset Movement Transactions...")
            transactions = []
            asset_locations = []
            
            for asset in assets[:100]:  # First 100 assets dengan movement history
                # Transaction 1: IN to warehouse
                trans_in = Transaction(
                    asset_id=asset.id,
                    user_id=operator_user.id,
                    type=TransactionType.in_,
                    to_location=zone_storage.id,
                    timestamp=datetime.now() - timedelta(days=random.randint(10, 30)),
                    middleware_id=devices[1].id
                )
                transactions.append(trans_in)
                
                # Transaction 2: MOVE to picking (some assets)
                if random.random() < 0.4:
                    trans_move = Transaction(
                        asset_id=asset.id,
                        user_id=operator_user.id,
                        type=TransactionType.move,
                        from_location=zone_storage.id,
                        to_location=zone_picking.id,
                        timestamp=datetime.now() - timedelta(days=random.randint(1, 9)),
                        middleware_id=devices[0].id
                    )
                    transactions.append(trans_move)
                
                # Asset Location History
                asset_locations.append(AssetLocation(
                    asset_id=asset.id,
                    location_id=asset.current_location_id,
                    timestamp=datetime.now() - timedelta(days=random.randint(1, 30)),
                    source="middleware",
                    middleware_id=devices[0].id
                ))
            
            db.add_all(transactions)
            db.add_all(asset_locations)

            # ================================================================
            # 9. HIGH FREQUENCY DATA GENERATION (LAST 7 DAYS)
            # ================================================================
            print(f"\n📈 [9/15] INJECTING DASHBOARD DATA ({SEED_CONFIG['days_history']} DAYS)...")
            
            today = datetime.now().date()
            
            # Collections
            shipments = []
            arrangements = []
            container_items = []
            simulation_parts = []
            simulation_logs = []
            item_mappings = []
            box_placements = []
            picking_instructions = []
            packing_instructions = []
            
            # Generate data for each day
            for day_offset in range(SEED_CONFIG['days_history'] + 1):  # 0 to 7 (8 days)
                current_date = today - timedelta(days=(SEED_CONFIG['days_history'] - day_offset))
                is_weekend = current_date.weekday() >= 5
                
                # Determine daily volume
                base_volume = random.randint(
                    SEED_CONFIG['daily_min_shipments'], 
                    SEED_CONFIG['daily_max_shipments']
                )
                daily_volume = int(base_volume * SEED_CONFIG['weekend_multiplier']) if is_weekend else base_volume
                
                print(f"   Day {day_offset+1}/8: {current_date.strftime('%Y-%m-%d')} - Generating {daily_volume} shipments...")
                
                for i in range(daily_volume):
                    timestamp = random_time_in_day(current_date)
                    dest = random.choice(DESTINATIONS)
                    ship_status = "Shipped" if day_offset < SEED_CONFIG['days_history'] else "Open"
                    total_items_count = random.randint(50, 200)
                    
                    # A. ShipmentHeader
                    sh = ShipmentHeader(
                        header_id=f"SH-{current_date.strftime('%Y%m%d')}-{100+i}",
                        destination=dest,
                        lead_time=timestamp + timedelta(days=random.randint(14, 30)),
                        volume=random.uniform(20, 32),
                        shipping_box_suggestion=random.choice(list(box_refs.keys())),
                        total_items=total_items_count,
                        total_pcs=total_items_count * random.randint(1, 5),
                        status=ship_status,
                        created_at=timestamp
                    )
                    shipments.append(sh)
                
                # Batch flush shipments per day
                db.add_all(shipments[-daily_volume:])
                await db.flush()
                
                # B. ContainerArrangement (linked to ShipmentHeader)
                for sh in shipments[-daily_volume:]:
                    arr = ContainerArrangement(
                        name=f"Arrangement {sh.destination[:15]} - {sh.header_id}",
                        total_containers=random.randint(1, 3),
                        total_destinations=1,
                        created_by=admin_user.id,
                        shipment_header_id=sh.id,
                        created_at=sh.created_at
                    )
                    arrangements.append(arr)
                
                db.add_all(arrangements[-daily_volume:])
                await db.flush()
                
                # C. ContainerItem + SimulationPart
                for arr in arrangements[-daily_volume:]:
                    num_containers = arr.total_containers
                    
                    for pos in range(num_containers):
                        selected_container = random.choice(containers)
                        
                        cont_item = ContainerItem(
                            arrangement_id=arr.id,
                            destination=arr.shipment_header.destination,
                            renban_no=f"RBN-{random.randint(1000,9999)}",
                            sa=f"SA-{random.randint(100,999)}",
                            container_size=selected_container.type,
                            booking_no=f"BK-{random.randint(10000,99999)}",
                            container_id=selected_container.id,
                            pattern_id=pattern_std.id,
                            start_time=f"{random.randint(8,16):02d}:00",
                            t_t=random.randint(60, 180),
                            cumm=random.randint(0, 500),
                            position=pos + 1,
                            container_no_manual=f"MANUAL-{random.randint(1000,9999)}",
                            si_no=f"SI-{random.randint(1000,9999)}",
                            seal_no=f"SEAL-{random.randint(100000,999999)}",
                            tare=random.uniform(2000, 3000),
                            created_at=arr.created_at
                        )
                        container_items.append(cont_item)
                
                db.add_all(container_items[-daily_volume * 2:])  # Approx 2 containers per arrangement
                await db.flush()
                
                # D. ContainerSimulationPart (requested parts)
                for cont_item in container_items[-daily_volume * 2:]:
                    num_parts = random.randint(5, 15)
                    for _ in range(num_parts):
                        asset_ref = random.choice(assets)
                        part = ContainerSimulationPart(
                            container_item_id=cont_item.id,
                            asset_id=asset_ref.id,
                            target_segment=random.choice(["A", "B", "C", "D", "E"]),
                            quantity=random.randint(1, 20),
                            priority=random.randint(1, 5),
                            meta_data={"requested_by": "scheduler"}
                        )
                        simulation_parts.append(part)
                
                db.add_all(simulation_parts[-daily_volume * 20:])
                
                # E. SimulationRunLog
                for arr in arrangements[-daily_volume:]:
                    # Determine status based on weighted probability
                    status_choice = random.choices(
                        ["Success", "Partial Warning", "Failed"],
                        weights=[
                            SEED_CONFIG['success_rate'] * 100,
                            SEED_CONFIG['partial_rate'] * 100,
                            SEED_CONFIG['failed_rate'] * 100
                        ]
                    )[0]
                    
                    # Get container volume for this arrangement
                    arr_containers = [ci for ci in container_items if ci.arrangement_id == arr.id]
                    if arr_containers:
                        first_cont = [c for c in containers if c.id == arr_containers[0].container_id][0]
                        cont_vol = calculate_box_volume_m3(
                            first_cont.inner_length,
                            first_cont.inner_width,
                            first_cont.inner_height
                        )
                    else:
                        cont_vol = CONTAINER_VOLUME_M3
                    
                    # Calculate metrics based on status
                    if status_choice == "Failed":
                        util_pct = 0.0
                        used_vol = 0.0
                        exec_time = random.uniform(
                            SEED_CONFIG['performance_failed_ms'], 
                            SEED_CONFIG['performance_failed_ms'] + 200
                        )
                        success_count = 0
                        failed_count = arr.shipment_header.total_items
                        log_msg = f"Simulation failed: Container capacity exceeded for {arr.shipment_header.destination}"
                    else:
                        util_pct = random.uniform(
                            SEED_CONFIG['utilization_min'], 
                            SEED_CONFIG['utilization_max']
                        )
                        used_vol = cont_vol * (util_pct / 100)
                        exec_time = random.uniform(
                            SEED_CONFIG['performance_min_ms'],
                            SEED_CONFIG['performance_max_ms']
                        )
                        success_count = int(arr.shipment_header.total_items * (util_pct / 100))
                        failed_count = arr.shipment_header.total_items - success_count
                        log_msg = f"Successfully packed {success_count}/{arr.shipment_header.total_items} items" if status_choice == "Success" else f"Partial success: {failed_count} items require manual adjustment"
                    
                    log = SimulationRunLog(
                        arrangement_id=arr.id,
                        triggered_by="AutoScheduler",
                        status=status_choice,
                        total_items=arr.shipment_header.total_items,
                        success_items=success_count,
                        failed_items=failed_count,
                        container_volume_m3=cont_vol,
                        used_volume_m3=used_vol,
                        volume_utilization=util_pct,
                        execution_time_ms=exec_time,
                        log_message=log_msg,
                        created_at=arr.created_at + timedelta(seconds=random.randint(10, 300))
                    )
                    simulation_logs.append(log)
                
                db.add_all(simulation_logs[-daily_volume:])
                await db.flush()
                
                # F. ItemMapping (only for successful/partial simulations)
                for log in simulation_logs[-daily_volume:]:
                    if log.status != "Failed":
                        arr = [a for a in arrangements if a.id == log.arrangement_id][0]
                        num_mappings = random.randint(10, 30)
                        selected_boxes = random.sample(list(box_refs.values()), k=random.randint(2, 4))
                        
                        for _ in range(num_mappings):
                            box = random.choice(selected_boxes)
                            mapping = ItemMapping(
                                arrangement_id=arr.id,
                                container_number=f"CONT-{random.randint(1000,9999)}",
                                box_id=box.code,
                                part_number=f"PART-{random.randint(1000,9999)}",
                                part_name=random.choice([a.name for a in assets[:20]]),
                                quantity=random.randint(1, 10),
                                position_x=random.uniform(0, 500),
                                position_y=random.uniform(0, 200),
                                position_z=random.uniform(0, 200)
                            )
                            item_mappings.append(mapping)
            
            db.add_all(item_mappings)
            await db.flush()

            # ================================================================
            # 10. 3D BOX PLACEMENTS (SEGMENT CAPACITY AWARE)
            # ================================================================
            print("🎨 [10/15] Placing Realistic 3D Boxes with Segment Capacity...")
            
            # Reset segment volumes
            segment_volumes = {seg_name: 0.0 for seg_name in ["A", "B", "C", "D", "E", "F", "G"]}
            
            # Get successful simulation log for primary container
            successful_logs = [log for log in simulation_logs if log.status != "Failed"]
            if successful_logs:
                target_log = successful_logs[0]
                target_utilization = target_log.volume_utilization
                target_volume_m3 = target_log.container_volume_m3 * (target_utilization / 100)
                
                current_volume_m3 = 0.0
                assets_for_placement = assets[:50]  # Use first 50 assets
                
                seg_length = CONTAINER_INNER_L / SEGMENTS_COUNT
                
                while current_volume_m3 < target_volume_m3 * 0.95:  # Fill to 95% of target
                    asset_item = random.choice(assets_for_placement)
                    box_vol = calculate_box_volume_m3(asset_item.length, asset_item.width, asset_item.height)
                    
                    # Random position within container
                    x_pos = random.uniform(0, CONTAINER_INNER_L * 0.9)
                    y_pos = random.uniform(0, CONTAINER_INNER_H * 0.9)
                    z_pos = random.uniform(0, CONTAINER_INNER_W * 0.9)
                    
                    # Determine segment
                    seg_index = min(int(x_pos / seg_length), SEGMENTS_COUNT - 1)
                    seg_name = ["A", "B", "C", "D", "E", "F", "G"][seg_index]
                    
                    # Check segment capacity
                    if segment_volumes[seg_name] + box_vol > SEGMENT_CAPACITY_M3 * 1.1:
                        continue  # Skip if segment too full
                    
                    segment = all_segments[primary_container.id][seg_name]
                    
                    placement = ContainerBoxPlacement(
                        container_id=primary_container.id,
                        segment_id=segment.id,
                        asset_id=asset_item.id,
                        x=x_pos,
                        y=y_pos,
                        z=z_pos,
                        length=asset_item.length,
                        width=asset_item.width,
                        height=asset_item.height,
                        rotation=random.choice(["0", "90", "180", "270"]),
                        meta_data={"placement_method": "auto"}
                    )
                    box_placements.append(placement)
                    
                    segment_volumes[seg_name] += box_vol
                    current_volume_m3 += box_vol
                    
                    if len(box_placements) > 200:  # Limit placements
                        break
            
            db.add_all(box_placements)
            await db.flush()

            # ================================================================
            # 11. UPDATE SEGMENT FILL PERCENTAGES
            # ================================================================
            print("💾 [11/15] Updating Segment Fill Percentages...")
            for seg_name, volume in segment_volumes.items():
                segment = all_segments[primary_container.id][seg_name]
                fill_pct = (volume / SEGMENT_CAPACITY_M3) * 100
                segment.fill_percentage = round(min(fill_pct, 100.0), 1)

            # ================================================================
            # 12. PICKING INSTRUCTIONS
            # ================================================================
            print("📋 [12/15] Generating Picking Instructions...")
            for i, asset_ref in enumerate(assets[:80]):
                target_qty = random.randint(5, 100)
                picked_qty = random.randint(0, target_qty)
                
                status = "Completed" if picked_qty == target_qty else ("In Progress" if picked_qty > 0 else "Pending")
                completed_time = datetime.now() - timedelta(hours=random.randint(1, 48)) if status == "Completed" else None
                
                picking_inst = PickingInstruction(
                    instruction_code=f"PK-{current_date.strftime('%Y%m%d')}-{1000+i}",
                    picking_line_id=random.choice(picking_lines).id,
                    part_number=asset_ref.sku,
                    part_name=asset_ref.name,
                    quantity_target=target_qty,
                    quantity_picked=picked_qty,
                    status=status,
                    priority=random.choice(["Low", "Normal", "High", "Urgent"]),
                    scheduled_date=datetime.now() - timedelta(hours=random.randint(1, 72)),
                    completed_at=completed_time,
                    created_at=datetime.now() - timedelta(hours=random.randint(24, 168))
                )
                picking_instructions.append(picking_inst)
            
            db.add_all(picking_instructions)

            # ================================================================
            # 13. PACKING INSTRUCTIONS
            # ================================================================
            print("📦 [13/15] Generating Packing Instructions...")
            for i, asset_ref in enumerate(assets[:80]):
                target_qty = random.randint(5, 100)
                packed_qty = random.randint(0, target_qty)
                
                status = "Completed" if packed_qty == target_qty else ("In Progress" if packed_qty > 0 else "Pending")
                completed_time = datetime.now() - timedelta(hours=random.randint(1, 48)) if status == "Completed" else None
                
                packing_inst = PackingInstruction(
                    instruction_code=f"PCK-{current_date.strftime('%Y%m%d')}-{1000+i}",
                    packing_line_id=random.choice(packing_lines).id,
                    part_number=asset_ref.sku,
                    part_name=asset_ref.name,
                    box_type=random.choice(list(box_refs.keys())),
                    quantity_target=target_qty,
                    quantity_packed=packed_qty,
                    status=status,
                    priority=random.choice(["Low", "Normal", "High", "Urgent"]),
                    scheduled_date=datetime.now() - timedelta(hours=random.randint(1, 72)),
                    completed_at=completed_time,
                    created_at=datetime.now() - timedelta(hours=random.randint(24, 168))
                )
                packing_instructions.append(packing_inst)
            
            db.add_all(packing_instructions)

            # ================================================================
            # 14. LIVE DATA (TODAY - OPEN ORDERS)
            # ================================================================
            print("⚡ [14/15] Creating Live Open Orders (Today)...")
            for i in range(3):
                sh_live = ShipmentHeader(
                    header_id=f"LIVE-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000,9999)}",
                    destination=random.choice(DESTINATIONS),
                    lead_time=datetime.now() + timedelta(days=random.randint(14, 21)),
                    volume=random.uniform(15, 30),
                    total_items=random.randint(50, 150),
                    status="Open",
                    created_at=datetime.now() - timedelta(hours=random.randint(1, 8))
                )
                db.add(sh_live)

            # ================================================================
            # 15. COMMIT ALL
            # ================================================================
            print("💾 [15/15] Committing All Data to Database...")
            await db.commit()
            
            # ================================================================
            # FINAL STATISTICS
            # ================================================================
            print("\n" + "="*80)
            print("✅ SEEDING COMPLETED SUCCESSFULLY!")
            print("="*80)
            
            # Query final counts
            stats = {
                "Users": await db.scalar(select(func.count(User.id))),
                "Assets": await db.scalar(select(func.count(Asset.id))),
                "Asset Identifiers": await db.scalar(select(func.count(AssetIdentifier.id))),
                "Containers": await db.scalar(select(func.count(Container.id))),
                "Boxes": await db.scalar(select(func.count(Box.id))),
                "Locations": await db.scalar(select(func.count(Location.id))),
                "Shipment Headers": await db.scalar(select(func.count(ShipmentHeader.id))),
                "Arrangements": await db.scalar(select(func.count(ContainerArrangement.id))),
                "Container Items": await db.scalar(select(func.count(ContainerItem.id))),
                "Simulation Logs": await db.scalar(select(func.count(SimulationRunLog.id))),
                "Item Mappings": await db.scalar(select(func.count(ItemMapping.id))),
                "Box Placements": await db.scalar(select(func.count(ContainerBoxPlacement.id))),
                "Picking Instructions": await db.scalar(select(func.count(PickingInstruction.id))),
                "Packing Instructions": await db.scalar(select(func.count(PackingInstruction.id))),
                "Transactions": await db.scalar(select(func.count(Transaction.id))),
                "Middleware Devices": await db.scalar(select(func.count(MiddlewareDevice.id))),
            }
            
            print("\n📊 DATABASE STATISTICS:")
            for key, value in stats.items():
                print(f"   {key:.<30} {value:>6} records")
            
            print("\n🎨 SEGMENT UTILIZATION (Primary Container):")
            final_segments = await db.execute(
                select(Segment).where(Segment.container_id == primary_container.id)
            )
            for seg in final_segments.scalars():
                bar_length = int(seg.fill_percentage / 2)
                bar = "█" * bar_length + "░" * (50 - bar_length)
                print(f"   Segment {seg.name}: [{bar}] {seg.fill_percentage:.1f}%")
            
            print("\n" + "="*80 + "\n")

        except Exception as e:
            print(f"\n❌ FATAL ERROR IN SEEDING FLOW: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(seed_data())

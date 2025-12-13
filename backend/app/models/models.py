from sqlalchemy import Column, String, DateTime, Enum, Integer, Boolean, Float, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from uuid import uuid4
from app.database.db import Base

# ================= ENUMS ===================
class UserRole(str, enum.Enum):
    admin = "admin"
    operator = "operator"
    viewer = "viewer"

class AssetStatus(str, enum.Enum):
    registered = "registered"
    in_transit = "in_transit"
    arrived = "arrived"
    stored = "stored"
    maintenance = "maintenance"

class LocationType(str, enum.Enum):
    warehouse = "warehouse"
    picking_line = "picking_line"
    packing_line = "packing_line"
    shipping_box = "shipping_box"
    container = "container"
    truck = "truck"
    room = "room"
    shelf = "shelf"
    pallet = "pallet"
    line = "line"

class AssetIdentifierType(str, enum.Enum):
    barcode = "barcode"
    qr = "qr"
    nfc = "nfc"
    uhf_rfid = "uhf_rfid"
    hf_rfid = "hf_rfid"

class SimulationMode(str, enum.Enum):
    packing = "packing"
    route = "route"

class TransactionType(str, enum.Enum):
    in_ = "in"
    out = "out"
    move = "move"

# ================= USER MANAGEMENT ===================
class User(Base):
    __tablename__ = "users"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(200), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(Text, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.operator)
    created_at = Column(DateTime(timezone=True), default=func.now())

# ================= MASTER DATA ===================
class AssetCategory(Base):
    __tablename__ = "asset_categories"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(150), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), default=func.now())

class Asset(Base):
    __tablename__ = "assets"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    asset_tag = Column(String(120), unique=True, nullable=False, index=True)
    name = Column(String(200))
    sku = Column(String(100), index=True)
    description = Column(Text)
    weight = Column(Float, default=0.0)
    length = Column(Float, default=0.0)
    width = Column(Float, default=0.0)
    height = Column(Float, default=0.0)
    meta_data = Column(JSONB, default={})
    category_id = Column(PG_UUID(as_uuid=True), ForeignKey("asset_categories.id"), nullable=True)
    owner_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    status = Column(Enum(AssetStatus), default=AssetStatus.registered)
    current_location_id = Column(PG_UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

class AssetIdentifier(Base):
    __tablename__ = "asset_identifiers"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=False)
    type = Column(Enum(AssetIdentifierType), nullable=False)
    identifier = Column(String(255), nullable=False, index=True)
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())

# ================= OPERATIONS & CONTAINER ===================
class Container(Base):
    __tablename__ = "containers"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(80), unique=True, nullable=False, index=True)
    type = Column(String(40), default="20ft")
    
    inner_length = Column(Float, nullable=False, default=0.0)
    inner_width = Column(Float, nullable=False, default=0.0)
    inner_height = Column(Float, nullable=False, default=0.0)
    
    outer_length = Column(Float, default=0.0)
    outer_width = Column(Float, default=0.0)
    outer_height = Column(Float, default=0.0)
    
    max_weight = Column(Float, nullable=True)
    status = Column(String(50), default="empty")
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # --- RELASI LENGKAP ---
    container_items = relationship("ContainerItem", back_populates="container")
    
    # [WAJIB UNTUK 3D VIEW] Agar container bisa akses segments & box placements
    segments = relationship("Segment", back_populates="container", cascade="all, delete-orphan")
    box_placements = relationship("ContainerBoxPlacement", back_populates="container", cascade="all, delete-orphan")

# ================= BOX / PACKAGING MASTER ===================
class Box(Base):
    __tablename__ = "boxes"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=True)
    type = Column(String(40), default="carton")
    inner_length = Column(Float, nullable=False)
    inner_width = Column(Float, nullable=False)
    inner_height = Column(Float, nullable=False)
    outer_length = Column(Float, default=0.0)
    outer_width = Column(Float, default=0.0)
    outer_height = Column(Float, default=0.0)
    max_weight = Column(Float, nullable=True)
    status = Column(String(50), default="available")
    meta_data = Column(JSONB, default={})
    owner_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= SEGMENT PATTERN MASTER ===================
class SegmentPattern(Base):
    __tablename__ = "segment_patterns"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(100), nullable=False, unique=True)
    pattern_config = Column(JSONB, default=[])
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relasi Balik (Penting untuk menghindari InvalidRequestError)
    container_items = relationship("ContainerItem", back_populates="pattern")

# ================= PICKING INSTRUCTION AREA MASTER ===================
class PickingLine(Base):
    __tablename__ = "picking_lines"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(50), nullable=False, unique=True, index=True)
    description = Column(String(200), nullable=True)
    category = Column(String(20), nullable=False, default="M")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= PACKING LINE ===================
class PackingLine(Base):
    __tablename__ = "packing_lines"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(50), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True)
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= SEGMENTS (3D Framework) ===================
class Segment(Base):
    __tablename__ = "segments"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=False)
    name = Column(String(10), nullable=False)
    fill_percentage = Column(Float, default=0.0)
    weight_balance = Column(Float, default=0.0)
    meta_data = Column(JSONB, default={})

    # [FIX] Relasi balik ke Container
    container = relationship("Container", back_populates="segments")

# ================= LOCATION & TRACKING ===================
class Location(Base):
    __tablename__ = "locations"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(200), nullable=False)
    type = Column(Enum(LocationType), default=LocationType.warehouse)
    parent_id = Column(PG_UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    coordinate_x = Column(Float, nullable=True)
    coordinate_y = Column(Float, nullable=True)
    coordinate_z = Column(Float, nullable=True)
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=False)
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    type = Column(Enum(TransactionType), nullable=False)
    from_location = Column(PG_UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    to_location = Column(PG_UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=func.now())
    middleware_id = Column(PG_UUID(as_uuid=True), ForeignKey("middleware_devices.id"), nullable=True)
    meta_data = Column(JSONB, default={})

class AssetLocation(Base):
    __tablename__ = "asset_locations"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=False)
    location_id = Column(PG_UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), default=func.now())
    source = Column(String(100), default="system")
    middleware_id = Column(PG_UUID(as_uuid=True), ForeignKey("middleware_devices.id"), nullable=True)

# ================= SIMULATION ENGINE ===================
class SimulationSession(Base):
    __tablename__ = "simulation_sessions"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=True)
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    status = Column(String(50), default="draft")

class SimulationRun(Base):
    __tablename__ = "simulation_runs"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    mode = Column(Enum(SimulationMode), default=SimulationMode.packing)
    efficiency_score = Column(Float)
    weight_balance_score = Column(Float)
    duration_seconds = Column(Float)
    result_snapshot = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=func.now())

class SimulationItem(Base):
    __tablename__ = "simulation_items"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    session_id = Column(PG_UUID(as_uuid=True), ForeignKey("simulation_sessions.id"), nullable=False)
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=True)
    length = Column(Float, nullable=False)
    width = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=True)
    rotation_allowed = Column(Boolean, default=True)
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())

class SimulationResult(Base):
    __tablename__ = "simulation_results"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    session_id = Column(PG_UUID(as_uuid=True), ForeignKey("simulation_sessions.id"), nullable=False)
    item_id = Column(PG_UUID(as_uuid=True), ForeignKey("simulation_items.id"), nullable=False)
    x = Column(Float, nullable=False)
    y = Column(Float, nullable=False)
    z = Column(Float, nullable=False)
    rot_x = Column(Float, default=0)
    rot_y = Column(Float, default=0)
    rot_z = Column(Float, default=0)
    layer = Column(Integer, default=0)
    timestamp = Column(DateTime(timezone=True), default=func.now())

# ================= MIDDLEWARE ===================
class MiddlewareDevice(Base):
    __tablename__ = "middleware_devices"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(200), nullable=False)
    type = Column(String(50), nullable=False)
    serial_number = Column(String(200), nullable=True)
    ip_address = Column(String(100), nullable=True)
    connection = Column(String(50), nullable=True)
    status = Column(String(40), default="offline")
    last_seen = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())

class MiddlewareEvent(Base):
    __tablename__ = "middleware_events"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    device_id = Column(PG_UUID(as_uuid=True), ForeignKey("middleware_devices.id"), nullable=True)
    raw_data = Column(Text, nullable=True)
    parsed_data = Column(JSONB, default={})
    timestamp = Column(DateTime(timezone=True), default=func.now())

class ContainerArrangement(Base):
    __tablename__ = "container_arrangements"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(200), nullable=True)
    total_containers = Column(Integer, default=0)
    total_destinations = Column(Integer, default=0)
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    mappings = relationship("ItemMapping", back_populates="arrangement", cascade="all, delete-orphan")
    items = relationship("ContainerItem", back_populates="arrangement", cascade="all, delete-orphan")

class ContainerItem(Base):
    __tablename__ = "container_items"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    arrangement_id = Column(PG_UUID(as_uuid=True), ForeignKey("container_arrangements.id"), nullable=False)
    destination = Column(String(100), nullable=False)
    renban_no = Column(String(100), nullable=False)
    sa = Column(String(100), nullable=True)
    container_size = Column(String(50), nullable=True)
    booking_no = Column(String(100), nullable=True)
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=True)
    pattern_id = Column(PG_UUID(as_uuid=True), ForeignKey("segment_patterns.id"), nullable=True)
    start_time = Column(String(20), nullable=True)
    t_t = Column(Integer, default=0)
    cumm = Column(Integer, default=0)
    position = Column(Integer, default=0, nullable=False)
    container_no_manual = Column(String(100), nullable=True)
    si_no = Column(String(100), nullable=True)
    seal_no = Column(String(100), nullable=True)
    tare = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    arrangement = relationship("ContainerArrangement", back_populates="items")
    container = relationship("Container", back_populates="container_items")
    pattern = relationship("SegmentPattern", back_populates="container_items")
    simulation_parts = relationship("ContainerSimulationPart", back_populates="container_item", cascade="all, delete-orphan", lazy="selectin")

class ShipmentHeader(Base):
    __tablename__ = "shipment_headers"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    header_id = Column(String(100), unique=True, index=True, nullable=False)
    destination = Column(String(200), nullable=False)
    lead_time = Column(DateTime(timezone=True), nullable=True)
    volume = Column(Float, default=0.0)
    shipping_box_suggestion = Column(String(100), nullable=True, default="-")
    total_items = Column(Integer, default=0)
    total_pcs = Column(Integer, default=0)
    status = Column(String(50), default="Open")
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

class ItemMapping(Base):
    __tablename__ = "item_mappings"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    arrangement_id = Column(PG_UUID(as_uuid=True), ForeignKey("container_arrangements.id"), nullable=False)
    container_number = Column(String, nullable=False)
    box_id = Column(String, nullable=False)
    part_number = Column(String, nullable=False)
    part_name = Column(String, nullable=True)
    quantity = Column(Integer, default=1)
    position_x = Column(Float, default=0.0)
    position_y = Column(Float, default=0.0)
    position_z = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    arrangement = relationship("ContainerArrangement", back_populates="mappings")

class PickingInstruction(Base):
    __tablename__ = "picking_instructions"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    instruction_code = Column(String(50), unique=True, nullable=False)
    picking_line_id = Column(PG_UUID(as_uuid=True), ForeignKey("picking_lines.id"), nullable=True)
    part_number = Column(String(100), nullable=False)
    part_name = Column(String(200), nullable=True)
    quantity_target = Column(Integer, default=1)
    quantity_picked = Column(Integer, default=0)
    status = Column(String(50), default="Pending")
    priority = Column(String(20), default="Normal")
    scheduled_date = Column(DateTime(timezone=True), default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    picking_line = relationship("PickingLine")

class PackingInstruction(Base):
    __tablename__ = "packing_instructions"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    instruction_code = Column(String(50), unique=True, nullable=False)
    packing_line_id = Column(PG_UUID(as_uuid=True), ForeignKey("packing_lines.id"), nullable=True)
    part_number = Column(String(100), nullable=False)
    part_name = Column(String(200), nullable=True)
    box_type = Column(String(50), nullable=True)
    quantity_target = Column(Integer, default=1)
    quantity_packed = Column(Integer, default=0)
    status = Column(String(50), default="Pending")
    priority = Column(String(20), default="Normal")
    scheduled_date = Column(DateTime(timezone=True), default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    packing_line = relationship("PackingLine")

class ContainerSimulationPart(Base):
    __tablename__ = "container_simulation_parts"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    container_item_id = Column(PG_UUID(as_uuid=True), ForeignKey("container_items.id"), nullable=False)
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=False)
    target_segment = Column(String(10), nullable=False, default="A")
    quantity = Column(Integer, default=1)
    priority = Column(Integer, default=0)
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    container_item = relationship("ContainerItem", back_populates="simulation_parts")
    asset = relationship("Asset")

class ContainerBoxPlacement(Base):
    __tablename__ = "container_box_placements"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=False)
    segment_id = Column(PG_UUID(as_uuid=True), ForeignKey("segments.id"), nullable=True)
    asset_id = Column(PG_UUID(as_uuid=True), ForeignKey("assets.id"), nullable=False)
    x = Column(Float, nullable=False, default=0.0)
    y = Column(Float, nullable=False, default=0.0)
    z = Column(Float, nullable=False, default=0.0)
    length = Column(Float, nullable=False)
    width = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    rotation = Column(String(10), default="0")
    meta_data = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    # [FIX] Relasi balik ke Container
    container = relationship("Container", back_populates="box_placements")
    segment = relationship("Segment")
    asset = relationship("Asset")
from sqlalchemy import Column, String, DateTime, Enum, Integer, Boolean, Float, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database.db import Base

# ================= ENUMS (Sesuai PRD) ===================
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
    # Dimensi & Berat (PENTING untuk Simulasi 3D Sesuai PRD)
    weight = Column(Float, default=0.0) 
    length = Column(Float, default=0.0) 
    width = Column(Float, default=0.0)  
    height = Column(Float, default=0.0)
    meta_data = Column(JSONB, default={}) # Menyimpan Commodity, P1, P2, MU, PackingLine, dll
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
    # Sesuai Mockup: Container Type (misal: "40 HC", "20 HC")
    code = Column(String(80), unique=True, nullable=False, index=True) 
    type = Column(String(40), default="20ft") 
    
    # Inner Dimensions (Sudah ada, tapi pastikan Float)
    inner_length = Column(Float, nullable=False, default=0.0)
    inner_width = Column(Float, nullable=False, default=0.0)
    inner_height = Column(Float, nullable=False, default=0.0)

    # --- TAMBAHAN BARU (Sesuai Mockup Outer) ---
    outer_length = Column(Float, default=0.0) 
    outer_width = Column(Float, default=0.0)
    outer_height = Column(Float, default=0.0)
    # --------------------------------------------

    max_weight = Column(Float, nullable=True) 
    status = Column(String(50), default="empty") 
    created_at = Column(DateTime(timezone=True), default=func.now())
    # Tambahkan Updated At agar rapi
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= BOX / PACKAGING MASTER (BARU) ===================
class Box(Base):
    """Model untuk master data Shipping Box atau Packaging"""
    __tablename__ = "boxes"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(80), unique=True, nullable=False, index=True) 
    name = Column(String(100), nullable=True)
    type = Column(String(40), default="carton") # Misalnya: carton, pallet, wooden_crate
    
    # Inner Dimensions (Sudah ada)
    inner_length = Column(Float, nullable=False)
    inner_width = Column(Float, nullable=False)
    inner_height = Column(Float, nullable=False)
    
    # --- TAMBAHAN BARU (Outer Dimensions) ---
    outer_length = Column(Float, default=0.0) 
    outer_width = Column(Float, default=0.0)
    outer_height = Column(Float, default=0.0)
    # ----------------------------------------

    max_weight = Column(Float, nullable=True) 
    status = Column(String(50), default="available") 
    meta_data = Column(JSONB, default={}) 
    owner_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True) 
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= SEGMENT PATTERN MASTER (BARU) ===================
class SegmentPattern(Base):
    """
    Master Data untuk Pola Pengisian Segmen (Segment Config).
    Menyimpan konfigurasi standar pengisian segmen dalam kontainer.
    Kolom dinamis (Pattern 1 - Pattern 7) disimpan dalam bentuk JSON.
    """
    __tablename__ = "segment_patterns"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(100), nullable=False, unique=True) # Misal: "P1-Standard"
    
    # Kita simpan konfigurasi segmen sebagai JSON.
    # Format: ["P1", "2UL", "MU", "-", "-", "-", "-"] (Array 7 elemen)
    pattern_config = Column(JSONB, default=[]) 
    
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= PICKING INSTRUCTION AREA MASTER & YELLOW LINE ===================
class PickingLine(Base):
    """
    Master Data untuk Picking Instruction Area.
    """
    __tablename__ = "picking_lines"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(50), nullable=False, unique=True, index=True) 
    description = Column(String(200), nullable=True) 
    
    # TAMBAHAN BARU: Category S, M, L, XL
    category = Column(String(20), nullable=False, default="M") 
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

# ================= PACKING LINE & PACKING STATUS===================
class PackingLine(Base):
    """
    Master Data untuk Packing Line Configuration.
    Menyimpan definisi Line packing (e.g. Line 1 - S, Line 2 - M).
    """
    __tablename__ = "packing_lines"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    code = Column(String(50), nullable=False, unique=True, index=True) # e.g. "PL-S-01"
    name = Column(String(100), nullable=False) # e.g. "Line 1"
    category = Column(String(20), nullable=False) # S, M, L, XL
    
    # Kapasitas atau status aktif
    is_active = Column(Boolean, default=True)
    meta_data = Column(JSONB, default={}) # Bisa simpan config tambahan
    
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

class Segment(Base):
    """Tabel Segmen A-H untuk Visualisasi 3D"""
    __tablename__ = "segments"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=False)
    name = Column(String(10), nullable=False) # A, B, C...
    fill_percentage = Column(Float, default=0.0) 
    weight_balance = Column(Float, default=0.0)
    meta_data = Column(JSONB, default={}) 

class ShipmentHeader(Base):
    """Tabel Header Pengiriman (Manifest)"""
    __tablename__ = "shipment_headers"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    order_id = Column(String(100), unique=True, index=True) 
    destination = Column(String(200))
    company = Column(String(200)) 
    departure_date = Column(DateTime(timezone=True), nullable=True)
    arrival_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(50), default="planned")
    created_at = Column(DateTime(timezone=True), default=func.now())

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
    """History Hasil Simulasi"""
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
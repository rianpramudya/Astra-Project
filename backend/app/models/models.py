from sqlalchemy import Column, String, DateTime, Enum, Integer, Boolean, Float, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB # PG_UUID is the alias used throughout
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from uuid import uuid4 # Import uuid4 for default values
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

    # --- [TAMBAHKAN BARIS INI] RELASI BALIK KE ITEMS ---
    # Agar kita bisa tahu container ini dipakai di item mana saja
    # Gunakan string "ContainerItem" karena class-nya didefinisikan di bawah
    container_items = relationship("ContainerItem", back_populates="container")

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

    # relasi balik ke Container (opsional, tapi berguna)
    # container = relationship("Container", backref="segments") # Ini dihapus karena container sudah punya backref "segments"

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

class ContainerArrangement(Base):
    """
    Header untuk Simulasi Container Arrangement (Rencana Pengiriman).
    Sekarang terhubung ke Container Fisik dan Segment Pattern.
    """
    __tablename__ = "container_arrangements"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    name = Column(String(200), nullable=True) # Optional Name (e.g. "Plan TPCAP 01")
    
    total_containers = Column(Integer, default=0)
    total_destinations = Column(Integer, default=0)
    
    created_by = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    mappings = relationship("ItemMapping", back_populates="arrangement", cascade="all, delete-orphan")

    # --- RELASI ITEM ---
    items = relationship("ContainerItem", back_populates="arrangement", cascade="all, delete-orphan")


class ContainerItem(Base):
    """
    Detail Item dalam Container Arrangement.
    Ini merepresentasikan SATU KONTAINER dalam sebuah rencana pengiriman.
    """
    __tablename__ = "container_items"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    
    # Relasi ke Header Arrangement
    arrangement_id = Column(PG_UUID(as_uuid=True), ForeignKey("container_arrangements.id"), nullable=False)
    
    # Info Dasar
    destination = Column(String(100), nullable=False) # Dest. (TPCAP, TMV)
    renban_no = Column(String(100), nullable=False)   # Renban No. (SPD1)
    sa = Column(String(100), nullable=True)           # SA (ONE, EGN)
    container_size = Column(String(50), nullable=True) # Cont. Size (40 HC) - Manual Input
    booking_no = Column(String(100), nullable=True)    # Booking No.

    # --- RELASI UTAMA (INTEGRASI BARU) ---
    # 1. Container Fisik (Opsional, user bisa pilih nanti)
    container_id = Column(PG_UUID(as_uuid=True), ForeignKey("containers.id"), nullable=True)
    
    # 2. Segment Pattern (Opsional, user harus pilih saat Add Container)
    pattern_id = Column(PG_UUID(as_uuid=True), ForeignKey("segment_patterns.id"), nullable=True)

    # Vanning Plan Data
    start_time = Column(String(20), nullable=True)    # 22:50
    t_t = Column(Integer, default=0)                  # T/T
    cumm = Column(Integer, default=0)                 # CUMM
    
    # Hasil Realisasi (Container No, Seal, SI)
    # container_no (String manual) dihapus/diganti logic relasi container_id,
    # tapi kita keep dulu untuk backward compatibility jika user ngetik manual.
    container_no_manual = Column(String(100), nullable=True)
    
    si_no = Column(String(100), nullable=True)
    seal_no = Column(String(100), nullable=True)
    tare = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=func.now())

    # Relasi SQLAlchemy
    arrangement = relationship("ContainerArrangement", back_populates="items")
    container = relationship("Container")   # Load data Container Fisik
    pattern = relationship("SegmentPattern") # Load data Pattern

# ================= SHIPMENT HEADER (BARU - SESUAI MOCKUP) ===================
class ShipmentHeader(Base):
    """
    Tabel Header Pengiriman (Manifest) Sesuai Mockup.
    Menyimpan data manifest pengiriman ke berbagai tujuan.
    """
    __tablename__ = "shipment_headers"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=func.gen_random_uuid())
    
    # Kolom Utama Sesuai Tabel di Mockup
    header_id = Column(String(100), unique=True, index=True, nullable=False) # e.g. HD-43ER23WD
    destination = Column(String(200), nullable=False) # e.g. Port of Manila
    lead_time = Column(DateTime(timezone=True), nullable=True) # e.g. 28-01-2025
    volume = Column(Float, default=0.0) # e.g. 2.39
    
    # Kolom Tambahan di Mockup
    shipping_box_suggestion = Column(String(100), nullable=True, default="-") # Kolom paling kanan
    
    # Statistik untuk Stat Cards (Cards Hitam di Atas UI)
    total_items = Column(Integer, default=0)
    total_pcs = Column(Integer, default=0)
    
    status = Column(String(50), default="Open") # Open, Calculated, Completed

    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

class ItemMapping(Base):
    __tablename__ = "item_mappings"

    # Use PG_UUID here to match your other models
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # Terhubung dengan Rencana Besar (Arrangement)
    # Use PG_UUID here as well
    arrangement_id = Column(PG_UUID(as_uuid=True), ForeignKey("container_arrangements.id"), nullable=False)
    
    # Detail Lokasi Barang
    container_number = Column(String, nullable=False) # Contoh: "CONT-01"
    box_id = Column(String, nullable=False)           # Contoh: "BOX-A123"
    part_number = Column(String, nullable=False)      # Contoh: "77012-0K180"
    part_name = Column(String, nullable=True)         # Contoh: "FUEL TANK"
    quantity = Column(Integer, default=1)
    
    # Posisi dalam 3D (Opsional, untuk visualisasi nanti)
    position_x = Column(Float, default=0.0)
    position_y = Column(Float, default=0.0)
    position_z = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relasi balik ke Arrangement
    arrangement = relationship("ContainerArrangement", back_populates="mappings")

class PickingInstruction(Base):
    """
    Tabel Transaksi/Instruksi Picking.
    Menyimpan perintah kerja: Apa yang diambil, Berapa banyak, Di mana.
    """
    __tablename__ = "picking_instructions"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # Identitas Instruksi
    instruction_code = Column(String(50), unique=True, nullable=False) # e.g. "PICK-2023-001"
    
    # Relasi ke Lokasi Kerja (Picking Line Master)
    picking_line_id = Column(PG_UUID(as_uuid=True), ForeignKey("picking_lines.id"), nullable=True)
    
    # Detail Barang
    part_number = Column(String(100), nullable=False)
    part_name = Column(String(200), nullable=True)
    quantity_target = Column(Integer, default=1)
    quantity_picked = Column(Integer, default=0)
    
    # Status Workflow
    status = Column(String(50), default="Pending") # Pending, In Progress, Completed, Cancelled
    priority = Column(String(20), default="Normal") # Low, Normal, High
    
    # Timestamp
    scheduled_date = Column(DateTime(timezone=True), default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())

    # Relasi
    picking_line = relationship("PickingLine")

class PackingInstruction(Base):
    """
    Tabel Instruksi Packing (Work Order).
    Menyimpan perintah: Barang apa, Box tipe apa, Di Line mana.
    """
    __tablename__ = "packing_instructions"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # Identitas Instruksi
    instruction_code = Column(String(50), unique=True, nullable=False) # e.g. "PACK-2023-001"
    
    # Relasi ke Lokasi Kerja (Packing Line Master)
    packing_line_id = Column(PG_UUID(as_uuid=True), ForeignKey("packing_lines.id"), nullable=True)
    
    # Detail Barang & Kemasan
    part_number = Column(String(100), nullable=False)
    part_name = Column(String(200), nullable=True)
    box_type = Column(String(50), nullable=True) # e.g. "Carton A", "Wooden Crate"
    
    quantity_target = Column(Integer, default=1)
    quantity_packed = Column(Integer, default=0)
    
    # Status Workflow
    status = Column(String(50), default="Pending") # Pending, Packing, Completed
    priority = Column(String(20), default="Normal") # Normal, High
    
    # Timestamp
    scheduled_date = Column(DateTime(timezone=True), default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())

    # Relasi
    packing_line = relationship("PackingLine")
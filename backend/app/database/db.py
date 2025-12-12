# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/database/db.py

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.utils.config import settings

# 1. Konfigurasi Engine
# Menggunakan DATABASE_URL dari config
engine = create_async_engine(
    settings.DATABASE_URL, 
    echo=False, # Set True untuk melihat log SQL di terminal (berguna untuk debugging)
    future=True
)

# 2. Session Maker 
# PENTING: Namanya harus AsyncSessionLocal agar cocok dengan seed.py
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# 3. Base Model
Base = declarative_base()

# 4. Fungsi Init DB (Membuat Tabel)
async def init_db():
    """Membuat semua tabel database jika belum ada."""
    # PENTING: Import models di sini agar Base.metadata mengenali tabelnya
    # Jika tidak di-import, create_all tidak akan membuat tabel apa pun.
    import app.models.models 
    
    async with engine.begin() as conn:
        # Hati-hati: drop_all akan menghapus data lama. 
        # Gunakan baris di bawah hanya jika ingin mereset database total.
        # await conn.run_sync(Base.metadata.drop_all) 
        
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables initialized successfully.")

# 5. Dependency Injection untuk FastAPI
async def get_db_session():
    """Dependency untuk mendapatkan sesi database di router."""
    async with AsyncSessionLocal() as session:
        yield session
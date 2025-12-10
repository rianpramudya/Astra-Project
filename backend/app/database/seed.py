# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/database/seed.py

import asyncio
from app.database.db import AsyncSessionLocal, init_db, engine
from app.models.models import User, UserRole, Base
from passlib.context import CryptContext
from sqlalchemy.future import select

# Konfigurasi hashing password
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_users():
    """Fungsi untuk Mereset DB & Membuat User Admin."""
    print("🔄 Memulai proses RESET & SEEDING database...")
    
    # 1. HAPUS SEMUA TABEL LAMA (Agar tabel baru seperti Segment/ShipmentHeader terbuat dengan benar)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        print("🗑️  Tabel lama dihapus.")
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Tabel baru berhasil dibuat (termasuk Segment & Header).")

    # 2. Buat User Admin
    async with AsyncSessionLocal() as db:
        admin_email = "admin@astra.co.id"
        admin_pass = "admin123"
        hashed_password = pwd_context.hash(admin_pass)
        
        new_user = User(
            name="Super Admin",
            email=admin_email,
            password_hash=hashed_password,
            role=UserRole.admin
        )
        
        db.add(new_user)
        
        try:
            await db.commit()
            print("✅ User Admin berhasil dibuat!")
            print(f"📧 Email: {admin_email}")
            print(f"🔑 Pass : {admin_pass}")
        except Exception as e:
            await db.rollback()
            print(f"❌ Gagal membuat user: {e}")

if __name__ == "__main__":
    asyncio.run(seed_users())
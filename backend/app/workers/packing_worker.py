# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/workers/packing_worker.py

from sqlalchemy.future import select
from uuid import UUID
from app.database.db import AsyncSessionLocal # Import pembuat sesi
from app.models.models import Asset, Container, SimulationSession, SimulationItem, SimulationResult

# Hapus parameter 'db' dari argumen fungsi
async def run_packing_algorithm(session_id: UUID, container_id: UUID, asset_ids: list[UUID]):
    """
    Algoritma Sederhana (MVP): Menyusun aset secara linear sepanjang sumbu X.
    """
    print(f"WORKER: Memulai simulasi untuk Session {session_id}")

    # Buka sesi database baru khusus untuk worker ini
    async with AsyncSessionLocal() as db:
        try:
            # 1. Ambil Data Container
            container_q = await db.execute(select(Container).where(Container.id == container_id))
            container = container_q.scalars().first()
            
            if not container:
                print("WORKER ERROR: Container not found")
                return

            # 2. Ambil Data Assets
            assets_q = await db.execute(select(Asset).where(Asset.id.in_(asset_ids)))
            assets = assets_q.scalars().all()

            # Koordinat awal (pojok kiri bawah container)
            current_x, current_y, current_z = 0.0, 0.0, 0.0
            
            # 3. Loop Packing (Logic Penempatan)
            for asset in assets:
                # [cite_start]Asumsi dimensi default (karena belum ada di tabel Asset) [cite: 137]
                l, w, h = 300.0, 300.0, 300.0 

                # [cite_start]Cek apakah muat di panjang (X) - Logic sederhana First-Fit [cite: 93, 260]
                if current_x + l > container.inner_length:
                    current_x = 0
                    current_z += w # Pindah ke baris baru
                
                # Simpan Item ke DB
                sim_item = SimulationItem(
                    session_id=session_id,
                    asset_id=asset.id,
                    length=l, width=w, height=h,
                    rotation_allowed=True
                )
                db.add(sim_item)
                await db.flush() # Flush untuk generate ID sim_item

                # Simpan Hasil Posisi
                placement = SimulationResult(
                    session_id=session_id,
                    item_id=sim_item.id,
                    x=current_x,
                    y=current_y,
                    z=current_z,
                    layer=1
                )
                db.add(placement)
                
                # Geser posisi X
                current_x += l

            # 4. Update Status Session Selesai
            session_q = await db.execute(select(SimulationSession).where(SimulationSession.id == session_id))
            session = session_q.scalars().first()
            if session:
                session.status = "completed"
            
            await db.commit()
            print(f"WORKER: Simulasi Selesai. {len(assets)} item ditempatkan.")
            
        except Exception as e:
            print(f"WORKER ERROR: {e}")
            await db.rollback() # Rollback jika ada error
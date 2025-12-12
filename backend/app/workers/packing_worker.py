# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/workers/packing_worker.py

import asyncio
from sqlalchemy.future import select
from sqlalchemy import update
from uuid import UUID
import math

from app.database.db import AsyncSessionLocal
from app.models.models import Asset, Container, SimulationSession, SimulationItem, SimulationResult

# Definisi Segmen (A-H) untuk reporting 3D
SEGMENT_NAMES = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']

async def run_packing_algorithm(session_id: UUID, container_id: UUID, asset_ids: list[UUID]):
    """
    Algoritma 3D Bin Packing "Shelf Best-Fit" (Real Logic).
    Menyusun item berdasarkan layer (shelf) untuk memaksimalkan penggunaan ruang
    dan menghitung KPI nyata (bukan dummy).
    """
    print(f"📦 WORKER START: Processing Session {session_id}")

    async with AsyncSessionLocal() as db:
        try:
            # 1. Fetch Container Data
            container_q = await db.execute(select(Container).where(Container.id == container_id))
            container = container_q.scalars().first()
            
            if not container:
                raise ValueError(f"Container {container_id} not found.")

            # Dimensi Kontainer (konversi ke float untuk keamanan kalkulasi)
            # Asumsi satuan di DB konsisten (misal: cm atau mm).
            cont_len = float(container.inner_length or 0)
            cont_wid = float(container.inner_width or 0)
            cont_hgt = float(container.inner_height or 0)

            if cont_len <= 0 or cont_wid <= 0 or cont_hgt <= 0:
                print("❌ WORKER ERROR: Container dimensions invalid (0).")
                await update_session_status(db, session_id, "failed")
                return

            # Hitung panjang per segmen (untuk A-H)
            segment_length_size = cont_len / 8.0

            # 2. Fetch Assets Data
            assets_q = await db.execute(select(Asset).where(Asset.id.in_(asset_ids)))
            assets = assets_q.scalars().all()

            if not assets:
                print("⚠️ WORKER WARN: No assets to pack.")
                await update_session_status(db, session_id, "completed")
                return

            # 3. Pre-Processing Items
            # Urutkan item dari yang paling tinggi/besar (Height DESC, then Volume DESC)
            # Strategi ini membantu mengurangi gap vertikal.
            items_to_pack = []
            for asset in assets:
                # Validasi dimensi item
                l = float(asset.length or 0)
                w = float(asset.width or 0)
                h = float(asset.height or 0)
                weight = float(asset.weight or 0)

                # Skip item cacat data
                if l <= 0 or w <= 0 or h <= 0:
                    print(f"⚠️ Skip Asset {asset.asset_tag}: Invalid dimensions.")
                    continue

                items_to_pack.append({
                    "asset": asset,
                    "l": l, "w": w, "h": h,
                    "vol": l * w * h,
                    "weight": weight
                })

            # Sorting: Tinggi -> Volume (Desc)
            items_to_pack.sort(key=lambda x: (x['h'], x['vol']), reverse=True)

            # 4. Packing Logic (Shelf Algorithm Sederhana)
            # Kita mengisi barang dari (0,0,0).
            # Sumbu X = Panjang (Length), Y = Tinggi (Height), Z = Lebar (Width)
            # Logika: Isi sepanjang X (row), jika penuh geser Z (shelf), jika penuh geser Y (layer atas).
            
            placements = []
            
            # Pointer saat ini
            current_x = 0.0
            current_y = 0.0 # Posisi vertikal (lantai)
            current_z = 0.0 
            
            # Tracking untuk baris/layer saat ini
            shelf_max_height = 0.0  # Tinggi maksimum item di shelf ini (untuk tumpukan berikutnya)
            row_max_z = 0.0         # Lebar yang terpakai di baris X saat ini

            total_packed_vol = 0.0
            total_packed_weight = 0.0

            for item in items_to_pack:
                l, w, h = item['l'], item['w'], item['h']

                # Cek apakah muat di baris X saat ini?
                if current_x + l > cont_len:
                    # Tidak muat di X, pindah ke baris baru di Z (belakangnya)
                    current_x = 0.0
                    current_z += row_max_z # Geser ke belakang sesuai lebar item terbesar di row sebelumnya
                    row_max_z = 0.0 # Reset lebar row baru

                # Cek apakah muat di lebar Z saat ini?
                if current_z + w > cont_wid:
                    # Tidak muat di Z (lantai penuh), naik ke atas (Y)
                    current_x = 0.0
                    current_z = 0.0
                    current_y += shelf_max_height # Naik ke atas shelf sebelumnya
                    shelf_max_height = 0.0 # Reset tinggi shelf baru

                # Cek apakah muat di tinggi Y (Atap kontainer)?
                if current_y + h > cont_hgt:
                    print(f"⚠️ Item {item['asset'].asset_tag} tidak muat (Container Penuh).")
                    continue # Item ini tertinggal (unpacked)

                # --- PLACEMENT VALID ---
                # Update tracking dimensi shelf/row
                if h > shelf_max_height: shelf_max_height = h
                if w > row_max_z: row_max_z = w

                # Tentukan Segmen (A-H) berdasarkan titik tengah item di sumbu X
                center_x = current_x + (l / 2)
                segment_index = min(int(center_x / segment_length_size), 7) # 0-7
                segment_name = SEGMENT_NAMES[segment_index]

                # Simpan Data untuk Insert DB
                placements.append({
                    "asset_id": item['asset'].id,
                    "dims": (l, w, h, item['weight']),
                    "coords": (current_x, current_y, current_z),
                    "segment": segment_name
                })

                # Update Stats
                total_packed_vol += item['vol']
                total_packed_weight += item['weight']

                # Geser pointer X untuk item berikutnya
                current_x += l

            # 5. Database Transaction (Batch Insert)
            # Simpan SimulationItem & SimulationResult
            for p in placements:
                # A. Buat SimulationItem (Snapshot dimensi saat simulasi)
                sim_item = SimulationItem(
                    session_id=session_id,
                    asset_id=p['asset_id'],
                    length=p['dims'][0],
                    width=p['dims'][1],
                    height=p['dims'][2],
                    weight=p['dims'][3],
                    rotation_allowed=False, # Simplifikasi MVP
                    meta_data={"segment": p['segment']} # Simpan info segmen
                )
                db.add(sim_item)
                await db.flush() # Perlu flush untuk dapet ID sim_item

                # B. Buat SimulationResult (Koordinat)
                sim_result = SimulationResult(
                    session_id=session_id,
                    item_id=sim_item.id,
                    x=p['coords'][0],
                    y=p['coords'][1], # Y adalah tinggi di Three.js standard (kadang Z, tapi kita pakai Y=Up)
                    z=p['coords'][2],
                    rotation=0
                )
                db.add(sim_result)

            # 6. Finalize Session
            # Hitung Utilization Global
            container_vol = cont_len * cont_wid * cont_hgt
            utilization_pct = (total_packed_vol / container_vol) * 100 if container_vol > 0 else 0
            
            # Update Session Status
            q_update = (
                update(SimulationSession)
                .where(SimulationSession.id == session_id)
                .values(
                    status="completed"
                    # Di masa depan: simpan utilization_score di sini jika kolomnya ada
                )
            )
            await db.execute(q_update)
            await db.commit()

            print(f"✅ WORKER SUCCESS: Packed {len(placements)}/{len(assets)} items. Util: {utilization_pct:.2f}%")

        except Exception as e:
            print(f"❌ WORKER CRITICAL ERROR: {str(e)}")
            await db.rollback()
            await update_session_status(db, session_id, "failed")

async def update_session_status(db, session_id, status):
    """Helper untuk update status jika terjadi error awal"""
    try:
        await db.execute(
            update(SimulationSession)
            .where(SimulationSession.id == session_id)
            .values(status=status)
        )
        await db.commit()
    except:
        pass
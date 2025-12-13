# backend/fix_migrations.py

import subprocess
import sys

# ✅ TAMBAHKAN SEMUA MIGRATION YANG KONFLIK
migrations_to_stamp = [
    "f663d15cee26",  # Add boxes table
    "79e07ade9a06",  # Add containers
    "078d6c8c56df",  # Add category to picking_lines (BARU)
    # Tambahkan lagi jika masih error
]

print("🔧 Fixing migration conflicts...\n")

for migration_id in migrations_to_stamp:
    print(f"📌 Stamping migration: {migration_id}")
    result = subprocess.run(
        ["alembic", "stamp", migration_id],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print(f"✅ Successfully stamped {migration_id}\n")
    else:
        print(f"❌ Failed to stamp {migration_id}")
        print(result.stderr)
        sys.exit(1)

print("🚀 Trying upgrade to head...")
result = subprocess.run(
    ["alembic", "upgrade", "head"],
    capture_output=True,
    text=True
)

print(result.stdout)

if result.returncode == 0:
    print("✅ Migration successful!")

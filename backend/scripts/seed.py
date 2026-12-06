#!/usr/bin/env python3
"""Idempotent database seed script for PreDrive AI Backend M3.

Creates:
- 1 organization ("Nhà xe Phương Trang - Chi nhánh Miền Nam")
- 1 manager (username: quanly / password: quanly123)
- 1 dispatcher (username: trucban / password: trucban123)
- 5 Vietnamese drivers (taixe001..taixe005 / password: taixe123)
- 5 vehicles
- ~30 days of historical sessions & events with alerts concentrated around 02:00-04:00 AM VN time.
"""
import os
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent
for p in (str(BACKEND_DIR), str(ROOT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.core.database import Base, SessionLocal, engine
from app.services.seed import seed_database


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        summary = seed_database(db)
    print("=== SEED DATABASE M3 COMPLETED (IDEMPOTENT) ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print("\nTài khoản mẫu:")
    print("  - Quản lý (manager):     quanly / quanly123")
    print("  - Người trực (dispatch): trucban / trucban123")
    print("  - Tài xế 1..5 (driver):  taixe001..taixe005 / taixe123")
    print("  - Mã ghép xe mẫu:        GHEPXE01..GHEPXE05")


if __name__ == "__main__":
    main()


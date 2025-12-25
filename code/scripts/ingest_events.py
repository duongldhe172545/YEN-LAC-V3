"""CLI cho P2-INGEST (nạp sự kiện)

Ghi chú kỹ thuật:
- Script này nằm trong `code/scripts/` nhưng import `core.*` (nằm trong `code/core/`).
- Để chạy trực tiếp từ repo root (ví dụ: `python code/scripts/ingest_events.py ...`) mà không cần set
  `PYTHONPATH` (biến môi trường đường dẫn Python), script tự nhét `repo_root/code` vào `sys.path`.
"""

from __future__ import annotations

import sys

import argparse
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path(__file__).resolve().parents[2]
CODE_DIR = REPO_ROOT / "code"
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from core.ingest_pipeline import ingest_records, read_csv_events


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo_root", required=True, help="Đường dẫn repo root (chứa registry/)")
    ap.add_argument("--input_csv", required=True, help="CSV input events")
    ap.add_argument("--source_batch_id", default=None, help="Mã batch nguồn (ví dụ: VDCD_20251224_001)")
    args = ap.parse_args()

    repo_root = Path(args.repo_root).resolve()
    input_csv = Path(args.input_csv).resolve()

    source_batch_id = args.source_batch_id or f"BATCH_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"

    records = read_csv_events(input_csv)
    res = ingest_records(repo_root=repo_root, records=records, source_batch_id=source_batch_id)

    print(f"accepted={res.accepted} duplicated={res.duplicated} quarantined={res.quarantined}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

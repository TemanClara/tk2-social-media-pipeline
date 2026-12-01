"""Pulihkan relasi balasan-ke-balasan TikTok dari arsip mentah.

Endpoint balasan TikTok mengembalikan semua balasan dalam satu utas datar di
bawah komentar induk, termasuk balasan yang menanggapi balasan lain. Dataset
hanya menyimpan parent_id = komentar induk, tetapi respons yang diarsipkan di
data/raw/<run_id>/tiktok_replies_*.json.gz masih memuat `replied_to_comment_id`.
Skrip ini membacanya tanpa scraping ulang.

    python -m src.relasi_balasan
    -> data/processed/relasi_balasan.csv
       item_id, parent_id, replied_to_comment_id, langsung_ke_induk

`langsung_ke_induk` = "ya" bila balasan menanggapi komentar induk, "tidak" bila
menanggapi balasan lain (lihat replied_to_comment_id). File keluaran tidak
memuat teks, tetapi tetap berada di data/processed (tidak di-commit).
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--raw", default=str(ROOT / "data/raw"))
    p.add_argument("--keluaran", default=str(ROOT / "data/processed/relasi_balasan.csv"))
    args = p.parse_args()

    relasi, halaman = {}, 0
    for path in sorted(Path(args.raw).glob("*/tiktok_replies_*.json.gz")):
        halaman += 1
        with gzip.open(path, "rt", encoding="utf-8") as f:
            data = json.load(f)
        for r in data.get("replies") or []:
            induk = r.get("parent_comment_id")
            ke = r.get("replied_to_comment_id")
            relasi[str(r["id"])] = {
                "item_id": str(r["id"]),
                "parent_id": str(induk) if induk else "",
                "replied_to_comment_id": str(ke) if ke else "",
                "langsung_ke_induk": "tidak" if ke and ke != induk else "ya",
            }
    out = Path(args.keluaran)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "parent_id", "replied_to_comment_id", "langsung_ke_induk"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(relasi.values())
    c = Counter(r["langsung_ke_induk"] for r in relasi.values())
    print(f"{halaman} halaman arsip, {len(relasi)} balasan: {c['ya']} langsung ke induk, "
          f"{c['tidak']} ke balasan lain. Ditulis ke {out}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

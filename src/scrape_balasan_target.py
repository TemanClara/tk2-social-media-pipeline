"""Ambil ulang balasan TikTok untuk komentar induk tertentu (RQ3).

Run B hanya mengambil satu halaman balasan dari halaman komentar teratas, jadi
komentar emas yang kritis dan punya balasan bisa tidak punya utas di dataset.
Skrip ini mengambil balasan khusus untuk komentar-komentar itu, memakai
scraper, salt, penyamaran mention, dan format run yang sama dengan
`run_scrape`, sehingga `python -m src.process` menggabungkannya seperti run
lain (balasan yang sudah ada dilewati sebagai duplikat).

Induk dipilih otomatis dari label emas: relevan, sikap kritik_substantif atau
kritik_nonsubstantif, reply_count > 0 di dataset, tetapi belum punya balasan
di dataset. Bisa juga memberi daftar sendiri lewat --induk (CSV berkolom
id_komentar).

    python -m src.scrape_balasan_target --dry-run    # lihat daftar induk saja
    python -m src.scrape_balasan_target              # ambil balasan
    python -m src.process                            # buat dataset versi baru

PSEUDONYM_SALT di .env harus sama dengan run sebelumnya.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from src.common.config import Settings, load_keywords
from src.common.logging_setup import new_run_id, setup_logging
from src.common.manifest import RunManifest
from src.common.storage import BatchWriter, RawArchive, SeenStore
from src.scrapers._common import RunOptions
from src.scrapers.tiktok_scraper import TikTokScraper

ROOT = Path(__file__).resolve().parents[1]
KRITIK = {"kritik_substantif", "kritik_nonsubstantif"}


def baca_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pilih_induk(label: Path, dataset: Path, daftar: Path | None) -> list[dict]:
    data = {d["item_id"]: d for d in baca_csv(dataset)}
    punya_balasan = {d["parent_id"] for d in data.values() if d["item_type"] == "reply"}
    if daftar:
        ids = [r["id_komentar"] for r in baca_csv(daftar)]
    else:
        ids = [r["id_komentar"] for r in baca_csv(label)
               if r["relevansi"] == "relevan" and r["sikap"] in KRITIK]
    induk = []
    for i in ids:
        d = data.get(i)
        if not d:
            print(f"  {i}: tidak ada di dataset, dilewati")
            continue
        n = int(float(d.get("reply_count") or 0))
        if n > 0 and i not in punya_balasan:
            induk.append({"id": i, "video": d["conversation_id"], "reply_count": n})
    return induk


def main() -> int:
    p = argparse.ArgumentParser(description="Ambil ulang balasan TikTok untuk komentar induk tertentu.")
    p.add_argument("--label", default=str(ROOT / "data/processed/anotasi_tk3_v2/label_emas.csv"))
    p.add_argument("--dataset", default=str(ROOT / "data/processed/dataset_v05.csv"))
    p.add_argument("--induk", help="CSV berkolom id_komentar; menggantikan pemilihan otomatis")
    p.add_argument("--reply-pages", type=int, default=5, help="halaman balasan per induk (~20 per halaman)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    induk = pilih_induk(Path(args.label), Path(args.dataset), Path(args.induk) if args.induk else None)
    total = sum(x["reply_count"] for x in induk)
    print(f"{len(induk)} komentar induk, reply_count total {total}.")
    if args.dry_run or not induk:
        for x in induk:
            print(f"  {x['id']} (video {x['video']}): {x['reply_count']} balasan")
        return 0

    run_id = new_run_id("tiktok")
    logger = setup_logging(run_id)
    settings = Settings.from_env()
    keywords = load_keywords()
    options = RunOptions(tiktok_replies=args.reply_pages, mask_mentions=True)
    manifest = RunManifest(
        run_id=run_id, platform="tiktok",
        params={"mode": "balasan_target", "induk": len(induk), "reply_pages": args.reply_pages,
                "mask_mentions": True, "sumber_induk": args.induk or "label_emas: sikap kritik",
                "request_delay_seconds": settings.request_delay_seconds},
        keywords_snapshot=keywords,
    )
    archive = RawArchive(settings.raw_dir, run_id)
    scraper = TikTokScraper(settings, keywords, logger, archive=archive)
    scraper.options = options
    seen = SeenStore(settings.raw_dir / "_seen_tiktok.txt")
    status = "completed"
    try:
        with BatchWriter(settings.interim_dir, run_id, 500) as writer:
            try:
                for k, x in enumerate(induk, 1):
                    logger.info("[%d/%d] balasan komentar %s", k, len(induk), x["id"])
                    for record in scraper._replies({"id": x["id"]}, {"id": x["video"]}, "rq3_balasan_target"):
                        manifest.bump("fetched")
                        if record["item_id"] in seen:
                            manifest.bump("duplicates")
                            continue
                        writer.write(record)
                        manifest.bump("written")
                        manifest.bump("written_reply")
                        seen.add(record["item_id"])
            except KeyboardInterrupt:
                status = "interrupted"
            logger.info("Selesai. %d balasan baru, %d duplikat.", writer.total, manifest.counts["duplicates"])
    finally:
        seen.close()
        for key, value in scraper.stats.items():
            manifest.bump(key, value)
        manifest.counts["raw_pages"] = archive.total
        manifest.finish(status)
        manifest.save(settings.interim_dir / run_id / "manifest.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

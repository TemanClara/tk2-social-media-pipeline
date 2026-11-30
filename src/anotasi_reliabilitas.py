"""Laporan reliabilitas anotasi TK-3, pelengkap `anotasi_tk3 kesepakatan`.

`python -m src.anotasi_tk3 kesepakatan` menghitung kappa, persen sepakat, dan
prevalensi, lalu membuat lembar adjudikasi di data/processed/ (tidak di-commit).
Skrip ini membaca workbook yang sama dan menambahkan tiga hal yang dibutuhkan
laporan:

  - interval kepercayaan 95% (bootstrap) untuk kappa, karena n sebagian kolom
    kecil (penanda_pp dan lapis 2 hanya belasan sampai puluhan komentar);
  - AC1 Gwet sebagai pembanding kappa pada kolom berprevalensi timpang, tempat
    kappa bisa rendah meski kesepakatan tinggi (Feinstein dan Cicchetti, 1990;
    Gwet, 2008);
  - matriks silang dan analisis sensitivitas untuk melihat batas kategori mana
    yang paling sering diperdebatkan.

Semua keluaran berupa AGREGAT tanpa teks maupun ID komentar, ditulis ke
outputs/tables/ sehingga aman di-commit:

  anot_01_reliabilitas_<fase>.csv  per pasangan x kolom
  anot_02_matriks_<fase>.csv       matriks silang relevansi, sentimen, sikap
  anot_03_sensitivitas_<fase>.csv  kappa bila kategori digabung
  anot_ringkasan_<fase>.json       angka proses (komentar beda, ragu, kode catatan)

Jalankan dari root repo, sesudah semua workbook berstatus lengkap dan sebelum
adjudikasi (kappa selalu dihitung dari label sebelum adjudikasi):
    python -m src.anotasi_reliabilitas --fase utama
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from src.anotasi_tk3 import (BAWAAN_KELUARAN, KOLOM_EMAS, LAPIS2, NILAI, ROOT, SYARAT_KAPPA,
                             cohen_kappa, gagal, muat_semua, periksa_kelengkapan)

BAWAAN_TABEL = ROOT / "outputs/tables"

# Tafsir Landis dan Koch (1977), sama dengan yang dipakai codebook.
RENTANG = [(0.80, "hampir sempurna"), (0.60, "substansial"), (0.40, "sedang"),
           (0.20, "lemah"), (0.00, "sangat lemah")]

# Analisis sensitivitas: kolom asal, syarat item, pemetaan label, dan kategori hasil.
# Dipakai untuk memutuskan apakah kolom berkappa rendah lebih andal bila digabung
# (aturan codebook: kolom dengan kappa < 0,40 direvisi atau digabung).
SENSITIVITAS = {
    "sikap_kritik_digabung": ("sikap", SYARAT_KAPPA["sikap"],
                              lambda r: "kritik" if r["sikap"].startswith("kritik") else r["sikap"],
                              ["fan_culture", "kritik", "lainnya"]),
    "sikap_fan_vs_bukan": ("sikap", SYARAT_KAPPA["sikap"],
                           lambda r: "fan_culture" if r["sikap"] == "fan_culture" else "bukan",
                           ["fan_culture", "bukan"]),
    "lapis2_ada_elemen": ("lapis 2", SYARAT_KAPPA["el_afeksi"],
                          lambda r: "ya" if any(r[k] == "ya" for k in LAPIS2) else "tidak",
                          ["ya", "tidak"]),
}
MATRIKS = ["relevansi", "sentimen", "sikap"]


def tafsir(k: float | None) -> str:
    if k is None:
        return "tak terdefinisi"
    if k < 0:
        return "buruk"
    return next(label for batas, label in RENTANG if k > batas or batas == 0.00)


def gwet_ac1(a: list[str], b: list[str], kategori: list[str]) -> float | None:
    """AC1 Gwet (2008) untuk dua annotator; peluang kebetulan dari prevalensi gabungan."""
    n, q = len(a), len(kategori)
    if n == 0 or q < 2:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    cnt = Counter(a) + Counter(b)
    pe = sum((cnt[k] / (2 * n)) * (1 - cnt[k] / (2 * n)) for k in kategori) / (q - 1)
    return None if pe >= 1 else (po - pe) / (1 - pe)


def ik_bootstrap(a: list[str], b: list[str], ulang: int, rng: random.Random) -> tuple[float | None, float | None]:
    """IK 95% persentil: komentar diambil ulang dengan pengembalian.

    Bila lebih dari 10% sampel ulang membuat kappa tak terdefinisi (semua label
    sama), interval tidak dilaporkan karena tidak bisa ditafsirkan.
    """
    n = len(a)
    if n < 2:
        return None, None
    hasil = []
    for _ in range(ulang):
        idx = [rng.randrange(n) for _ in range(n)]
        k, _ = cohen_kappa([a[i] for i in idx], [b[i] for i in idx])
        if k is not None:
            hasil.append(k)
    if len(hasil) < 0.9 * ulang:
        return None, None
    hasil.sort()
    m = len(hasil) - 1
    return hasil[round(0.025 * m)], hasil[round(0.975 * m)]


def sebaran(label: list[str], kategori: list[str]) -> str:
    c = Counter(label)
    return ", ".join(f"{k} {c[k] / len(label):.0%}" for k in kategori if c[k]) if label else ""


def f3(x: float | None) -> str:
    return "" if x is None else f"{x:.3f}"


def main() -> None:
    p = argparse.ArgumentParser(description="Reliabilitas anotasi TK-3: kappa + IK 95%, AC1, matriks silang.")
    p.add_argument("--fase", choices=["pilot", "utama"], required=True)
    p.add_argument("--folder", default=str(BAWAAN_KELUARAN), help="folder workbook dan penugasan.csv")
    p.add_argument("--keluaran", default=str(BAWAAN_TABEL))
    p.add_argument("--ulang", type=int, default=2000, help="jumlah sampel ulang bootstrap")
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--paksa", action="store_true", help="tetap hitung walau ada baris belum lengkap")
    args = p.parse_args()

    folder, out = Path(args.folder), Path(args.keluaran)
    sheet = "Pilot" if args.fase == "pilot" else "Utama"
    penugasan, data = muat_semua(folder, sheet)
    tugas_item = [t for t in penugasan if t["fase"] == args.fase]
    tugas = defaultdict(list)
    for t in tugas_item:
        for n in t["annotator"].split(";"):
            tugas[n].append(t["id_komentar"])
    masalah = periksa_kelengkapan(data, tugas)
    if masalah and not args.paksa:
        gagal(f"{masalah} baris belum lengkap. Perbaiki dulu, atau pakai --paksa untuk hasil sementara.")

    grup = defaultdict(list)   # sama dengan `kesepakatan`: pilot semua pasangan, utama per batch
    for t in tugas_item:
        for a, b in combinations(sorted(t["annotator"].split(";")), 2):
            grup[(a, b)].append(t["id_komentar"])

    rng = random.Random(args.seed)
    rel, mat, sens, ringkas = [], [], [], {}
    for (a, b), ids in sorted(grup.items()):
        pembanding = f"{a} vs {b}"
        ids = [i for i in ids if i in data[a] and i in data[b]]
        for k in KOLOM_EMAS:
            pas = [i for i in ids if SYARAT_KAPPA[k](data[a][i]) and SYARAT_KAPPA[k](data[b][i])]
            la, lb = [data[a][i][k] for i in pas], [data[b][i][k] for i in pas]
            kap, po = cohen_kappa(la, lb)
            lo, hi = ik_bootstrap(la, lb, args.ulang, rng) if kap is not None else (None, None)
            rel.append({"fase": args.fase, "pembanding": pembanding, "kolom": k, "n": len(pas),
                        "persen_sepakat": f3(po) if pas else "", "kappa": f3(kap),
                        "ik95_bawah": f3(lo), "ik95_atas": f3(hi), "tafsir_kappa": tafsir(kap),
                        "ac1_gwet": f3(gwet_ac1(la, lb, NILAI[k])),
                        "prevalensi_1": sebaran(la, NILAI[k]), "prevalensi_2": sebaran(lb, NILAI[k])})
            if k in MATRIKS:
                cnt = Counter(zip(la, lb))
                for x in NILAI[k]:
                    for y in NILAI[k]:
                        mat.append({"fase": args.fase, "pembanding": pembanding, "kolom": k,
                                    "label_1": x, "label_2": y, "jumlah": cnt[(x, y)]})

        for nama, (asal, syarat, peta, kat) in SENSITIVITAS.items():
            pas = [i for i in ids if syarat(data[a][i]) and syarat(data[b][i])]
            la, lb = [peta(data[a][i]) for i in pas], [peta(data[b][i]) for i in pas]
            kap, po = cohen_kappa(la, lb)
            lo, hi = ik_bootstrap(la, lb, args.ulang, rng) if kap is not None else (None, None)
            sens.append({"fase": args.fase, "pembanding": pembanding, "varian": nama, "kolom_asal": asal,
                         "n": len(pas), "persen_sepakat": f3(po) if pas else "", "kappa": f3(kap),
                         "ik95_bawah": f3(lo), "ik95_atas": f3(hi), "ac1_gwet": f3(gwet_ac1(la, lb, kat))})

        beda_kolom = Counter()
        kaskade = 0
        for i in ids:
            for k in KOLOM_EMAS:
                va, vb = data[a][i][k], data[b][i][k]
                if va != vb:
                    beda_kolom[k] += 1
                    kaskade += (not va) or (not vb)
        kode = Counter(c.lower() for n in (a, b) for i in ids for c in re.findall(r"#\w+", data[n][i]["catatan"]))
        ringkas[pembanding] = {
            "komentar": len(ids),
            "relevan_menurut_keduanya": sum(data[a][i]["relevansi"] == data[b][i]["relevansi"] == "relevan" for i in ids),
            "komentar_dengan_beda": sum(any(data[a][i][k] != data[b][i][k] for k in KOLOM_EMAS) for i in ids),
            "baris_beda_per_kolom": dict(beda_kolom),
            "baris_beda_total": sum(beda_kolom.values()),
            "baris_beda_kaskade": kaskade,
            "komentar_ragu": sum("ya" in (data[a][i]["ragu"], data[b][i]["ragu"]) for i in ids),
            "ragu_per_annotator": {n: sum(data[n][i]["ragu"] == "ya" for i in ids) for n in (a, b)},
            "kode_catatan": dict(kode.most_common()),
        }

    out.mkdir(parents=True, exist_ok=True)
    for nama, baris in ((f"anot_01_reliabilitas_{args.fase}.csv", rel),
                        (f"anot_02_matriks_{args.fase}.csv", mat),
                        (f"anot_03_sensitivitas_{args.fase}.csv", sens)):
        with open(out / nama, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(baris[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(baris)
    ringkas["_metode"] = {"bootstrap_ulang": args.ulang, "seed": args.seed,
                          "kappa": "Cohen, dari label sebelum adjudikasi; syarat item per kolom sama dengan anotasi_tk3",
                          "prevalensi_1_2": "sebaran label annotator pertama dan kedua pada nama pembanding"}
    with open(out / f"anot_ringkasan_{args.fase}.json", "w", encoding="utf-8") as f:
        json.dump(ringkas, f, ensure_ascii=False, indent=2)

    print(f"\nReliabilitas fase {args.fase} (kappa [IK 95%] | AC1), n di kolom terakhir\n")
    for r in rel:
        ik = f"[{r['ik95_bawah']}, {r['ik95_atas']}]" if r["ik95_bawah"] else "[-]"
        print(f"{r['pembanding']:<18} {r['kolom']:<14} {r['kappa'] or 'n/a':>6} {ik:<17} | {r['ac1_gwet']:>6}  n={r['n']}")
    print("\nSensitivitas:")
    for r in sens:
        print(f"{r['pembanding']:<18} {r['varian']:<22} kappa {r['kappa'] or 'n/a':>6}  AC1 {r['ac1_gwet']:>6}  n={r['n']}")
    print(f"\nDitulis ke {out}: anot_01..03_*_{args.fase}.csv dan anot_ringkasan_{args.fase}.json")


if __name__ == "__main__":
    main()

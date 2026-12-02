"""Analisis RQ-3: respons pendukung pada utas balasan komentar kritis.

Membaca data privat di data/processed/ dan menulis hanya tabel agregat
(tanpa teks, ID, atau hash) ke outputs/tables/rq3_*.csv dan rq3_ringkasan.json.

Jalankan dari akar repo:

    python -m src.analisis_rq3

Masukan (semuanya privat, tidak di-commit):
    data/processed/dataset_v06.csv              dataset akhir (balasan lengkap RQ-3)
    data/processed/relasi_balasan.csv           keluaran src/relasi_balasan.py
    data/processed/anotasi_tk3_v2/label_emas.csv
    data/processed/anotasi_rq3/label_rq3_clara.csv     label pelabel utama
    data/processed/anotasi_rq3/label_rq3_azzahra.csv   label pelabel kedua (40 balasan)

Unit analisis: balasan langsung ke komentar induk kritis (relevansi = relevan,
sikap = kritik_substantif atau kritik_nonsubstantif di label emas), eligible,
dan bukan ditulis penulis induk. Balasan yang menguatkan kritik dihitung
terpisah dan tidak masuk penyebut "balasan pendukung".
Kappa dihitung dari label sebelum adjudikasi.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import random
import statistics
from pathlib import Path

SEED = 2026
N_BOOTSTRAP = 2000
KATEGORI = ["serangan_balik", "pembelaan", "pengalihan_topik", "lainnya", "menguatkan_kritik"]
PENDUKUNG = ["serangan_balik", "pembelaan", "pengalihan_topik", "lainnya"]
JENIS_KRITIK = ["kritik_substantif", "kritik_nonsubstantif"]


def benar(nilai) -> bool:
    return str(nilai).strip().lower() in ("true", "1")


def baca_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---------- ukuran kesepakatan ----------

def persen_sepakat_dan_kappa(pasangan: list[tuple]) -> tuple[float, float]:
    n = len(pasangan)
    po = sum(a == b for a, b in pasangan) / n
    ca = collections.Counter(a for a, _ in pasangan)
    cb = collections.Counter(b for _, b in pasangan)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n**2
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    return po, kappa


def ac1(pasangan: list[tuple]) -> float:
    n = len(pasangan)
    po = sum(a == b for a, b in pasangan) / n
    kategori = {a for a, _ in pasangan} | {b for _, b in pasangan}
    pi = {k: (sum(a == k for a, _ in pasangan) + sum(b == k for _, b in pasangan)) / (2 * n) for k in kategori}
    pe = sum(pi[k] * (1 - pi[k]) for k in kategori) / (len(kategori) - 1)
    return (po - pe) / (1 - pe)


def ik_bootstrap(pasangan: list[tuple], seed: int = SEED, n_boot: int = N_BOOTSTRAP) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(pasangan)
    nilai = []
    for _ in range(n_boot):
        sampel = [pasangan[rng.randrange(n)] for _ in range(n)]
        k = persen_sepakat_dan_kappa(sampel)[1]
        if k == k:  # bukan NaN
            nilai.append(k)
    nilai.sort()
    return nilai[int(0.025 * len(nilai))], nilai[int(0.975 * len(nilai))]


# ---------- penyusunan data ----------

def muat_data(args):
    dataset = baca_csv(Path(args.dataset))
    relasi = {r["item_id"]: r["langsung_ke_induk"] for r in baca_csv(Path(args.relasi))}
    emas = {r["id_komentar"]: r for r in baca_csv(Path(args.label_emas))}
    clara = {r["id_balasan"]: r for r in baca_csv(Path(args.label_clara))}
    azzahra = {r["id_balasan"]: r for r in baca_csv(Path(args.label_azzahra))}
    komentar = {r["item_id"]: r for r in dataset if r["item_type"] == "comment"}
    balasan = {r["item_id"]: r for r in dataset if r["item_type"] == "reply"}
    return komentar, balasan, relasi, emas, clara, azzahra


def induk_kritis(emas: dict) -> dict:
    return {i: r for i, r in emas.items() if r["relevansi"] == "relevan" and r["sikap"].startswith("kritik")}


def himpunan_analisis(komentar, balasan, relasi, emas, clara):
    """Balasan berlabel yang langsung ke induk kritis, eligible, bukan penulis induk."""
    induk = induk_kritis(emas)
    hasil = []
    for rid, label in clara.items():
        r = balasan.get(rid)
        if r is None or r["parent_id"] not in induk:
            continue
        k = komentar[r["parent_id"]]
        if relasi.get(rid) != "ya" or not benar(r["eligible"]) or r["author_hash"] == k["author_hash"]:
            continue
        hasil.append({
            "parent": r["parent_id"],
            "jenis": induk[r["parent_id"]]["sikap"],
            "kategori": label["kategori_final"],
            "parasosial": label["parasosial_final"],
            "penanda": label["penanda_final"],
        })
    return hasil


# ---------- tabel keluaran ----------

def tulis_csv(path: Path, header: list[str], baris: list[list]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(baris)


def tabel_struktur(komentar, balasan, emas, clara, out: Path):
    eligible = {i: k for i, k in komentar.items() if benar(k["eligible"])}
    jumlah = collections.Counter(r["parent_id"] for r in balasan.values()
                                 if benar(r["eligible"]) and r["parent_id"] in eligible)
    v = sorted(jumlah.values())
    n, w = len(eligible), len(jumlah)
    kelas = collections.Counter("1" if x == 1 else "2-5" if x <= 5 else "6-10" if x <= 10 else ">10" for x in v)
    baris = [["komentar_eligible", n], ["komentar_berbalasan_eligible", w], ["persen_berbalasan", round(100 * w / n, 1)],
             ["median_balasan_per_komentar", statistics.median(v)], ["maks_balasan_per_komentar", max(v)]]
    baris += [[f"komentar_dengan_{k}_balasan", kelas[k]] for k in ["1", "2-5", "6-10", ">10"]]
    induk = induk_kritis(emas)
    for jenis in JENIS_KRITIK:
        ids = [i for i, r in induk.items() if r["sikap"] == jenis]
        nol = sum(1 for i in ids if komentar[i]["reply_count"] in ("", "0"))
        baris += [[f"induk_{jenis}", len(ids)], [f"induk_{jenis}_tanpa_balasan", nol]]
    tulis_csv(out / "rq3_01_struktur_utas.csv", ["ukuran", "nilai"], baris)


def tabel_kategori(analisis, out: Path):
    n = len(analisis)
    pendukung = [x for x in analisis if x["kategori"] in PENDUKUNG]
    utas = collections.defaultdict(list)
    for x in pendukung:
        utas[x["parent"]].append(x["kategori"])
    baris = []
    for k in PENDUKUNG:
        c = sum(1 for x in pendukung if x["kategori"] == k)
        rata = statistics.mean(v.count(k) / len(v) for v in utas.values())
        baris.append([k, c, round(100 * c / len(pendukung), 1), round(100 * c / n, 1), round(100 * rata, 1)])
    baris.append(["balasan_pendukung", len(pendukung), 100.0, round(100 * len(pendukung) / n, 1), ""])
    m = sum(1 for x in analisis if x["kategori"] == "menguatkan_kritik")
    baris.append(["menguatkan_kritik", m, "", round(100 * m / n, 1), ""])
    baris.append(["seluruh_balasan_langsung", n, "", 100.0, ""])
    tulis_csv(out / "rq3_02_kategori.csv",
              ["kategori", "balasan", "persen_dari_pendukung", "persen_dari_seluruh", "rata_rata_per_utas"], baris)
    return len(pendukung), len(utas), sum(1 for v in utas.values() if len(v) >= 2)


def tabel_jenis(analisis, komentar, emas, out: Path):
    induk = induk_kritis(emas)
    baris, total = [], collections.Counter()
    for jenis in JENIS_KRITIK + ["total"]:
        sub = analisis if jenis == "total" else [x for x in analisis if x["jenis"] == jenis]
        ids = list(induk) if jenis == "total" else [i for i, r in induk.items() if r["sikap"] == jenis]
        nol = sum(1 for i in ids if komentar[i]["reply_count"] in ("", "0"))
        hit = collections.Counter(x["kategori"] for x in sub)
        baris.append([jenis, len(ids), nol, len({x["parent"] for x in sub}), len(sub)] + [hit[k] for k in KATEGORI])
    tulis_csv(out / "rq3_03_jenis_kritik.csv",
              ["jenis_induk", "induk", "tanpa_balasan", "utas_dianalisis", "balasan"] + KATEGORI, baris)


def tabel_parasosial(analisis, out: Path):
    pendukung = [x for x in analisis if x["kategori"] in PENDUKUNG]
    ya = [x for x in pendukung if x["parasosial"] == "ya"]
    hit = collections.Counter(x["penanda"] for x in ya)
    baris = [["balasan_pendukung", len(pendukung)], ["parasosial_ya", len(ya)]] + [[f"penanda_{k}", v] for k, v in sorted(hit.items())]
    tulis_csv(out / "rq3_04_parasosial.csv", ["ukuran", "nilai"], baris)


def tabel_reliabilitas(clara, azzahra, out: Path):
    ids = [i for i in azzahra if i in clara]
    pasangan = [(clara[i]["kategori_pra"], azzahra[i]["kategori"]) for i in ids]
    po, k = persen_sepakat_dan_kappa(pasangan)
    lo, hi = ik_bootstrap(pasangan)
    biner = [(("K" if a == "menguatkan_kritik" else "S"), ("K" if b == "menguatkan_kritik" else "S")) for a, b in pasangan]
    po_b, k_b = persen_sepakat_dan_kappa(biner)
    sup = [(a, b) for a, b in pasangan if a != "menguatkan_kritik" and b != "menguatkan_kritik"]
    pp = [(clara[i]["parasosial_pra"], azzahra[i]["parasosial"]) for i in ids]
    po_p, k_p = persen_sepakat_dan_kappa(pp)
    baris = [
        ["kategori_6_label", len(pasangan), round(100 * po, 1), round(k, 3), round(lo, 2), round(hi, 2), round(ac1(pasangan), 3)],
        ["pendukung_vs_menguatkan_kritik", len(biner), round(100 * po_b, 1), round(k_b, 3), "", "", round(ac1(biner), 3)],
        ["kategori_pada_balasan_pendukung", len(sup), round(100 * sum(a == b for a, b in sup) / len(sup), 1), round(persen_sepakat_dan_kappa(sup)[1], 3), "", "", round(ac1(sup), 3)],
        ["parasosial", len(pp), round(100 * po_p, 1), round(k_p, 3), "", "", round(ac1(pp), 3)],
    ]
    tulis_csv(out / "rq3_05_reliabilitas.csv", ["ukuran", "n", "persen_sepakat", "kappa", "ik95_bawah", "ik95_atas", "ac1"], baris)
    kat = ["pembelaan", "serangan_balik", "pengalihan_topik", "menguatkan_kritik", "lainnya"]
    matriks = [[a] + [sum(1 for x, y in pasangan if x == a and y == b) for b in kat] for a in kat]
    tulis_csv(out / "rq3_06_matriks_kategori.csv", ["pelabel_utama_baris__pelabel_kedua_kolom"] + kat, matriks)
    return len(pasangan), po, k, (lo, hi)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset", default="data/processed/dataset_v06.csv")
    p.add_argument("--relasi", default="data/processed/relasi_balasan.csv")
    p.add_argument("--label-emas", default="data/processed/anotasi_tk3_v2/label_emas.csv")
    p.add_argument("--label-clara", default="data/processed/anotasi_rq3/label_rq3_clara.csv")
    p.add_argument("--label-azzahra", default="data/processed/anotasi_rq3/label_rq3_azzahra.csv")
    p.add_argument("--out", default="outputs/tables")
    args = p.parse_args(argv)
    out = Path(args.out)

    komentar, balasan, relasi, emas, clara, azzahra = muat_data(args)
    analisis = himpunan_analisis(komentar, balasan, relasi, emas, clara)

    tabel_struktur(komentar, balasan, emas, clara, out)
    n_pendukung, utas_pendukung, utas_ge2 = tabel_kategori(analisis, out)
    tabel_jenis(analisis, komentar, emas, out)
    tabel_parasosial(analisis, out)
    n_overlap, po, kappa, ik = tabel_reliabilitas(clara, azzahra, out)

    ringkasan = {
        "dataset": Path(args.dataset).name,
        "balasan_analisis": len(analisis),
        "utas_analisis": len({x["parent"] for x in analisis}),
        "balasan_pendukung": n_pendukung,
        "utas_dengan_balasan_pendukung": utas_pendukung,
        "utas_dengan_minimal_dua_balasan_pendukung": utas_ge2,
        "overlap_kappa_n": n_overlap,
        "kappa_kategori": round(kappa, 3),
        "persen_sepakat_kategori": round(100 * po, 1),
        "ik95_kappa": [round(ik[0], 2), round(ik[1], 2)],
        "seed": SEED,
        "n_bootstrap": N_BOOTSTRAP,
    }
    (out / "rq3_ringkasan.json").write_text(json.dumps(ringkasan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(ringkasan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

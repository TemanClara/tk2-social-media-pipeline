# Laporan dataset_v06

Dibuat 2026-12-01T08:29:54.465501+00:00 oleh `src/process.py` (commit 89676c1). Periode 2024-10-01 s/d 2026-09-30 (UTC). Semua waktu di laporan ini dalam UTC.

## 1. Run yang dipakai

| run_id | platform | status | mask_mentions | written (manifest) | dibaca |
|---|---|---|---|---|---|
| tiktok_20261025_144837 | tiktok | completed | True | 10440 | 10440 |
| tiktok_20261025_150459 | tiktok | completed | True | 5387 | 5387 |
| tiktok_20261025_155253 | tiktok | interrupted | True | 2460 | 2460 |
| tiktok_20261025_190404 | tiktok | completed | True | 3363 | 3363 |
| tiktok_20261201_152835 | tiktok | completed | True | 85 | 85 |

**Peringatan:**

- tiktok_20261025_155253: status run `interrupted`.

## 2. Alur jumlah data

`eligible` = lolos semua kriteria eksklusi. Target dari `volume_target` di `keywords.yaml`.

| platform | masuk | dibuang (tanpa ID) | duplikat | dataset | eligible | target |
|---|---|---|---|---|---|---|
| tiktok | 21735 | 0 | 0 | 21735 | 18849 | 1000 |
| **total** | 21735 | 0 | 0 | 21735 | 18849 |  |

## 3. Kriteria eksklusi dan flag

Satu record bisa terkena lebih dari satu flag, jadi kolom tidak dijumlahkan.

| flag | arti | jenis | tiktok |
|---|---|---|---|
| `flag_text_missing` | Teks kosong | eksklusi | 389 |
| `flag_non_indonesian` | Bukan bahasa Indonesia | eksklusi | 242 |
| `flag_mention_only` | Hanya menandai pengguna lain | eksklusi | 393 |
| `flag_repeated_by_author` | Komentar ganda dari akun yang sama | eksklusi | 119 |
| `flag_out_of_period` | Di luar periode | eksklusi | 1836 |
| `flag_created_at_invalid` | Waktu tidak terbaca | eksklusi | 0 |
| `flag_author_not_hashed` | author_hash bukan hash (privasi) | eksklusi | 0 |
| `flag_item_type_invalid` | item_type tidak dikenal | eksklusi | 0 |
| `flag_parent_missing` | comment/reply/quote tanpa parent_id | info | 0 |
| `flag_conversation_missing` | Record X tanpa conversation_id (RQ3) | info | 0 |
| `flag_negative_count` | Angka engagement negatif (dikosongkan) | info | 0 |

## 4. Jenis item

Angka: dataset (eligible).

| item_type | tiktok |
|---|---|
| post | 153 (147) |
| comment | 10702 (9350) |
| reply | 10880 (9352) |
| quote |  |

## 5. Sebaran waktu record eligible (per bulan, UTC)

| bulan | tiktok |
|---|---|
| 2024-10 | 204 |
| 2024-11 | 51 |
| 2024-12 | 24 |
| 2025-01 | 3 |
| 2025-02 | 160 |
| 2025-03 | 43 |
| 2025-04 | 119 |
| 2025-05 | 33 |
| 2025-06 | 62 |
| 2025-07 | 4 |
| 2025-08 | 62 |
| 2025-09 | 47 |
| 2025-10 | 169 |
| 2025-11 | 214 |
| 2025-12 | 322 |
| 2026-01 | 856 |
| 2026-02 | 1647 |
| 2026-03 | 1089 |
| 2026-04 | 1003 |
| 2026-05 | 1580 |
| 2026-06 | 4119 |
| 2026-07 | 2124 |
| 2026-08 | 1472 |
| 2026-09 | 3442 |

## 6. Kode bahasa dari platform (seluruh dataset)

Ditandai bukan Indonesia hanya bila kode di luar ['id', 'in', 'jv', 'ms', 'qam', 'qct', 'qht', 'qme', 'qst', 'su', 'tl', 'un', 'und', 'zxx'] dan teks memuat minimal 3 kata.

| kode | tiktok |
|---|---|
| id | 17297 |
| un | 2011 |
| ms | 1277 |
| en | 553 |
| tr | 100 |
| es | 66 |
| tl | 63 |
| zh | 37 |
| it | 31 |
| ja | 28 |
| fr | 27 |
| pt | 27 |
| de | 19 |
| so | 14 |
| hi | 14 |
| az | 11 |
| pl | 11 |
| km | 10 |
| vi | 10 |
| jv | 9 |
| sm | 9 |
| su | 8 |
| sv | 8 |
| mt | 7 |
| hu | 7 |
| cs | 7 |
| ny | 6 |
| uz | 6 |
| nl | 4 |
| bn | 4 |
| sk | 4 |
| ps | 4 |
| da | 3 |
| ha | 3 |
| af | 3 |
| ro | 3 |
| ur | 3 |
| ar | 2 |
| yo | 2 |
| ig | 2 |
| cy | 2 |
| et | 2 |
| co | 2 |
| lt | 2 |
| gl | 2 |
| sl | 1 |
| sw | 1 |
| no | 1 |
| ko | 1 |
| my | 1 |
| lv | 1 |
| sh | 1 |
| ku | 1 |
| mi | 1 |
| eo | 1 |
| xh | 1 |
| sq | 1 |
| mg | 1 |
| fy | 1 |
| th | 1 |

## 7. Kelengkapan kolom (persen kosong)

Kosong berbeda dengan nol: like_count = 0 dihitung terisi.

| kolom | tiktok |
|---|---|
| author_hash | 0% |
| text | 2% |
| created_at | 0% |
| parent_id | 1% |
| conversation_id | 0% |
| like_count | 0% |
| reply_count | 50% |
| share_count | 99% |
| view_count | 99% |
| language | 0% |

## 8. Relasi balasan

Record yang `parent_id`-nya tidak ada di dataset (induk tidak ikut terambil). Penting untuk menelusuri utas di RQ3.

| platform | punya parent_id | induk tidak ada di dataset |
|---|---|---|
| tiktok | 21582 | 0 |

## 9. Konsentrasi komentar per video

Komentar (comment/reply) yang eligible dikelompokkan per `conversation_id` (video). Konsentrasi tinggi berarti sampel didominasi beberapa video; penting untuk membaca bias sampling dan memilih sampel anotasi.

| platform | video berkomentar | komentar eligible | median/video | terbanyak | porsi 5 video teratas | porsi 10% video teratas |
|---|---|---|---|---|---|---|
| tiktok | 148 | 18702 | 86 | 853 | 16% | 38% |

## 10. Contoh baris eligible

Teks disamarkan seperti `data/sample/` (@mention diganti, dipotong 80 karakter).

| platform | item_type | text | created_at | like_count | hashtags |
|---|---|---|---|---|---|
| tiktok | post | #mayorteddyindrawijaya #mayorteddy #teddysky89 #teddy #fyp #tiktok #trending #xy… | 2024-10-13 | 565600 | mayorteddyindrawijaya mayorteddy teddysky89 teddy fyp tiktok trending xyzbca viral |
| tiktok | comment | keren banget bpk mayor tedy tetep semangat terus ya manis senyumnya ganteng lg | 2024-10-13 | 13 |  |
| tiktok | comment | kerenn pak ,.met mlm | 2024-10-13 | 16 |  |

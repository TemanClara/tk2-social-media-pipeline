# Pipeline Pengumpulan Data Analitika Media Sosial (TK-2)

Pengumpulan data percakapan publik mengenai **Teddy Indra Wijaya** di TikTok,
sebagai tindak lanjut proposal TK-1 "Analisis Hubungan Parasosial dan Fan
Culture terhadap Figur Pemerintahan Non-Elektoral di Media Sosial".

Dataset akhir hanya berasal dari **TikTok** (alasannya
di [`docs/decisions.md`](docs/decisions.md#6-fokus-satu-platform-tiktok)).
Scraper X dan Instagram tetap ada di repo dan sudah diuji, tetapi tidak dipakai
untuk dataset akhir.

## Pertanyaan penelitian dan datanya

| RQ | Pertanyaan ringkas | Data TikTok yang diambil |
|---|---|---|
| RQ1 | Praktik *fan culture* apa yang muncul dan bagaimana persebarannya menurut empat elemen *politicised fandom* | Video per kata kunci dan hashtag beserta caption, hashtag, metadata, dan komentar |
| RQ2 | Bagaimana distribusi sentimen komentar, terbagi antara ekspresi bercorak *fan culture* dan wacana kritis | Komentar pada video yang sama |
| RQ3 | Bagaimana pengguna yang mengekspresikan dukungan merespons komentar kritis dalam utas balasan | Balasan komentar (`item_type = reply`, `parent_id` = ID komentar) |

Cara akses: library open-source omkarcloud tanpa login (tidak resmi), karena
TikTok Research API tidak tersedia untuk Indonesia. Alasan pemilihannya ada di
[`docs/decisions.md`](docs/decisions.md).

## Struktur folder

```
config/keywords.yaml     parameter pengumpulan: kata kunci, hashtag, akun, periode, peristiwa
src/common/              modul bersama: konfigurasi, HTTP, penyimpanan, manifest, hash
src/scrapers/            satu berkas per platform, plus _common.py (opsi run, rentang
                         waktu) dan _vendor.py (pemuat library third_party)
src/run_scrape.py        perintah untuk menjalankan scraping
src/summarize_runs.py    rekap jumlah data seluruh run
src/make_sample.py       cuplikan teranonimisasi untuk data/sample/ dan docs/evidence/
src/process.py           gabung run penuh jadi dataset analisis + laporan
src/anotasi_tk3.py       anotasi TK-3: workbook, kappa, lembar adjudikasi, label emas
src/anotasi_reliabilitas.py  tabel reliabilitas anotasi (IK 95%, AC1, matriks silang)
tests/                   tes unit, tanpa jaringan dan tanpa biaya
third_party/             salinan library omkarcloud untuk TikTok dan Instagram (MIT)
data/raw/                respons asli dari platform (tidak di-commit)
data/interim/            record ternormalisasi + manifest tiap run (tidak di-commit)
data/processed/          dataset siap analisis (tidak di-commit)
data/sample/             contoh kecil teranonimisasi sebagai bukti
docs/scrapers.md         cara kerja tiap scraper, semua opsi, hasil uji coba
docs/decisions.md        keputusan API vs scraping, ketentuan layanan, fokus TikTok
docs/evidence/           tangkapan layar dan cuplikan bukti scraping
logs/                    log tiap run (tidak di-commit)
```

Penjelasan tiga lapis data dan kamus kolomnya ada di [`data/README.md`](data/README.md).

## Instalasi

Butuh Python 3.10 atau lebih baru (diuji dengan Python 3.13).

```bash
git clone https://github.com/TemanClara/tk2-social-media-pipeline.git
cd tk2-social-media-pipeline
make setup
```

`make setup` membuat virtualenv di `.venv`, memasang dependensi dari
`pyproject.toml` beserta tambahan `scrapers` (`curl_cffi` dan `marshmallow`,
dibutuhkan scraper TikTok dan Instagram), dan menyalin `.env.example` menjadi
`.env` bila belum ada. Jalankan `make` tanpa argumen untuk melihat seluruh
perintah yang tersedia.

Tanpa `make`, langkahnya setara dengan:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[scrapers,analysis]"
cp .env.example .env
```

### Mengunci versi

Daftar dependensi ada di `pyproject.toml` dengan versi dipatok pada rentang
minor yang sama. `make lock` menulis versi persis yang sedang terpasang ke
`requirements.lock.txt`. Berkas ini berisi versi yang dipakai saat membuat
dataset akhir; untuk lingkungan yang identik, pasang dengan
`pip install -r requirements.lock.txt`.

## Konfigurasi

1. Buka `.env` (dibuat oleh `make setup`; tidak ikut ter-*commit*) dan isi:

   | Variabel | Wajib untuk | Isi |
   |---|---|---|
   | `X_BEARER_TOKEN` | X | Bearer Token dari X Developer Console. Terikat ke akun dan saldo pemiliknya, jangan dibagikan |
   | `X_MAX_POSTS_READ` | X | Batas post yang dibaca per run, karena tiap post ditagih. Bawaan 2000 |
   | `PSEUDONYM_SALT` | semua platform | String acak panjang untuk hash username |
   | `REQUEST_DELAY_SECONDS` | semua platform | Jeda antar permintaan. Bawaan 2.0 |
   | `MAX_RETRIES` | X | Jumlah percobaan ulang. Bawaan 4 |

   TikTok dan Instagram diakses tanpa login, jadi tidak butuh kredensial.

   Untuk membuat `PSEUDONYM_SALT`:

   ```bash
   .venv/bin/python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Salt tidak boleh diubah selama pengumpulan data, supaya hash konsisten.
   Bagikan hanya lewat jalur pribadi, kepada anggota tim yang ikut menjalankan
   scraping atau modul yang meng-hash username.

2. Buka `config/keywords.yaml` dan sesuaikan dengan kebutuhan data penelitian:

   | Bagian | Dipakai untuk |
   |---|---|
   | `periode` | Rentang `--window periode` (bawaan) |
   | `peristiwa_pemicu` | Rentang `--window peristiwa`: tanggal tiap peristiwa dan `jendela_hari` |
   | `kata_kunci`, `hashtag` | Sumber pencarian di ketiga platform; di X digabung menjadi satu kueri |
   | `bahasa` | Filter `lang:` pada kueri X |
   | `volume_target` | Target jumlah data (catatan saja, tidak dibaca kode) |

3. Cek kesiapan tanpa mengambil data (ganti `tiktok` dengan `x` atau
   `instagram` untuk scraper lain). Yang diharapkan: baris terakhir
   `Dry-run lolos.`

   ```bash
   .venv/bin/python -m src.run_scrape --platform tiktok --dry-run
   ```

## Menjalankan

```bash
make test             # tes unit, tanpa jaringan dan tanpa biaya
make smoke            # dry-run TikTok: cek konfigurasi tanpa mengambil data
make scrape-x         # jalankan scraping X dengan opsi bawaan
make scrape-tiktok    # jalankan scraping TikTok dengan opsi bawaan
make scrape-instagram # jalankan scraping Instagram dengan opsi bawaan
make stats            # rekap jumlah data seluruh run
make process          # gabung run penuh jadi dataset analisis + laporan
```

Atau langsung, misalnya uji kecil lalu run penuh:

```bash
.venv/bin/python -m src.run_scrape --platform tiktok --limit 20
.venv/bin/python -m src.run_scrape --platform x --window peristiwa
```

Untuk X, uji kecil tetap berbayar; turunkan `X_MAX_POSTS_READ` di `.env` dulu.
Kalau run terputus, jalankan perintah yang sama lagi; item yang sudah
tersimpan dilewati.

Pilihan perintah:

| Argumen | Bawaan | Arti |
|---|---|---|
| `--platform` | (wajib) | `x`, `tiktok`, atau `instagram` |
| `--dry-run` | mati | periksa konfigurasi, kredensial, dan folder tanpa menyentuh jaringan |
| `--limit N` | tanpa batas | berhenti setelah N record tersimpan, berguna saat uji coba |
| `--max-pages N` | 5 | halaman hasil per kata kunci/hashtag/akun (X: per rentang waktu) |
| `--comment-pages N` | 10 | halaman komentar per unggahan (TikTok, Instagram) |
| `--with-accounts` | mati | ikut ambil unggahan dari `akun_target` (TikTok, Instagram) |
| `--window` | `periode` | `periode` (seluruh periode) atau `peristiwa` (jendela per `peristiwa_pemicu`) |
| `--x-sort` | `relevancy` | urutan pencarian X: `relevancy` (paling relevan) atau `recency` (terbaru) |
| `--tiktok-sort` | `likes` | urutan pencarian kata kunci TikTok: `likes` (paling banyak like) atau `relevance` |
| `--tiktok-replies N` | 0 | halaman balasan per komentar TikTok; 0 = balasan tidak diambil |
| `--x-budget` | `rata` | pembagian `X_MAX_POSTS_READ` antar rentang waktu: `rata` (dibagi per rentang) atau `bersama` (dipakai berurutan) |
| `--mask-mentions` | mati | samarkan @username di dalam teks menjadi `@user_<hash>` |
| `--batch-size N` | 500 | jumlah record per berkas keluaran |

Nilai yang dipakai tercatat di `manifest.json` tiap run. Penjelasan cara kerja
tiap scraper, pengaruh tiap opsi, dan hasil uji cobanya ada di
[`docs/scrapers.md`](docs/scrapers.md).

Cuplikan teranonimisasi untuk bukti (`data/sample/` dan `docs/evidence/`):

```bash
.venv/bin/python -m src.make_sample data/interim/<run_id>
```

### Pengumpulan dataset akhir (TikTok)

Dua run, supaya data RQ1–RQ2 pasti lengkap dulu sebelum balasan (RQ3) yang
memakan waktu lama:

| Run | Perintah (opsi) | Untuk | Perkiraan |
|---|---|---|---|
| A | `--max-pages 3 --comment-pages 2 --mask-mentions` | Video dan komentar dari semua kata kunci dan hashtag (RQ1, RQ2) | ±300–550 permintaan, ±20–40 menit |
| B | `--max-pages 1 --comment-pages 1 --tiktok-replies 1 --mask-mentions` | Balasan pada halaman komentar teratas dari video halaman pertama tiap sumber (RQ3) | ±1.000–2.000 permintaan, ±1–2 jam |

Perkiraan kasar dari ±4 detik per permintaan pada run uji 15 Okt
(`docs/evidence/`) dan jumlah video yang masuk periode pada uji 18 Okt;
angka sebenarnya ada di `duration_seconds` manifest.
Video dan komentar yang sudah diambil run A dilewati di run B (dicatat
sebagai `duplicates`), jadi yang baru tertulis hanya balasan. Kedua run
memakai `--window periode` (bawaan) dan `--tiktok-sort likes` (bawaan).

Sebelum run A, hapus `data/raw/_seen_tiktok.txt` dan folder run uji lama di
`data/raw/` serta `data/interim/` bila ada, supaya hash dan dedup dimulai
bersih dengan `PSEUDONYM_SALT` final.

Di Windows (PowerShell), ganti `.venv/bin/python` dengan
`.venv\Scripts\python`, dan jalankan perintah `make` secara langsung, misalnya
`.venv\Scripts\python -m src.process`.

Run boleh dihentikan dengan Ctrl+C. Data yang sudah tertulis tetap tersimpan
dan tetap dipakai `src.process` (status `interrupted` di manifest). Karena
sumber ditelusuri berurutan (kata kunci dulu, lalu hashtag), run yang
dihentikan di tengah membuat sumber terakhir kurang terwakili.

### Dari data mentah ke dataset analisis

Setelah semua run penuh selesai:

```bash
make process
```

Hasilnya di `data/processed/`: `dataset_vNN.parquet` untuk analisis,
`dataset_vNN.csv` untuk dibuka di Excel, `dataset_vNN.metadata.json` berisi
asal-usul data, dan `dataset_vNN.report.md` berisi alur jumlah data, kriteria
eksklusi per platform, sebaran waktu, bahasa, dan kelengkapan kolom. Run uji (yang memakai `--limit`) otomatis
tidak dipakai. Aturan lengkapnya ada di
[`data/README.md`](data/README.md#dataset-processed-make-process).

## Keluaran

```
data/raw/<run_id>/<label>_00001.json.gz   respons asli per halaman, untuk parsing ulang
data/raw/_seen_<platform>.txt             ID yang sudah diambil, lintas run
data/interim/<run_id>/batch_0001.jsonl    record ternormalisasi, satu per baris
data/interim/<run_id>/manifest.json       parameter, statistik, status run
logs/<run_id>.log                         log lengkap run
```

`<run_id>` berbentuk `<platform>_<YYYYMMDD>_<HHMMSS>` (waktu lokal), misalnya
`tiktok_20261019_090000`. `<label>` menunjukkan jenis respons: `x_search`,
`x_replies`, `x_quotes`, `tiktok_videos`, `tiktok_comments`, `tiktok_replies`,
`instagram_posts`, `instagram_details`, atau `instagram_comments`. Berkas di
`data/raw/` memuat username asli, jadi jangan pernah di-commit atau dibagikan.

### Membaca record

Setiap baris `.jsonl` adalah satu record dengan kolom yang sama di ketiga
platform. Contoh bentuknya (nilai dikarang untuk ilustrasi):

```json
{"platform": "tiktok", "item_type": "comment", "item_id": "7600000000000000002",
 "parent_id": "7600000000000000001", "conversation_id": "7600000000000000001",
 "author_hash": "3f9a1c0b7d2e4a68", "text": "keren banget pak",
 "created_at": "2025-03-01T10:15:00Z", "like_count": 12, "reply_count": 0,
 "share_count": null, "view_count": null, "hashtags": [], "language": "id",
 "url": "https://www.tiktok.com/@/video/7600000000000000001?comment_id=7600000000000000002",
 "query": "kata_kunci:Mayor Teddy",
 "_scraped_at": "2026-10-19T02:00:00+00:00", "_run_id": "tiktok_20261019_090000"}
```

Arti lengkap tiap kolom ada di [`data/README.md`](data/README.md). Yang
paling sering keliru dibaca:

- **`comment` dan `reply` berbeda.** `comment` menanggapi unggahan, `reply` di
  TikTok menanggapi komentar. Di X semua tanggapan adalah `reply`, dan
  `quote` adalah post yang mengutip post lain.
- **`parent_id`** menunjuk ke induk langsung; **`conversation_id`** ke
  unggahan paling atas, sehingga satu percakapan bisa dikelompokkan. Di X,
  `quote` memulai percakapan baru.
- **`reply_count`** pada unggahan TikTok/Instagram berarti jumlah komentar;
  pada komentar berarti jumlah balasan.
- **Kolom kosong** (`null`) berarti platform tidak menyediakan data itu,
  bukan error. Contoh: `share_count` Instagram, `language` Instagram.
- **Waktu dalam UTC.** `created_at`, `_scraped_at`, dan kolom `mulai` pada
  `make stats` memakai UTC, bukan WIB (WIB = UTC + 7 jam).
- **`query`** menunjukkan sumber yang memunculkan record. TikTok/Instagram:
  `kata_kunci:...`, `hashtag:...`, atau `akun:...`. X: kata kunci/hashtag yang
  muncul di teks.

### Manifest dan rekap

Setiap run menulis `manifest.json` berisi parameter yang dipakai, salinan
isi `config/keywords.yaml` saat itu, statistik (`counts`), status akhir
(`completed`, `interrupted`, atau `failed`), serta versi Python dan commit
kode. Arti tiap angka di `counts` ada di
[`docs/scrapers.md`](docs/scrapers.md#perilaku-bersama). `make stats` merekap
manifest seluruh run menjadi satu tabel.

## Anotasi manual (TK-3)

Sebanyak 300 komentar TikTok dilabeli manual sebagai label emas, mengikuti
[Codebook Anotasi TK-3 v2.1](https://claude.ai/artifact/Tq4RJKJ8eP2QnfJQSLu1MY).
Empat annotator bekerja dalam dua pasangan: batch A (Azzahra dan Kania) dan
batch B (Clara dan Nafia), masing-masing 150 komentar, ditambah 30 komentar
pilot yang dilabeli keempatnya. Setiap komentar emas dilabeli dua orang.

Workbook disimpan di `data/processed/anotasi_tk3_v2/` dengan nama
`anotasi_<Nama>.xlsx`, bersama `penugasan.csv` (berisi bulan dan bobot strata).
Jalankan dari root repo, berurutan:

```bash
make anotasi-kesepakatan    # kappa per pasangan + adjudikasi_utama.xlsx
make anotasi-reliabilitas   # tabel agregat untuk laporan, ke outputs/tables/
# isi kolom label_final di adjudikasi_utama.xlsx, lalu:
make anotasi-gabung         # label_emas.csv (300 komentar, dengan bulan dan bobot)
```

| Keluaran | Isi | Masuk repo? |
|---|---|---|
| `data/processed/anotasi_tk3_v2/kesepakatan_utama.csv` | Kappa, persen sepakat, prevalensi per pasangan dan kolom | Tidak (salinannya ada di `outputs/tables/`) |
| `data/processed/anotasi_tk3_v2/adjudikasi_utama.xlsx` | Satu baris per komentar x kolom yang berbeda atau ditandai ragu | Tidak, memuat teks komentar |
| `data/processed/anotasi_tk3_v2/label_emas.csv` | Label akhir untuk evaluasi model dan estimasi berbobot | Tidak, memuat teks dan ID komentar |
| `outputs/tables/anot_01_reliabilitas_<fase>.csv` | Kappa Cohen + IK 95% bootstrap, AC1 Gwet, tafsir Landis-Koch, prevalensi per annotator | Ya |
| `outputs/tables/anot_02_matriks_<fase>.csv` | Matriks silang relevansi, sentimen, dan sikap per pasangan | Ya |
| `outputs/tables/anot_03_sensitivitas_<fase>.csv` | Kappa bila kategori sikap atau elemen lapis 2 digabung | Ya |
| `outputs/tables/anot_ringkasan_<fase>.json` | Jumlah komentar beda, baris kaskade, komentar ragu, kode catatan | Ya |
| `docs/anotasi/log_adjudikasi.md` | Siapa yang memutuskan, ringkasan keputusan, klarifikasi aturan | Ya |
| `docs/anotasi/codebook_v2.1.pdf` | Ekspor codebook final | Ya |

Kappa selalu dihitung dari label sebelum adjudikasi. Kolom bersyarat dihitung
hanya pada komentar yang memenuhi syarat menurut kedua annotator (sentimen,
sikap, parasosial, dan ironi: keduanya `relevan`; `penanda_pp`: keduanya
`parasosial = ya`; lapis 2: keduanya `fan_culture`), sehingga `n` berbeda per
kolom. AC1 dilaporkan di samping kappa karena kappa bisa rendah atau tak
terdefinisi pada kolom berprevalensi timpang walaupun persen sepakatnya tinggi.
Bootstrap memakai 2.000 sampel ulang dengan seed 2026.

## Catatan etika

- Hanya mengambil konten dari akun publik; akun privat dilewati.
- TikTok dan Instagram diakses tanpa login lewat library tidak resmi. Di
  TikTok, sesi dibuka lewat halaman `/explore` karena halaman bawaannya
  diblokir anti-bot dari IP Indonesia.
- Username disimpan dalam bentuk hash bergaram, tidak dalam bentuk asli.
  Tautan video tidak memuat username, dan tautan komentar dikosongkan di
  dataset processed. @username di dalam teks disamarkan dengan
  `--mask-mentions`.
- Jeda antar permintaan diatur lewat `REQUEST_DELAY_SECONDS` dan diberi
  variasi acak. Status 429 dari X dihormati dengan menunggu sesuai
  `Retry-After` atau `x-rate-limit-reset`.
- Workbook anotasi, lembar adjudikasi, dan `label_emas.csv` tidak di-commit
  karena memuat teks dan ID komentar. Yang dipublikasikan hanya tabel agregat
  `outputs/tables/anot_*`.
- Data mentah tidak pernah masuk ke repositori publik. Cuplikan di
  `data/sample/` disamarkan lebih jauh (mention diganti, teks dipotong, tautan
  dikosongkan).

Penilaian ketentuan layanan dan robots.txt per platform ada di
[`docs/decisions.md`](docs/decisions.md) bagian 4.

## Penyusun

1. Azzahra Salsabila (2306219934)
2. Clara Aurelia Setiady (2306217304)
3. Kania Almyra Bilqist (2306216996)
4. Nafia Levana Aulia (2306224556)
CSIE604284 Analitika Media Sosial.

## Analisis TK-3 (bagian sentimen)

Bagian ini menjelaskan cara menjalankan ulang analisis TK-3 (studi kasus Teddy Indra Wijaya, dataset TikTok `dataset_v05`).

### Letak data

Data **tidak** ada di repo ini (`data/processed/` di-ignore git). Unduh dari folder Google Drive privat tim ke `data/processed/`:

| File | Letak lokal | Dipakai oleh |
|---|---|---|
| `dataset_v05.parquet` (+ `.metadata.json`) | `data/processed/` | semua notebook |
| `label_emas.csv` | `data/processed/anotasi_tk3_v2/` | 04 (evaluasi) |
| `prediksi_sentimen.csv` | `data/processed/` (dibuat oleh 04) | 03 (silang topik × sentimen) |

Repo hanya memuat kode, figur, dan tabel agregat. Tidak ada teks komentar atau username di folder `outputs/`.

### Struktur

```
notebooks/
  01_validasi_data.ipynb       validasi data (Nafia)
  02_deskriptif.ipynb          descriptive analytics (Nafia)
  03_topik.ipynb               topic modeling (Nafia)
  04_sentimen_evaluasi.ipynb   sentimen & evaluasi model (Kania)
outputs/
  figures/                     figur agregat (PNG)
  tables/                      tabel agregat (CSV) + sent_ringkasan.json
requirements-analysis.txt      dependensi analisis
```

### Urutan menjalankan

Dari akar repo, dengan venv aktif:

```bash
pip install -r requirements-analysis.txt
```

1. `01_validasi_data` → 2. `02_deskriptif` → 3. `04_sentimen_evaluasi` (butuh `label_emas.csv` dan tabel bulanan dari 02; menghasilkan `prediksi_sentimen.csv`) → 4. `03_topik` (memakai `prediksi_sentimen.csv` untuk silang topik × sentimen).

Setiap notebook dijalankan dengan *Kernel → Restart & Run All*. Dataset versi lain dipilih lewat variabel lingkungan `DATASET_PATH`. Notebook 04 juga bisa dijalankan di Google Colab: isi `DATA_DIR` di sel CONFIG, lalu salin isi `repo_outputs/` ke `outputs/`.

### Parameter penting (notebook 04)

| Parameter | Nilai | Arti |
|---|---|---|
| Unit analisis | `item_type == comment`, `eligible == True` | Balasan dipakai untuk RQ3, bukan sentimen |
| `MODELS` | `w11wo/indonesian-roberta-base-sentiment-classifier`, `Aardiiiiy/indobertweet-base-Indonesian-sentiment-analysis` | Dua kandidat pretrained, tanpa fine-tuning |
| Baseline | Leksikon InSet (Koto & Rahmaningtyas, 2017) | Jumlah bobot kata; >0 positif, <0 negatif |
| Kriteria pemilihan | macro-F1 terhadap label emas | CI 95% dari `N_BOOTSTRAP = 1000` |
| `MAX_LEN` | 128 | Panjang token maksimum per komentar |
| `SHORT_MAX_TOKENS` | 5 | Batas "komentar pendek" di analisis kesalahan |
| Bulan berdata sedikit | kolom `n_kecil` di `outputs/tables/desk_02a_bulanan.csv` (notebook 02) | Definisi sama dengan Bagian 4.1; cadangan `MIN_N_PER_MONTH = 30` komentar bila tabel itu belum ada |
| `PERIODS` | Okt 2024–Sep 2025, Okt 2025–Apr 2026, Mei–Sep 2026 | Periode ringkasan tren, tanpa bulan berdata sedikit |
| `SEED` | 42 | Seed acak (bootstrap) |
| `FORCE_RERUN` | `False` | `False` memakai prediksi tersimpan, sehingga Run All cepat dan hasilnya sama |

Revisi model (commit Hugging Face) dan versi library yang dipakai tercatat otomatis di `outputs/tables/sent_ringkasan.json`.

### Keluaran notebook 04

| File | Isi |
|---|---|
| `tables/sent_01_evaluasi_ringkas.csv` | macro-F1 (+CI 95%) dan akurasi per kandidat |
| `tables/sent_02_evaluasi_per_kelas.csv` | precision, recall, F1 per kelas |
| `tables/sent_03_analisis_kesalahan.csv` | kinerja model terpilih per subkelompok (ironi, komentar pendek, campur kode, sikap) |
| `tables/sent_04_pasangan_kesalahan.csv` | pasangan label emas → prediksi yang paling sering salah |
| `tables/sent_05_distribusi_keseluruhan.csv` | distribusi sentimen seluruh komentar eligible |
| `tables/sent_06_per_bulan.csv` | distribusi per bulan + jumlah komentar |
| `tables/sent_07_pembanding_label_emas.csv` | distribusi label emas berbobot vs prediksi model |
| `tables/sent_08_per_sikap.csv` | sentimen menurut sikap (label emas berbobot) |
| `tables/sent_09_per_periode.csv` | proporsi sentimen per periode (angka tren di Hasil 4.3) |
| `figures/sent_gambar1_confusion_matrix.png` | confusion matrix ketiga kandidat |
| `figures/sent_gambar2_per_bulan.png` | proporsi sentimen per bulan |
| `figures/sent_gambar3_per_sikap.png` | sentimen menurut sikap |

Model Hugging Face diunduh pada 2 Desember 2026.
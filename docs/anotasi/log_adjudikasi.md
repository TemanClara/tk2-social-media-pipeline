# Log adjudikasi anotasi TK-3 (putaran utama)

Tanggal: 30 November 2026 · Codebook: v2.1 (dikunci 29 November 2026)

Dokumen ini mencatat cara ketidaksepakatan putaran utama diputuskan dan
klarifikasi aturan yang muncul selama adjudikasi. Tidak memuat teks komentar.
Contoh di bawah bersifat ilustratif, bukan kutipan komentar asli.

## Siapa yang memutuskan

Codebook menetapkan adjudikasi oleh pasangan annotator, dan anggota pasangan
lain memutuskan bila tetap berbeda. Karena keterbatasan waktu, koordinator
(Nafia) meminta **Claude (asisten AI) mengisi `label_final`** untuk seluruh
baris, mengikuti codebook v2.1. Konsekuensinya:

- Angka kappa di `outputs/tables/anot_01_reliabilitas_utama.csv` tetap murni
  kesepakatan antarmanusia, karena dihitung sebelum adjudikasi.
- Label emas pada komentar yang diperdebatkan diputuskan dengan bantuan AI.
  Hal ini wajib dinyatakan di bagian Metode dan pernyataan penggunaan AI pada
  laporan, serta dicatat sebagai keterbatasan.
- Setiap baris di `adjudikasi_utama.xlsx` memuat `dasar_keputusan` (berawalan
  `[Claude]`) dan `keyakinan` (tinggi/sedang/rendah). Baris berkeyakinan rendah
  sebaiknya ditinjau annotator, dimulai dari kolom sentimen yang dipakai untuk
  evaluasi model.

## Ringkasan

| Ukuran | Batch A | Batch B | Total |
|---|---|---|---|
| Komentar di lembar adjudikasi | 92 | 107 | 199 |
| Baris "beda" | 256 | 237 | 493 |
| · mengikuti annotator pertama (Azzahra / Clara) | 134 | 131 | 265 |
| · mengikuti annotator kedua (Kania / Nafia) | 106 | 99 | 205 |
| · label di luar pilihan kedua annotator | 16 | 7 | 23 |
| Baris "ragu" yang labelnya diubah | | | 17 dari 374 |
| Baris "turunan" (kolom sepakat yang berubah karena kolom lain) | | | 3 |

Keyakinan per komentar: 10 tinggi, 90 sedang, 99 rendah.

Hasil `gabung`: 300 komentar, 240 relevan. Sebaran tanpa bobot pada komentar
relevan: sikap lainnya 97, fan_culture 78, kritik_nonsubstantif 40,
kritik_substantif 25; sentimen positif 109, negatif 84, netral 47.

## Klarifikasi aturan

Aturan berikut tidak mengubah definisi codebook. Aturan ini memperjelas batas
yang paling sering diperdebatkan dan diterapkan seragam pada semua baris yang
diadjudikasi. Label yang sudah disepakati kedua annotator tidak diubah, kecuali
baris yang ditandai ragu.

1. **el_afeksi.** Ya hanya bila ada kata atau ungkapan emosi eksplisit (kangen,
   sayang, bangga, gemas, "nggak kuat", "senyum-senyum") atau emoji afektif
   (🥰, 😍, ❤️). Kata pujian seperti ganteng, keren, atau gagah, meski diberi
   penguat ("banget"), tetap penilaian = tidak. Ini mengikuti catatan codebook
   bahwa batas afeksi sengaja dipertegas.
2. **Sapaan vs orang ketiga.** Seruan, semangat, atau doa yang diikuti nama
   atau sebutan figur ("mantap, Pak X", "semangat, Mayor") = sapaan. Predikat
   deskriptif yang diikuti nama ("ganteng banget Pak X") dibaca kalimat orang
   ketiga = bukan sapaan. "Bapak" yang dipakai sebagai kata ganti orang kedua =
   sapaan.
3. **Panggilan afektif.** Sebutan akrab di luar jabatan dan "Pak" (mis. bang,
   mas, sapaan nama pendek, sayang, cinta) = panggilan_afektif. Julukan ejekan
   bukan panggilan_afektif.
4. **Dukungan eksplisit.** Semangat atau doa yang jelas ditujukan kepada figur
   = dukungan eksplisit = fan_culture. Salam saja, atau "semangat" tanpa
   sasaran, = lainnya (aturan v2.1).
5. **Julukan feminin untuk figur** (bunda, buna, ibu negara, srikandi, dan
   sejenisnya) = plesetan nama = kritik_nonsubstantif, sentimen negatif. Bila
   julukan disertai pujian dan tawa atau emoji datar, dibaca pujian palsu:
   ironi = ya. **Keputusan ini paling berpengaruh pada proporsi fan_culture vs
   kritik dan perlu dikonfirmasi kelompok.**
6. **Komentar emoji saja.** Sentimen dibaca harfiah (tawa senang = positif).
   Sikap = lainnya, karena arah terhadap figur tidak bisa dipastikan dari emoji
   saja.
7. **Relevansi.**
   - Relevan: komentar tentang anak atau pasangan figur di video, tanggapan
     atas pernyataan figur di video, dan pertanyaan tentang sumber video,
     judul cerita turunan, atau izin repost (ditambah #produksi).
   - Relevan dan fan_culture dengan el_kontestasi: serangan kepada pengkritik
     figur pada video tentang kritik itu.
   - Tidak relevan: komentar tentang tokoh lain tanpa perbandingan eksplisit
     dengan figur, dan ucapan hari raya umum.
8. **Ironi.** Pertanyaan retoris, ejekan langsung, dan candaan bukan ironi.
   Bila kedua annotator sepakat sebuah komentar sarkastis, sentimen dan sikap
   mengikuti maksud yang mengejek (aturan codebook).
9. **klaim_kedekatan.** Relasi romantis yang dibayangkan dalam orang pertama
   ("kalau aku jadi istrinya") dan sebutan relasi dengan kata milik ("-ku",
   "my ...") = klaim_kedekatan.
10. **Sasaran kritik.** Kenaikan pangkat, penggunaan jabatan, biaya perjalanan
    dinas, tindakan dalam rapat, dan pernyataan pers = peran publik =
    kritik_substantif. Sopan santun dan sifat pribadi = kritik_nonsubstantif.
11. **Nada terhadap pengkritik.** Membela figur sambil mengejek atau mengecam
    pihak lain = sentimen negatif (codebook: negatif termasuk terhadap
    pengkritik figur).

## Yang perlu dilakukan kelompok

- Tinjau komentar berkeyakinan rendah (filter kolom `keyakinan`), terutama
  baris sentimen.
- Putuskan apakah aturan 5 (julukan feminin) diterima. Bila ditolak, ubah
  `label_final` pada baris terkait lalu jalankan ulang `gabung`.
- Cantumkan adjudikasi berbantuan AI di Metode, pernyataan penggunaan AI, dan
  Keterbatasan laporan.

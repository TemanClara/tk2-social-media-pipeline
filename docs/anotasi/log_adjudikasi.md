# Log adjudikasi anotasi TK-3 (putaran utama)

Tanggal: 30 November 2026 · Codebook: v2.1 (dikunci 29 November 2026)

Catatan cara ketidaksepakatan putaran utama diputuskan, beserta klarifikasi
aturan yang muncul selama adjudikasi. Tidak ada teks komentar asli di sini;
contoh di bawah hanya ilustrasi.

## Siapa yang memutuskan

Menurut codebook, adjudikasi dilakukan oleh pasangan anotator, dan anggota
pasangan lain memutuskan bila tetap berbeda. Karena waktunya tidak cukup,
`label_final` untuk seluruh baris diisi dengan bantuan Claude (Anthropic)
mengikuti codebook v2.1, atas permintaan koordinator anotasi (Nafia).
Akibatnya:

- Angka kappa di `outputs/tables/anot_01_reliabilitas_utama.csv` tetap murni
  kesepakatan antarmanusia, karena dihitung sebelum adjudikasi.
- Label emas pada komentar yang diperdebatkan diputuskan dengan bantuan AI.
  Ini disebut di bagian Metode, pernyataan penggunaan AI, dan keterbatasan
  laporan.
- Setiap baris di `adjudikasi_utama.xlsx` memuat `dasar_keputusan` (berawalan
  `[Claude]`) dan `keyakinan` (tinggi/sedang/rendah).

## Ringkasan

| Ukuran | Batch A | Batch B | Total |
|---|---|---|---|
| Komentar di lembar adjudikasi | 92 | 107 | 199 |
| Baris "beda" | 256 | 237 | 493 |
| · mengikuti anotator pertama (Azzahra / Clara) | 134 | 131 | 265 |
| · mengikuti anotator kedua (Kania / Nafia) | 106 | 99 | 205 |
| · label di luar pilihan kedua anotator | 16 | 7 | 23 |
| Baris "ragu" yang labelnya diubah | | | 17 dari 374 |
| Baris "turunan" (kolom sepakat yang berubah karena kolom lain) | | | 3 |

Keyakinan per komentar: 10 tinggi, 90 sedang, 99 rendah.

Hasil `gabung`: 300 komentar, 240 relevan. Sebaran tanpa bobot pada komentar
relevan: sikap lainnya 97, fan_culture 78, kritik_nonsubstantif 40,
kritik_substantif 25; sentimen positif 109, negatif 84, netral 47.

## Klarifikasi aturan

Aturan berikut tidak mengubah definisi di codebook, hanya memperjelas batas
yang paling sering diperdebatkan. Semua baris yang diadjudikasi memakai aturan
yang sama. Label yang sudah disepakati kedua anotator tidak diubah, kecuali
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
   ironi = ya. Aturan ini paling berpengaruh pada proporsi fan_culture dan
   kritik, dan sudah disetujui kelompok pada 1 Desember 2026.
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
   Bila kedua anotator sepakat sebuah komentar sarkastis, sentimen dan sikap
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

## Status

- Aturan 5 disetujui kelompok pada 1 Desember 2026, jadi `label_final` tidak
  berubah dan `label_emas.csv` sudah final.

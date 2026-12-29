# Mengisi profil

Profil terdiri dari dua file. Keduanya dibuat oleh `python skrip/mulai.py` dan tidak ikut ter-upload ke GitHub.

| File | Dibaca oleh | Isi |
|---|---|---|
| `profil.json` | skrip Python | angka dan daftar kata: kata kunci, wilayah, saringan, gaji, ambang skor |
| `PROFIL-CV.md` | Claude | ringkasan CV dan preferensi yang perlu penilaian (dipakai untuk nilai fit, lolos, pemberi kerja, dan timing) |

Cara termudah: buka folder ini di Claude Code dan ketik **"buat profil"**. Claude akan meminta CV atau tautan profil terbarumu (tidak wajib), menanyakan sisanya, lalu mengisi kedua file. Kalau CV-mu berubah, taruh yang baru di folder `cv/` atau kirim tautannya, lalu ketik **"perbarui profil dari CV"**.

---

## `profil.json`

### Cara menulis daftar kata
Semua daftar `kata` dicocokkan **per kata utuh** dan tidak peka huruf besar/kecil. Contoh: `"bri"` cocok dengan "PT BRI" tapi tidak dengan "bridge".
Tambahkan `*` di akhir supaya kata dicocokkan sebagai **awalan**: `"statist*"` cocok dengan statistik, statistician, statistical.

### `nama`, `target_mulai`
Nama muncul di judul tab Bursa. `target_mulai` (mis. "Jan 2027") muncul di judul halaman, dan Claude memakainya untuk nilai timing.

### `pencarian`
| Isian | Arti |
|---|---|
| `bidang` | nama bidang, dipakai di laporan dan alasan gugur (mis. "data/riset/M&E", "keuangan", "UI/UX") |
| `kata_kunci` | kata yang dicari di portal; makin banyak, makin lama sisirnya |
| `kata_relevan` | judul lowongan harus memuat salah satu kata ini; kalau tidak, dibuang di saringan awal |
| `peran_dibuang` | judul yang memuat kata ini selalu dibuang (mis. magang, engineer, manajer) |
| `peran_lunak` | judul yang memuat kata ini dibuang **kecuali** juga memuat salah satu `kata_analis` (mis. "Sales Data Analyst" tetap lolos, "Sales Executive" dibuang) |
| `kata_analis` | kata penyelamat untuk `peran_lunak` |
| `lokasi_portal` | kota untuk pencarian Indeed/LinkedIn; kota pertama dipakai untuk LinkedIn |
| `jobstreet_wilayah` | daftar potongan URL wilayah Jobstreet, mis. `in-Jakarta-Raya`, `in-Surabaya`. Untuk kota satelit tambahkan `?distance=10`; tanpa itu Jobstreet memakai radius 50 km yang tumpang tindih dengan kota besar |

### `lokasi`
- `skala_mode`: nilai **mode kerja** (1–5) dari teks lokasi. Dicek dari atas ke bawah, dan kelompok pertama yang cocok dipakai. Taruh WFH/remote paling atas.
  - Sangat suka WFH? Biarkan WFH = 5 dan turunkan nilai onsite. Bobot mode juga bisa dinaikkan di `skor.bobot`.
  - Bukan di Jakarta? Ganti daftar kotanya: kota terdekat dengan rumah dapat nilai tinggi, kota jauh dapat nilai rendah.
- `mode_default`: nilai kalau lokasi tidak cocok dengan kelompok mana pun.
- `di_luar_wilayah`: lowongan di kota ini dibuang di saringan awal, kecuali remote. Kosongkan (`[]`) kalau bersedia pindah ke mana saja.
- `nama_wilayah`: nama wilayahmu untuk laporan (mis. "Jabodetabek", "Bandung Raya").

### `saringan_nilai`
Industri atau pemberi kerja yang **tidak mau kamu masuki sama sekali**. Lowongannya dibuang di saringan awal dan tidak masuk tabel.
Setiap saringan punya `nama`, `aktif` (true/false), dan `kata` (dicocokkan ke nama perusahaan dan judul).
Contoh yang tersedia: riba (bank, asuransi, pembiayaan, sekuritas), rokok, judi/kripto. Tambahkan sendiri sesuai kebutuhan.
Claude juga memakai saringan aktif ini saat membaca JD. Kalau ternyata perusahaannya masuk kategori ini (mis. anak usaha bank), lowongannya digugurkan.

### `gaji`
- `maks_minimal_bursa`: lowongan tampil di Bursa kalau **batas atas** gajinya ≥ angka ini, atau gajinya tidak disebut. Isi `0` untuk mematikan saringan.
- `patokan`: gaji yang kamu harapkan; hanya ditampilkan sebagai teks.
- Gaji **tidak** memengaruhi skor dan **tidak** menggugurkan lowongan dari tabel. Tabel tetap mencatatnya sebagai riset pasar.

### `skor`
| Isian | Bawaan | Arti |
|---|---|---|
| `bobot` | fit 35, lolos 20, mode 20, emp 15, time 10 | jumlahnya harus 100 |
| `ambang_masuk` | 60 | skor minimal untuk "Masuk" di tabel |
| `ambang_bursa` | 70 | skor minimal untuk tampil di Bursa |
| `kuota_mingguan` | 10 | jumlah lowongan di "Lowongan minggu ini" |
| `tenggat_dekat_hari` | 7 | lowongan yang tutup dalam ≤ sekian hari didahulukan |

### `artefak_bursa`
Kosongkan dulu. Kalau kamu ingin Bursa terbit sebagai halaman di claude.ai, Claude akan membuat artefaknya di sisiran pertama dan mengisi `slug` dan `url` di sini. Setelah itu, artefak yang sama terus diperbarui.

---

## `PROFIL-CV.md`
Lihat `PROFIL-CV.contoh.md`. Isinya teks bebas, tapi sebaiknya mencakup:
- pendidikan, pengalaman (lama dan bidang), keahlian dan alat, sertifikat
- portofolio terkuat, yang paling menentukan nilai **fit**
- yang belum dimiliki (mis. belum S2, belum pernah di sektor X), yang menentukan nilai **lolos**
- batas knockout: maksimal tahun pengalaman yang masih realistis, bahasa yang dikuasai
- preferensi pemberi kerja (mis. suka pemerintah/NGO/korporat besar, hindari startup kecil)
- preferensi lain: WFH, lama kontrak, kapan bisa mulai

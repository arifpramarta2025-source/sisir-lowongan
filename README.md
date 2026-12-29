# Sisir Lowongan

**Cari kerja tanpa membuka portal loker satu per satu.** Claude menyisir 9 portal loker dan media sosial, membaca isi iklannya, menilai kecocokannya dengan CV-mu, lalu menyusun daftar yang paling layak kamu lamar minggu ini.

![Contoh halaman Bursa: dua kartu lowongan dengan skor, tenggat, alasan cocok, kekurangan, dan saran lamaran](docs/contoh-bursa.png)

*Contoh tampilan dengan data fiktif.*

## Apa yang kamu dapat

- **Maksimal 10 lowongan pilihan per minggu**, sudah diurutkan mana yang perlu dilamar duluan.
- **Skor 0–100 yang ada alasannya:** kenapa cocok, syarat apa yang belum kamu penuhi, dan apa yang perlu ditonjolkan di CV.
- **Saringan sesuai prinsipmu:** gaji minimal, WFH, kota, dan industri yang kamu hindari, misalnya riba, rokok, atau judi.
- **Catatan pasar kerja di Excel:** semua lowongan yang iklannya sudah dibaca, termasuk yang tidak cocok, lengkap dengan syarat dan gajinya kalau disebut.
- **Pelacak lamaran:** mana yang sudah dikirim dan mana yang sedang berproses.

## Sumber yang disisir

| Jenis | Sumber |
|---|---|
| Portal loker | Jobstreet, LinkedIn, Indeed, Glints, Kalibrr, Dealls, Kitalulus, Himalayas, devjobsindo |
| Riset dan NGO | SMERU, Prospera, J-PAL, Impactpool |
| Media sosial (opsional) | Instagram, Threads, dan postingan LinkedIn, dengan akunmu sendiri |
| Tambahanmu | Akun instansi, portal karier perusahaan, poster, atau tautan yang kamu temukan |

**Bukan orang data? Tetap bisa.** Contoh bawaannya bidang data di Jabodetabek, tapi bidang, kota, dan sumbernya diatur lewat wawancara singkat di awal. Kamu tidak perlu mengubah kode.

> **Kamu yang memutuskan dan melamar.** Alat ini hanya membaca dan menyaring. Ia tidak mengirim lamaran, pesan, atau email, dan tidak menyukai atau mengikuti akun apa pun. CV dan profilmu tidak ikut ter-upload ke GitHub.

## Mulai cepat

Butuh Claude Code dengan akun Claude berbayar dan Python 3.10+.

```
git clone https://github.com/arifpramarta2025-source/sisir-lowongan.git
cd sisir-lowongan
pip install -r requirements.txt
python skrip/mulai.py
```

Buka foldernya di Claude Code, ketik **buat profil**, lalu **sisir lowongan**. Panduan lengkapnya ada di bawah.

---

## Sebelum mulai: yang perlu disiapkan

| Wajib | Untuk apa | Cara |
|---|---|---|
| **Claude Code** dan akun Claude berbayar (Pro/Max/Team) | Claude yang membaca JD, menilai, dan menjalankan alurnya | Aplikasi desktop Claude (tab Code) atau CLI: https://claude.com/claude-code |
| **Python 3.10+** | Menjalankan skrip sisir | https://www.python.org/downloads/ (Windows: centang "Add Python to PATH") |
| **Paket Python** | pandas, openpyxl, python-jobspy | `pip install -r requirements.txt` |
| **curl** | Mengunduh halaman lowongan | Sudah ada di Windows 10+, macOS, dan Linux |

| Opsional, tapi **sangat dianjurkan** | Untuk apa |
|---|---|
| **Ekstensi Claude in Chrome** (https://claude.ai/chrome), lalu **login sendiri** ke LinkedIn, Instagram, dan Threads di Chrome | Banyak lowongan hanya diumumkan lewat postingan media sosial. Dengan ekstensi ini Claude bisa membacanya memakai sesi login-mu. Tanpa ekstensi, sumber tersebut dilewati. Claude tidak pernah meminta password-mu dan hanya membaca: tidak menyukai, mengikuti, atau mengirim pesan. |
| **Node.js** | Menguji halaman Bursa (`skrip/uji_halaman.js`) |
| **Artefak claude.ai** | Supaya Bursa bisa dibuka sebagai halaman web di claude.ai. Tanpa ini, buka `bursa/index.html` langsung di browser. |

Perkiraan waktu: persiapan ±15 menit, satu kali sisir 30–90 menit (sebagian besar Claude bekerja sendiri).

---

## Cara mulai

1. **Clone** repo ini, lalu masuk ke foldernya:
   ```
   git clone https://github.com/arifpramarta2025-source/sisir-lowongan.git
   cd sisir-lowongan
   pip install -r requirements.txt
   python skrip/mulai.py
   ```
   `mulai.py` membuat `profil.json`, `PROFIL-CV.md`, `sumber.md`, serta folder `cv/` dan `data/`. File-file ini **tidak ikut ter-upload** ke GitHub (lihat `.gitignore`).
2. **(Opsional, dianjurkan)** Pasang ekstensi Claude in Chrome, sambungkan ke akun Claude yang sama, lalu login ke LinkedIn, Instagram, dan Threads di Chrome. Claude juga akan mengingatkan ini di awal.
3. **Buka folder ini di Claude Code**, lalu ketik:
   > buat profil

   Claude lebih dulu meminta **CV, resume, atau profil terbarumu**. Bentuknya boleh tautan (LinkedIn, portofolio, Google Drive/Docs) atau file (PDF, DOCX, teks) yang dilampirkan di chat atau ditaruh di folder `cv/`. Tautan LinkedIn dibaca lewat Claude in Chrome dengan sesi login-mu; tanpa ekstensi itu, kirim PDF-nya saja. Ini tidak wajib, tapi pencarian dan penilaiannya jadi lebih sesuai dengan latar belakangmu dan pertanyaannya lebih sedikit. File di `cv/` tidak ikut ter-upload ke GitHub, tetapi isinya dibaca oleh Claude. Kalau mau, hapus dulu nomor HP dan alamatmu dari CV.

   Setelah itu Claude akan mewawancaraimu, mulai dari bidang dan posisi yang dicari, lalu kota dan WFH, latar belakang, saringan nilai, dan gaji minimal. Pertanyaan yang jawabannya pasti (level, mode kerja, industri yang dihindari, gaji, kontrak) muncul sebagai kartu pilihan yang tinggal diklik, selalu dengan isian "Other" untuk jawaban sendiri. Sisanya cukup diketik. Hasilnya ditulis ke `profil.json` dan `PROFIL-CV.md`, lalu ringkasannya ditunjukkan untuk kamu konfirmasi. Kamu juga bisa mengisinya sendiri; penjelasan tiap isian ada di [PROFIL.md](PROFIL.md).

   **Sisir tidak akan jalan sebelum profil selesai.** Isi bawaan `profil.json` hanya contoh (bidang data di Jabodetabek), dan skrip menolak berjalan selama profil masih berstatus contoh. Kalau kamu langsung mengetik "sisir lowongan", Claude akan mengajakmu mengisi profil dulu.
4. **Sisir pertama**, ketik:
   > sisir lowongan

   Claude menjalankan seluruh alur dan memberi laporan di akhir.
5. Buka `bursa/index.html` di browser, atau tautan artefak kalau kamu memakainya.

Perintah lain yang bisa diketik ke Claude:
- "sudah saya lamar: <nama lowongan>" untuk mencatat lamaran terkirim
- "kenapa skor <lowongan> sekian?"
- "tandai <lowongan> sebagai pilihan" agar lowongan itu selalu paling atas di Bursa
- "perbarui profil dari CV" setelah CV atau profil online-mu berubah
- "cek lowongan yang sudah tutup"

---

## Cara kerjanya (ringkas)

Hasilnya ada dua: **tabel kualifikasi** (`data/tabel_kualifikasi.csv` dan `.xlsx`) berisi semua lowongan yang iklannya sudah dibaca, dan **Bursa** (`bursa/index.html`) berisi yang layak dilamar.

1. **Sisir API** (`skrip/sisir_api.py`): Kalibrr, Himalayas, Dealls, Kitalulus, devjobsindo, Indeed, LinkedIn.
2. **Sisir Glints** (`skrip/sisir_glints.py`): daftar lowongan Glints, tanpa browser.
   **Sisir browser** (oleh Claude): Jobstreet, portal riset/NGO, lalu Instagram/Threads kalau Chrome tersambung.
3. **Gabung + saringan awal** (`skrip/gabung.py`): buang duplikat, judul di luar bidang, peran yang tidak dicari, saringan nilai, dan lokasi di luar wilayah.
4. **Ambil JD** (`skrip/ambil_jd.py`), lalu **Claude menilai** setiap JD yang terbaca utuh.
5. **Tabel** (`skrip/tambah_tabel.py`), **Bursa** (`skrip/bangun_bursa.py`), dan **Excel** (`skrip/buat_xlsx.py`).
6. **Cek tutup** (`skrip/cek_tutup.py`): hanya laporan. Status di tabel diubah setelah kamu setuju.

**Skor** = (fit × 35 + lolos syarat × 20 + mode kerja × 20 + pemberi kerja × 15 + timing × 10) / 5, skala 0–100. Bobotnya bisa diubah di `profil.json`. Lowongan **Masuk** kalau skor ≥ 60, dan tampil di Bursa kalau skor ≥ 70 serta lolos saringan gaji.

Rincian alur untuk Claude ada di `.claude/skills/sisir-lowongan/SKILL.md`.

---

## Struktur folder

| Path | Isi | Ikut di GitHub? |
|---|---|---|
| `profil.contoh.json`, `PROFIL-CV.contoh.md`, `sumber.contoh.md` | contoh profil dan sumber | ya |
| `profil.json`, `PROFIL-CV.md`, `sumber.md` | profil dan sumber milikmu | **tidak** |
| `cv/` | CV atau resume terbarumu | **tidak** |
| `data/` | tabel kualifikasi, teks Bursa, lamaran terkirim | **tidak** |
| `sisir/` | hasil mentah per sisiran | **tidak** |
| `masukan/` | poster atau tautan lowongan yang kamu temukan sendiri; diproses di sisiran berikutnya | **tidak** |
| `skrip/` | skrip Python | ya |
| `docs/` | gambar untuk README | ya |
| `tests/` | tes otomatis tanpa internet: `python -m unittest discover tests` | ya |
| `bursa/template.html` | tampilan Bursa | ya |
| `bursa/index.html` | Bursa hasil generate | **tidak** |

## Batasan dan catatan
- **Pakai dengan wajar dan atas tanggung jawabmu sendiri.** Alat ini membaca halaman lowongan publik dan, kalau kamu izinkan, akun media sosialmu lewat browser. Beberapa situs (mis. LinkedIn, Instagram) membatasi pengambilan data otomatis dalam ketentuan layanannya. Jangan menyisir terlalu sering (sisir lengkap cukup seminggu sekali; kalau perlu, tambahkan satu sisiran ringan di tengah minggu khusus untuk beberapa akun pemberi kerja yang jendela pendaftarannya pendek) dan jangan menyebarkan ulang data yang diambil.
- Sumber yang butuh login hanya dibaca lewat Claude in Chrome dengan sesimu sendiri. Kalau ekstensi tidak tersambung, sumber itu dilewati dan disebut di laporan.
- Jobstreet menolak unduhan langsung untuk halaman pencarian, jadi dibaca lewat browser bawaan Claude.
- Status tutup untuk lowongan Glints, Instagram, dan Threads tidak bisa dicek otomatis. Claude memeriksanya di browser (untuk Glints, dari field `status` di data halaman).
- Lamaran yang lanjut ke tahap berikutnya (form, tes, wawancara) ditampilkan terpisah di bagian "Lamaran berproses" di Bursa. Cukup bilang ke Claude, mis. "lamaran X diundang wawancara tanggal ...".
- Penilaian dibuat oleh AI dari JD dan profilmu. Pakai sebagai bahan pertimbangan, bukan keputusan akhir.

## Lisensi
[MIT](LICENSE). Boleh dipakai, diubah, dan disebarkan ulang, asal pemberitahuan hak cipta dan lisensinya tetap disertakan.

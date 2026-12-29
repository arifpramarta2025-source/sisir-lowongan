---
name: sisir-lowongan
description: Sisir lowongan kerja sesuai profil pengguna (profil.json + PROFIL-CV.md), nilai tiap JD dengan skor baku, perbarui tabel kualifikasi, lalu bangun ulang Bursa. Juga untuk membuat profil, mencatat lamaran terkirim, menandai lowongan pilihan, cek lowongan tutup, dan menjelaskan skor. Trigger: buat profil, sisir lowongan, cari loker, update bursa, sudah saya lamar, kenapa skornya, tandai pilihan.
---

# Sisir lowongan → Tabel kualifikasi → Bursa

Folder kerja = akar repo ini. Di awal setiap sisir, baca `profil.json`, `PROFIL-CV.md`, dan `sumber.md`. Semua angka aturan (bobot, ambang, kuota, gaji, skala mode, daftar kata) dibaca skrip dari `profil.json` lewat `skrip/config.py`. Kalau dokumen ini berbeda dengan `profil.json`, **`profil.json` yang berlaku**.

## Batasan (tidak bisa ditawar)
- Hanya membaca, menyaring, dan memperbarui. **Jangan melamar, mengirim pesan/email, menyukai, atau mengikuti akun apa pun.**
- Sumber yang butuh login (postingan LinkedIn, Instagram, Threads) hanya lewat Claude in Chrome dengan sesi pengguna. Kalau tidak tersambung: **lewati dan sebutkan di laporan. Jangan meminta password.**
- **Kalau Chrome tersambung, media sosial dan portal riset/NGO di `sumber.md` wajib disisir.** Jangan dilewati demi cepat. Sumber hanya boleh dilewati karena hambatan nyata (tidak tersambung, CAPTCHA, anti-bot), dan alasannya ditulis di laporan.
- Hanya JD yang terbaca **utuh** yang dinilai dan masuk tabel. Jangan menilai dari judul atau potongan.
- Status tutup di tabel hanya diubah setelah pengguna menyetujui daftarnya.
- Artefak Bursa diperbarui di tempat. Kalau tidak bisa diubah, **jangan membuat artefak baru**: simpan `bursa/index.html` dan laporkan.

## Langkah 0 setiap permintaan sisir: profil harus siap
Sebelum menjalankan apa pun dari "Alur satu sisiran", pastikan profil siap: `"profil_selesai": true` di `profil.json` dan tidak ada baris `STATUS: CONTOH` di `PROFIL-CV.md`. Kalau belum, **berhenti**. Jelaskan bahwa profil perlu diisi dulu, lalu mulai "Buat profil". Skrip (`config.py`) juga menolak jalan selama profil masih contoh. **Jangan** mengakalinya dengan mengubah `profil_selesai` sendiri atau memakai variabel `SISIR_IZINKAN_CONTOH`.

## Buat profil (kalau profil belum siap atau pengguna minta)
1. Jalankan `python skrip/mulai.py` kalau file belum ada. Kalau ekstensi Claude in Chrome belum tersambung, sebutkan sekali bahwa memasangnya (lalu login sendiri ke LinkedIn, Instagram, Threads) membuat sisir lebih lengkap; ini opsional.
2. **Minta CV dulu, sebelum pertanyaan lain:** "Punya CV, resume, atau profil terbaru? Boleh **tautan** (LinkedIn, portofolio, situs pribadi, Google Drive/Docs) atau **file** (PDF, DOCX, teks; lampirkan di sini atau taruh di folder `cv/`). Boleh lebih dari satu." Ini dianjurkan, tidak wajib. Kalau pengguna tidak punya atau tidak mau, lanjutkan ke wawancara biasa.
   - **Kalau berupa tautan:** buka di browser dan baca isinya.
     - Situs publik (portofolio, GitHub, Google Drive/Docs yang dibagikan): browser bawaan.
     - LinkedIn: Claude in Chrome dengan sesi pengguna, karena profil lengkap biasanya butuh login. Buka juga halaman rincian pengalaman, pendidikan, dan keahlian kalau daftarnya terpotong.
     - Kalau tautannya tidak bisa dibuka atau hanya terbaca sebagian, katakan bagian mana yang tidak terbaca, lalu minta PDF (di LinkedIn: menu "Simpan ke PDF") atau teks yang ditempel. Jangan menebak isinya, jangan minta password, dan jangan menyuruh pengguna membuka akses file pribadinya ke publik.
     - Buka hanya tautan yang diberikan pengguna dan halaman di dalam profil atau portofolio itu. Pastikan itu memang profil pengguna.
     - Catat tautannya di `PROFIL-CV.md` supaya bisa dibaca lagi saat profil diperbarui.
   - Kalau isi CV dan tautan berbeda, tanyakan mana yang terbaru.
   - Baca seluruh isinya, lalu isi draf `PROFIL-CV.md`: pendidikan, pengalaman, keahlian, sertifikat, portofolio terkuat.
   - Tulis hanya yang tertulis di CV atau profilnya. Jangan menaikkan tingkat keahlian atau menebak lama pengalaman. Kalau tanggalnya tidak jelas atau CV tampak lama, tanyakan.
   - **Jangan** menyalin nomor HP, email, alamat, NIK, atau tanggal lahir ke `PROFIL-CV.md`; penilaian tidak membutuhkannya.
   - Usulkan bidang, posisi, level, dan `kata_kunci` berdasarkan CV, lalu minta pengguna mengoreksi. CV menunjukkan pengalaman, bukan keinginan: tetap tanyakan apakah ia mau pindah bidang.
   - Di wawancara berikutnya, **lewati yang sudah terjawab di CV**. Tanyakan yang jarang ada di CV: lokasi dan WFH, saringan nilai, gaji minimal, batas knockout, yang belum dikuasai, dan pemberi kerja incaran.
3. Wawancarai pengguna **sedikit demi sedikit** (2–4 pertanyaan sekali tanya). Mulai dari yang paling menentukan pencarian:
   1. **Bidang dan posisi yang dicari** (mis. data analyst, UI/UX, akuntansi, HR, guru), level (junior/mid/senior), dan peran yang **tidak** mau.
   2. **Lokasi:** kota tinggal, kota yang mau didatangi, kesediaan pindah, sikap terhadap WFH/hybrid/onsite (seberapa penting WFH baginya).
   3. **Latar belakang:** pendidikan, lama pengalaman, keahlian/alat, sertifikat, portofolio terkuat, yang belum dimiliki, bahasa.
   4. **Saringan nilai:** industri yang tidak mau dimasuki sama sekali (riba, rokok, judi, dll.). Jangan berasumsi; tanyakan.
   5. **Gaji minimal** untuk Bursa (boleh dikosongkan), target mulai, lama kontrak, preferensi pemberi kerja.
   6. **Pemberi kerja incaran:** instansi, lembaga, atau perusahaan yang ingin dipantau langsung (mis. kementerian dan unit kerjanya, dinas-dinas pemda, perusahaan tertentu). Jelaskan bahwa rekrutmen instansi pemerintah dan unit kerja sering hanya buka 3–7 hari dan diumumkan di akun unit kerjanya, bukan di akun induk.
   7. **Sumber khusus lain:** akun Instagram info loker, portal karier, atau situs komunitas di bidangnya.

   **Bentuk pertanyaan.** Untuk pertanyaan yang jawabannya pasti, pakai kartu pilihan (alat `AskUserQuestion`; maksimal 4 pertanyaan per kartu, 2–4 opsi per pertanyaan, `multiSelect: true` kalau jawabannya boleh lebih dari satu). Pengguna selalu bisa memilih "Other" untuk menulis jawaban sendiri, jadi jangan tambahkan opsi "Lainnya". Contoh:
   - Level: Junior / Mid / Senior (`multiSelect`)
   - Mode kerja yang mau diterima: WFH / Hybrid / Onsite (`multiSelect`), lalu "Seberapa penting WFH?": Wajib / Sangat diutamakan / Biasa saja
   - Bersedia pindah kota?: Tidak / Ya, ke kota tertentu / Ya, ke mana saja
   - Industri yang dihindari: Riba (bank, leasing, asuransi, pinjol) / Rokok / Judi & kripto / Tidak ada (`multiSelect`)
   - Gaji minimal untuk Bursa: sesuaikan rentangnya dengan level dan kota pengguna, plus "Tanpa batas"
   - Lama kontrak: ≥12 bulan / Berapa saja / Tetap (permanen) saja
   - Pemberi kerja yang disukai: Pemerintah & lembaga internasional / Korporat besar / Startup / Tidak masalah (`multiSelect`)
   - Konfirmasi ringkasan profil (langkah 5): Sudah benar / Ada yang perlu diubah

   Pertanyaan yang jawabannya bebas (bidang dan posisi, kota tinggal, latar belakang, pemberi kerja incaran, sumber khusus) ditanyakan lewat teks biasa. Kalau alat `AskUserQuestion` tidak tersedia, tanyakan lewat teks dengan opsi bernomor.
4. Tulis `profil.json` (struktur `profil.contoh.json`; daftar `kata` dicocokkan per kata utuh, `*` = awalan) dan `PROFIL-CV.md` (struktur `PROFIL-CV.contoh.md`, tanpa baris `STATUS: CONTOH`).
   - **Ganti semua daftar contoh** (`kata_kunci`, `kata_relevan`, `peran_dibuang`, `peran_lunak`, `skala_mode`, `di_luar_wilayah`, `saringan_nilai`) sesuai jawaban pengguna. Jangan mewarisi daftar bidang data, kota Jabodetabek, atau saringan riba dari contoh kalau pengguna tidak memintanya.
   - `kata_relevan` harus menangkap judul-judul di bidang pengguna. Cek dengan 10–15 contoh judul lowongan nyata di bidang itu.
   - `skala_mode`: WFH/remote di atas, lokasi dekat rumah dapat nilai tinggi, lokasi jauh dapat nilai rendah. `di_luar_wilayah` berisi kota yang tidak mau didatangi.
   - `pencarian.lokasi_portal` dan `jobstreet_wilayah` mengikuti kota pengguna; masukkan juga kota satelit tempat pengguna mau bekerja (dengan `?distance=10`).
   - Sesuaikan `sumber.md`: hapus portal riset/NGO dan akun yang tidak relevan dengan bidangnya, lalu tambahkan sumber yang ia sebut.
   - **Pemberi kerja incaran** ditulis ke bagian "Akun pemberi kerja langsung" di `sumber.md`. Untuk tiap instansi yang disebut, cari akun unit kerjanya: buka akun induk (mis. akun kementerian atau pemda) di Claude in Chrome, kumpulkan akun yang di-tag (`@...`) di postingannya, lalu tunjukkan daftarnya ke pengguna untuk dikonfirmasi. Kalau Chrome tidak tersambung, catat nama instansinya saja dan lengkapi akunnya di sisir berikutnya. Kalau pengguna tidak punya incaran, biarkan bagian itu kosong.
5. Tunjukkan **ringkasan profil** (latar belakang dari CV, bidang, kata kunci, wilayah, skala mode, saringan nilai, gaji minimal) dan minta pengguna mengonfirmasi atau mengoreksi.
6. Setelah pengguna setuju, baru set `"profil_selesai": true`. Uji: `python -c "import sys; sys.path.insert(0,'skrip'); import config"` harus jalan tanpa galat.
7. Tawarkan sisir pertama. Sisir pertama mencari lowongan 14 hari terakhir dan bisa memakan 30–90 menit.

## Aturan tabel kualifikasi (`data/tabel_kualifikasi.csv`)
- Memuat **semua** lowongan yang JD-nya terbaca utuh: buka, tutup, gugur, sudah dilamar. **Tidak ada filter gaji**; gaji hanya dicatat.
- Tidak masuk tabel: yang gugur di saringan awal (`gugur_awal.csv`) dan duplikat (kolom `kunci`; baris "KEMUNGKINAN duplikat" diputuskan manual).
- `hasil`:
  1. `Gugur: <alasan>` kategoris, tanpa skor (`config.ALASAN_GUGUR`):
     - bukan bidang
     - syarat knockout (melewati batas di `PROFIL-CV.md`: tahun pengalaman, S2, bahasa, domain)
     - di luar wilayah
     - saringan nilai yang aktif di `profil.json`, termasuk kalau baru ketahuan dari JD (mis. anak usaha bank)
     - vendor outsourcing/IT
     - gig/paruh waktu, termasuk retainer tanpa jam minimum
     - pemberi kerja anonim
     - magang/fresh grad, kecuali pengguna memang mencarinya
  2. Diskor: total = Σ(bobot × nilai)/5, nilai tiap komponen 1–5, dibulatkan 0,5. Lolos ≤ 2 → total × 0,6.
     - **fit**: kemiripan tugas dengan portofolio di `PROFIL-CV.md`.
     - **lolos**: 5 = semua syarat wajib terpenuhi; 2,5 = satu syarat wajib substansial belum ada; ≤2 = hampir pasti tidak lolos.
     - **mode**: biarkan skrip menghitungnya dari lokasi (skala di `profil.json`). Isi manual hanya kalau JD menyebut mode yang tidak terbaca dari teks lokasi (mis. "WFH penuh" di badan JD).
     - **emp**: sesuai preferensi pemberi kerja di `PROFIL-CV.md`.
     - **time**: tenggat cukup, waktu mulai dan lama kontrak sesuai target.
     **Masuk** kalau skor ≥ `ambang_masuk`.
  3. `Dilamar <skor>` (dengan `dilamar = ya`) atau status `Sudah tutup (...)`.

## Aturan Bursa (dibangun otomatis oleh `skrip/bangun_bursa.py`)
Tampil kalau semua terpenuhi:
- hasil Masuk **dan** skor ≥ `ambang_bursa`
- belum dilamar
- belum tutup dan tenggat belum lewat
- batas atas gaji ≥ `gaji.maks_minimal_bursa`, atau gaji tidak disebut
- punya teks kartu di `data/bursa_teks.json`

Teks kartu (singkat, bahasa pengguna) memuat `pos, org, tipe, lok, mode, kontrak, deadline, iso, email, subj, alasan, gap, aksi`:
- `alasan`: kenapa cocok
- `gap`: syarat yang belum terpenuhi; catatan saringan nilai kalau ragu
- `aksi`: saran konkret untuk CV/lamaran

Isi `tipe` dengan pola tetap, karena dipakai tombol filter: "Swasta besar (<sektor>)", "Konsultan Big 4", "Pemerintah", "NGO/organisasi internasional", "Startup", "Swasta menengah (<sektor>)".

Urutan apply:
1. **Pilihan pengguna:** `"pilihan": true` di teks kartunya, selalu paling atas.
2. Tenggat ≤ `tenggat_dekat_hari`, di dalamnya urut skor.
3. Skor tertinggi.

`kuota_mingguan` teratas jadi "Lowongan minggu ini", sisanya "Cadangan".

**Tanda formalitas (opsional):** kalau pengguna menganggap jenis rekrutmen tertentu biasanya hanya formalitas (mis. jendela pendaftarannya sangat pendek), pasang `"formalitas": true` di teks kartunya. Lowongan itu tetap dinilai dan tampil seperti biasa, tetapi tidak didahulukan hanya karena tenggatnya dekat. Jangan menurunkan skornya, dan pasang hanya atas arahan pengguna.

**Tanda pilihan:** kalau ada lowongan dengan skor ≥ ambang Bursa yang jatuh ke Cadangan padahal sangat sesuai preferensi kuat pengguna (mis. WFH bagi yang sangat suka WFH), **tawarkan** di laporan untuk ditandai pilihan. Pasang tanda hanya setelah pengguna setuju. Jangan menaikkan skornya. Awali `alasan` dengan "Dipilih: <alasan singkat>. ".

## Perbarui profil dari CV baru
Kalau pengguna mengirim CV atau tautan baru, atau bilang "perbarui profil dari CV":
1. Baca CV baru, atau buka lagi tautan yang tercatat di `PROFIL-CV.md`, lalu bandingkan dengan `PROFIL-CV.md`.
2. Tunjukkan bedanya: yang bertambah, berubah, dan tidak ada lagi. Preferensi (gaji, lokasi, saringan nilai) tidak berubah hanya karena CV berubah.
3. Setelah pengguna setuju, perbarui `PROFIL-CV.md`, dan `profil.json` kalau bidang atau kata kuncinya ikut berubah.
4. Lowongan yang sudah dinilai tidak dinilai ulang otomatis. Tawarkan menilai ulang yang masih buka.

## Alur satu sisiran
0. **Cek profil siap** (lihat "Langkah 0" di atas). Kalau belum siap, berhenti dan mulai "Buat profil".
1. **Sisir API:** `python skrip/sisir_api.py <tanggal terakhir disisir dari sumber.md, YYYY-MM-DD>`. Untuk sisir pertama, pakai tanggal 14 hari lalu. Kalau di akhir muncul "TIDAK LENGKAP", ulangi sumber itu sekali (`python skrip/sisir_api.py <tanggal> <sumber>`); kalau tetap gagal, sebutkan di laporan. Jangan melaporkannya sebagai "0 lowongan".
2. **Masukan manual:** baca semua file di `masukan/` (poster, PDF, teks berisi tautan), simpan ke `sisir/YYYYMMDD/mentah_masukan.json`, lalu pindahkan filenya ke `masukan/sudah/`.
3. **Glints:** `python skrip/sisir_glints.py <tanggal yang sama>` (tanpa browser) → `mentah_glints.json`.
   **Sisir browser:** Jobstreet, portal riset/NGO, lalu media sosial (lihat `skrip/browser/catatan_browser.md`). Simpan sebagai `sisir/YYYYMMDD/mentah_<sumber>.json`.
   - **Akun pemberi kerja langsung** di `sumber.md` (kalau ada) disisir setiap kali, dengan cara membaca caption di `skrip/browser/catatan_browser.md`.
   - Sebelum menilai temuan media sosial, cek dulu di tabel. Kalau iklan lama diposting ulang, perbarui `status_lowongan` baris yang ada, jangan buat baris baru.
4. **Gabung + saringan awal:** `python skrip/gabung.py sisir/YYYYMMDD`. Putuskan baris "KEMUNGKINAN duplikat". Periksa sekilas `gugur_awal.csv`: kata yang terlalu luas di profil bisa membuang lowongan yang bagus. Laporkan kalau ada. Kandidat tanpa tautan: cari tautan atau emailnya dulu; kalau tidak ada, hasil penilaiannya otomatis masuk `data/tanpa_tautan.csv`.
5. **Ambil JD:** `python skrip/ambil_jd.py sisir/YYYYMMDD/kandidat.csv` → `jd.json`. JD yang tidak terambil utuh: buka di browser. Kalau tetap tidak bisa, catat di laporan dan jangan dinilai.
6. **Nilai** setiap JD utuh → `sisir/YYYYMMDD/penilaian.json` (format di kepala `skrip/tambah_tabel.py`), termasuk teks kartu Bursa untuk skor ≥ `ambang_masuk`.
7. `python skrip/tambah_tabel.py sisir/YYYYMMDD/penilaian.json`.
8. `python skrip/cek_tutup.py` (laporan saja) → `sisir/YYYYMMDD/cek_tutup.csv`.
   - Glints, Instagram, Threads, dan email berstatus "tidak bisa dicek". Periksa yang penting di browser.
   - Minta persetujuan pengguna. Setelah disetujui, tandai per baris (`status_lowongan` = "Sudah tutup (cek DD Mon)"). Pakai `--terapkan` hanya kalau seluruh daftar memang benar.
9. `python skrip/bangun_bursa.py` lalu `python skrip/buat_xlsx.py`.
   - Uji (kalau ada Node.js): salin isi `<script>` terakhir `bursa/index.html` ke file sementara, lalu `node skrip/uji_halaman.js <file>`.
10. **Terbitkan** (kalau pengguna memakai artefak claude.ai):
    - Kalau `artefak_bursa.slug` kosong, buat artefak baru dari `bursa/index.html` dengan judul "Bursa Lowongan <nama>", lalu simpan slug dan url-nya ke `profil.json`.
    - Kalau slug sudah ada, perbarui artefak yang sama.
    - Kalau alat artefak tidak tersedia, cukup beri tahu lokasi `bursa/index.html`.
11. Perbarui "Terakhir disisir" di `sumber.md`.

## Kalau pengguna bilang sudah melamar
- Di tabel: `dilamar = ya`, `hasil = Dilamar <skor>`.
- Tambahkan entri di `data/terkirim.json` → `terkirim`: `{nama, skor, tgl (YYYY-MM-DD), st (status singkat), html (catatan)}`. Kalau tanggal tidak disebut, pakai hari ini dan sebutkan.
- Lalu langkah 9–10.

## Kalau lamaran lanjut ke tahap berikutnya
Contoh: dihubungi HR, diminta isi form, tes, atau wawancara.
- Isi field `"tahap"` di entri lamaran itu, mis. `"Wawancara selesai (15 Des) · menunggu pengumuman"`. Perbarui juga `st` dan `html` (jadwal, tempat, berkas yang dibawa, kapan follow-up).
- Entri ber-`tahap` tampil di bagian "Lamaran berproses" di Bursa, terpisah dari "Lamaran terkirim". Judul "Lamaran terkirim" tetap menghitung total semua lamaran.
- Lalu langkah 9–10.

## Kalau pengguna tanya kenapa skornya sekian
Tampilkan tabel lima komponen (bobot, nilai, alasan dari JD) dan hitungannya. Sebut komponen yang paling menekan dan apa yang bisa menaikkannya. Jangan mengubah nilai kecuali pengguna memberi fakta baru tentang dirinya. Kalau ada, perbarui juga `PROFIL-CV.md`.

## Laporan akhir
- jumlah iklan baru per sumber
- jumlah Masuk/Gugur
- lowongan baru di "minggu ini" dan Cadangan (dengan skor)
- lowongan yang keluar dari Bursa dan alasannya
- daftar terdeteksi tutup yang menunggu persetujuan (pisahkan yang salah baca)
- lowongan yang ditawarkan untuk ditandai pilihan
- sumber yang dilewati dan sebabnya (hanya hambatan nyata)

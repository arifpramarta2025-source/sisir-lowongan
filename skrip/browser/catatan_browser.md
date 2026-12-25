# Sumber yang dibaca lewat browser

Semua langkah di sini hanya **membaca**. Jangan melamar, mengirim pesan, menyukai, atau mengikuti akun.

| Sumber | Browser | Cara |
|---|---|---|
| Jobstreet (daftar) | bawaan | `https://id.jobstreet.com/id/<kata-kunci>-jobs/<wilayah>?daterange=7&sortmode=ListedDate&page=N` untuk **setiap** wilayah di `pencarian.jobstreet_wilayah` (kota satelit dengan `distance=10`), jalankan `jobstreet_listing.js` per halaman, lalu simpan ke `mentah_jobstreet.json`. Jobstreet cepat membatasi akses (HTTP 429) lalu memunculkan verifikasi Cloudflare: ambil sedikit halaman, beri jeda beberapa detik antarhalaman, dan **berhenti** begitu verifikasi muncul (jangan coba melewatinya). Catat di laporan bahwa cakupan Jobstreet sebagian. |
| Glints | tanpa browser (`skrip/sisir_glints.py SEJAK`), atau bawaan | Daftar lowongan diambil oleh `sisir_glints.py`. Halaman hasil pencarian (`glints.com/id/opportunities/jobs/explore?keyword=...&country=ID&sortBy=LATEST`) dan halaman detail memuat data lengkap di `<script id="__NEXT_DATA__">` (judul, perusahaan, lokasi, gaji, tanggal, `status` OPEN/CLOSED, `descriptionJsonString` berisi JD). Bisa diambil dengan HTTP biasa tanpa browser. Di browser: baca kartu `[role="article"][aria-label^="Job:"]`; JD ada di elemen `[class*="DescriptionContainer"]`. Status tutup paling andal dari field `status` di `__NEXT_DATA__`. |
| Portal riset/NGO | bawaan | URL di `sumber.md`; cari tautan "jobs/career/vacancies" kalau URL berubah. Beberapa portal (mis. Impactpool) menolak pengambilan otomatis (HTTP 403) tapi bisa dibuka normal di browser bawaan. |
| Postingan LinkedIn | Claude in Chrome (sesi pengguna) | hanya kalau ekstensi tersambung; kalau tidak, LEWATI dan catat di laporan. Halaman pencarian postingan biasanya hanya memuat ±6 hasil per kata kunci. |
| Instagram | Claude in Chrome (sesi pengguna) | Buka profil akun, ambil ID postingan dari grid (`a[href*="/p/"]`, `a[href*="/reel/"]`). **Cara cepat:** dari halaman Instagram yang sama, `fetch("/p/<ID>/")` lalu baca `<meta name="description">`; isinya tanggal dan caption postingan. Saring caption dengan kata kunci (rekrut, recruitment, hiring, lowongan, konsultan, tenaga ahli, "is calling"). Kalau caption kosong, buka postingannya dan baca posternya (zoom area gambar, geser carousel). Gambar kadang gagal dimuat; catat di laporan, jangan ditebak. Jangan panggil API internal Instagram. |
| Threads | Claude in Chrome (sesi pengguna) | `https://www.threads.com/search?q=<kata kunci>&filter=recent`, baca dengan get_page_text. Hasil "recent" hanya mencakup beberapa jam terakhir. |

Jangan pernah meminta password pengguna. Kalau situs meminta login atau verifikasi bot (CAPTCHA), lewati dan catat di laporan.

## Akun pemberi kerja langsung (terutama instansi pemerintah)
Rekrutmen tenaga ahli/konsultan instansi pemerintah sering hanya dibuka 3–7 hari, dan akun agregator info loker biasanya baru memuat ulang beberapa hari kemudian. Kalau pengguna mengincar sektor ini:
- Pantau **akun unit kerjanya langsung**, bukan hanya akun induk: akun direktorat di kementerian, akun dinas/biro di pemda. Daftar akun unit bisa dikumpulkan dari tag (`@...`) di postingan akun induk.
- Simpan daftarnya di `sumber.md` dan pertimbangkan sisiran ringan tambahan di tengah minggu khusus untuk akun-akun ini (baca caption saja, tanpa sisir portal lain).
- Postingan agregator bisa jadi repost; tanggal repost belum tentu tanggal pengumuman asli. Akun instansi sering menghapus/mengarsipkan postingan setelah pendaftaran tutup.

Format satu baris `mentah_*.json` (sama untuk semua sumber):
`{sumber, judul, perusahaan, lokasi, gaji, tanggal, extra, deskripsi, link}`.
Unggahan Instagram/Threads tanpa tautan lowongan: isi `link` dengan tautan postingannya, atau `mailto:alamat@email` kalau hanya ada email.

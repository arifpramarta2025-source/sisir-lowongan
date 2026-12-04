# Sumber yang dibaca lewat browser

Semua langkah di sini hanya **membaca**. Jangan melamar, mengirim pesan, menyukai, atau mengikuti akun.

| Sumber | Browser | Cara |
|---|---|---|
| Jobstreet (daftar) | bawaan | `https://id.jobstreet.com/id/<kata-kunci>-jobs/<pencarian.jobstreet_wilayah>?daterange=7&sortmode=ListedDate&page=N`, jalankan `jobstreet_listing.js` per halaman, lalu simpan ke `mentah_jobstreet.json`. Kalau halaman kosong, kemungkinan kena batas akses: beri jeda 1–2 detik. |
| Glints | bawaan | buka hasil pencarian, baca kartu `[role="article"][aria-label^="Job:"]`; JD ada di halaman detail, elemen `[class*="DescriptionContainer"]` |
| Portal riset/NGO | bawaan | URL di `sumber.md`; cari tautan "jobs/career/vacancies" kalau URL berubah |
| Postingan LinkedIn | Claude in Chrome (sesi pengguna) | hanya kalau ekstensi tersambung; kalau tidak, LEWATI dan catat di laporan |
| Instagram | Claude in Chrome (sesi pengguna) | buka profil akun; tanggal ada di atribut `alt` gambar grid (`a[href*="/p/"] img`); buka postingan seminggu terakhir lalu baca posternya (zoom area gambar, geser carousel). Caption biasanya kosong. Jangan panggil API internal Instagram. |
| Threads | Claude in Chrome (sesi pengguna) | `https://www.threads.com/search?q=<kata kunci>&filter=recent`, baca dengan get_page_text |

Jangan pernah meminta password pengguna. Kalau situs meminta login atau verifikasi bot (CAPTCHA), lewati dan catat di laporan.

Format satu baris `mentah_*.json` (sama untuk semua sumber):
`{sumber, judul, perusahaan, lokasi, gaji, tanggal, extra, deskripsi, link}`.
Unggahan Instagram/Threads tanpa tautan lowongan: isi `link` dengan tautan postingannya, atau `mailto:alamat@email` kalau hanya ada email.

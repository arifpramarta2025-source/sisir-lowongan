# Sumber yang disisir

Claude membaca file ini di awal setiap sisir dan memperbarui kolom "Terakhir disisir" di akhir.
Kata kunci untuk portal ada di `profil.json` (`pencarian.kata_kunci`), bukan di sini.

## Portal

| Sumber | Cara | Login? | Terakhir disisir |
|---|---|---|---|
| Jobstreet | browser bawaan + `skrip/browser/jobstreet_listing.js` | tidak | - |
| LinkedIn (iklan) | `skrip/sisir_api.py … linkedin` | tidak | - |
| Indeed | `skrip/sisir_api.py … indeed` | tidak | - |
| Kalibrr | `skrip/sisir_api.py … kalibrr` | tidak | - |
| Glints | `skrip/sisir_glints.py SEJAK` | tidak | - |
| Dealls | `skrip/sisir_api.py … dealls` | tidak | - |
| Kitalulus | `skrip/sisir_api.py … kitalulus` | tidak | - |
| Himalayas (remote) | `skrip/sisir_api.py … himalayas` | tidak | - |
| devjobsindo (NGO) | `skrip/sisir_api.py … devjobs` | tidak | - |
| Portal riset/NGO | dibuka satu per satu (daftar di bawah) | tidak | - |

### Portal riset/NGO (hapus yang tidak relevan dengan bidangmu)
- SMERU: https://smeru.or.id/en/jobs
- Prospera: https://recruitment.prospera.or.id
- J-PAL (Indonesia): https://www.povertyactionlab.org/careers?country=121
- Impactpool (agregator PBB/NGO): https://www.impactpool.org/search?countries%5B%5D=Indonesia&q=data (ulangi dengan kata kunci lain)

## Media sosial (butuh Claude in Chrome dengan sesimu; kalau tidak tersambung, dilewati dan dicatat)

**Instagram (akun info loker):** @contoh_akun_loker · @contoh_akun_lain

**Threads (kata kunci):** loker data analyst · lowongan data analyst jakarta · hiring data analyst

**LinkedIn (postingan, kata kunci):** hiring data analyst jakarta · we are hiring data analyst

Terakhir disisir media sosial: -

## Akun pemberi kerja langsung
Diisi dari jawaban "pemberi kerja incaran" saat membuat profil; kosongkan kalau tidak ada. Berguna untuk instansi pemerintah atau lembaga yang rekrutmennya diumumkan di akun unit kerja (direktorat, dinas, biro) dan sering hanya buka 3–7 hari. Akun unit dikumpulkan dari tag di postingan akun induk. Cara membacanya ada di `skrip/browser/catatan_browser.md`.

**Instagram (akun unit kerja):** @contoh_direktorat · @contoh_dinas

Terakhir disisir: -

## Portal karier perusahaan yang dipantau
(nama — URL)
-

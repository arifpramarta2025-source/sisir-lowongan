"""Siapkan folder kerja untuk pengguna baru (aman dijalankan berulang; file yang sudah ada tidak ditimpa).

Pemakaian:  python skrip/mulai.py
Membuat: profil.json (dari profil.contoh.json), sumber.md (dari sumber.contoh.md), PROFIL-CV.md (dari contoh),
         data/ (tabel kosong, teks Bursa, meta, terkirim), cv/, sisir/, masukan/sudah/.
Lalu isi profil.json dan PROFIL-CV.md (atau minta Claude: "buat profil").
"""
import os, json, shutil, sys, csv

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(AKAR, *p)
KOLOM = ['sumber', 'lowongan', 'perusahaan', 'pendidikan', 'pengalaman', 'skill_wajib', 'lain', 'lokasi', 'gaji_min', 'gaji_maks',
         'tenggat', 's_fit', 's_lolos', 's_mode', 's_emp', 's_time', 'skor', 'catatan_skor', 'hasil', 'status_lowongan', 'dilamar',
         'tgl_cek', 'kunci', 'link']
dibuat = []


def salin(contoh, tujuan):
    if not os.path.exists(J(tujuan)):
        shutil.copy(J(contoh), J(tujuan)); dibuat.append(tujuan)


def tulis_json(rel, isi):
    if not os.path.exists(J(rel)):
        json.dump(isi, open(J(rel), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); dibuat.append(rel)


for d in ['cv', 'data', 'sisir', 'masukan/sudah']:
    os.makedirs(J(d), exist_ok=True)
salin('profil.contoh.json', 'profil.json')
salin('sumber.contoh.md', 'sumber.md')
salin('PROFIL-CV.contoh.md', 'PROFIL-CV.md')
for rel, kolom in [('data/tabel_kualifikasi.csv', KOLOM), ('data/tanpa_tautan.csv', ['sumber', 'lowongan', 'perusahaan', 'pendidikan', 'pengalaman', 'skill_wajib', 'lain',
                                                         'hasil', 'status_lowongan', 'link'])]:
    if not os.path.exists(J(rel)):
        with open(J(rel), 'w', encoding='utf-8-sig', newline='') as f:
            csv.writer(f).writerow(kolom)
        dibuat.append(rel)
tulis_json('data/bursa_teks.json', {})
tulis_json('data/bursa_meta.json', {'pipe': [], 'excl': [], 'src': []})
tulis_json('data/terkirim.json', {'tawaran': [], 'terkirim': []})

print('Dibuat:', ', '.join(dibuat) if dibuat else '(semua sudah ada, tidak ada yang ditimpa)')
print('Langkah berikutnya: isi profil.json dan PROFIL-CV.md, atau buka folder ini di Claude Code dan ketik "buat profil".')

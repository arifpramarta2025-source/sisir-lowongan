"""Masukkan hasil penilaian lowongan baru ke tabel kualifikasi (dan teks Bursa-nya).

Pemakaian:  python skrip/tambah_tabel.py sisir/YYYYMMDD/penilaian.json

penilaian.json = daftar objek, satu per lowongan yang JD-nya SUDAH DIBACA UTUH:
{
  "link": "...",                       wajib (atau "email")
  "sumber": "Jobstreet", "lowongan": "...", "perusahaan": "...",
  "pendidikan": "...", "pengalaman": "...", "skill_wajib": "...", "lain": "Lokasi: ...; Full time; Gaji Rp ...",
  "lokasi": "Jakarta Selatan", "gaji": "Rp 8.000.000 – Rp 12.000.000",   (boleh kosong)
  "tenggat": "2026-12-20",                                               (boleh kosong)
  "status_lowongan": "Buka per 10 Des 2026",
  "gugur": "",                          isi alasan kategoris kalau gugur (lihat config.ALASAN_GUGUR); kosong = dinilai skor
  "s": {"fit": 3.5, "lolos": 4, "emp": 3, "time": 4},   "mode" boleh diisi; kalau tidak, dihitung dari lokasi
  "bursa": {pos, org, tipe, lok, mode, kontrak, deadline, iso, email, subj, wfh, alasan, gap, aksi}  hanya untuk yang Masuk
}
Aturan tabel: TIDAK ada filter gaji. Gaji hanya dicatat; saringan gaji ada di bangun_bursa.py.
Baris yang kuncinya sudah ada di tabel dilewati (tidak menimpa).
"""
import sys, os, json, datetime as dt
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

P = json.load(open(sys.argv[1], encoding='utf-8'))
A = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
TEKS = json.load(open(C.TEKS_BURSA, encoding='utf-8'))
ada = set(A.kunci)
baru, lewat = [], []
hari = dt.date.today().isoformat()
for p in P:
    k = U.kunci(p.get('link', ''), p.get('email', ''))
    if not k or k in ada:
        lewat.append((p.get('lowongan'), k)); continue
    gmin, gmax = U.parse_gaji(p.get('gaji') or p.get('lain', ''))
    row = {c: p.get(c, '') for c in ['sumber', 'lowongan', 'perusahaan', 'pendidikan', 'pengalaman', 'skill_wajib', 'lain', 'status_lowongan']}
    for c in ['pendidikan', 'pengalaman']:
        row[c] = row[c] or 'tidak disebut di JD'
    row['skill_wajib'] = row['skill_wajib'] or 'tidak ada tools spesifik di JD'
    row['lain'] = row['lain'] or 'tidak ada catatan tambahan'
    row.update(lokasi=p.get('lokasi') or 'tidak disebut', gaji_min=gmin or 'tidak disebut', gaji_maks=gmax or 'tidak disebut',
               tenggat=p.get('tenggat') or 'tidak disebut', dilamar='tidak', tgl_cek=hari, kunci=k,
               link=p.get('link') or 'email: ' + p.get('email', ''))
    if p.get('gugur'):
        row.update({'s_' + x: 'tidak dinilai' for x in C.BOBOT}, skor='tidak dinilai', catatan_skor='gugur sebelum diskor',
                   hasil='Gugur: ' + p['gugur'])
    else:
        s = dict(p['s'])
        s.setdefault('mode', U.mode_dari_lokasi(row['lokasi'], row['lain']))
        tot, ko = U.skor(s)
        row.update({'s_' + x: U.angka(s[x]) for x in C.BOBOT}, skor=U.angka(tot), catatan_skor='skala tunggal', hasil=U.label_hasil(tot))
        if p.get('bursa') and tot >= C.AMBANG_MASUK:
            b = dict(p['bursa']); b.setdefault('link', p.get('link', '')); b['s_manual'] = s
            for x in ['email', 'subj']: b.setdefault(x, '')
            b.setdefault('wfh', s['mode'] == 5); b.setdefault('iso', p.get('tenggat') or None)
            TEKS[k] = b
        elif tot >= C.AMBANG_MASUK:
            print('  PERINGATAN: Masuk tanpa teks Bursa ->', row['lowongan'], '|', row['perusahaan'])
    baru.append(row); ada.add(k)
A = pd.concat([A, pd.DataFrame(baru)[A.columns] if baru else None], ignore_index=True)
A.to_csv(C.TABEL, index=False, encoding='utf-8-sig')
json.dump(TEKS, open(C.TEKS_BURSA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'ditambahkan {len(baru)} baris (tabel kini {len(A)}); dilewati karena sudah ada: {len(lewat)}')
for r in baru:
    print(' ', r['hasil'], '|', r['lowongan'], '|', r['perusahaan'])

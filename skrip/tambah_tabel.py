"""Masukkan hasil penilaian lowongan baru ke tabel kualifikasi (dan teks Bursa-nya).

Pemakaian:  python skrip/tambah_tabel.py sisir/YYYYMMDD/penilaian.json

penilaian.json = daftar objek, satu per lowongan yang JD-nya SUDAH DIBACA UTUH:
{
  "link": "...",                       atau "email"; tanpa keduanya, lowongan dicatat di data/tanpa_tautan.csv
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
import sys, os, datetime as dt
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

U.argumen(__doc__)
P = U.baca_json(sys.argv[1])
A = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
TEKS = U.baca_json(C.TEKS_BURSA)
TT = pd.read_csv(C.TANPA_TAUTAN, keep_default_na=False, dtype=str)
ada = set(A.kunci)
ada_tt = {U.kunci_nama(o, p) for o, p in zip(TT.perusahaan, TT.lowongan)}
baru, lewat, tanpa = [], [], []
hari = dt.date.today().isoformat()
for p in P:
    k = U.kunci(p.get('link', ''), p.get('email', ''))
    if k in ada or (not k and U.kunci_nama(p.get('perusahaan'), p.get('lowongan')) in ada_tt):
        lewat.append((p.get('lowongan'), k))
        continue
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
        if p.get('bursa') and tot >= C.AMBANG_MASUK and k:
            bawaan = dict(link=p.get('link', ''), email='', subj='', wfh=s['mode'] == 5, iso=p.get('tenggat') or None)
            TEKS[k] = {**bawaan, **p['bursa'], 's_manual': s}
        elif tot >= C.AMBANG_MASUK and k:
            print('  PERINGATAN: Masuk tanpa teks Bursa ->', row['lowongan'], '|', row['perusahaan'])
    if k:
        baru.append(row)
        ada.add(k)
    else:
        tanpa.append({**row, 'link': 'tidak ada'})
        ada_tt.add(U.kunci_nama(row['perusahaan'], row['lowongan']))
A = pd.concat([A, pd.DataFrame(baru)[A.columns] if baru else None], ignore_index=True)
A.to_csv(C.TABEL, index=False, encoding='utf-8-sig')
U.tulis_json(C.TEKS_BURSA, TEKS, indent=1)
if tanpa:
    pd.concat([TT, pd.DataFrame(tanpa)[TT.columns]], ignore_index=True).to_csv(C.TANPA_TAUTAN, index=False, encoding='utf-8-sig')
print(f'ditambahkan {len(baru)} baris (tabel kini {len(A)}); dilewati karena sudah ada: {len(lewat)}')
for r in baru:
    print(' ', r['hasil'], '|', r['lowongan'], '|', r['perusahaan'])
if tanpa:
    print(f'{len(tanpa)} lowongan tanpa tautan/email dicatat di data/tanpa_tautan.csv (tidak bisa tampil di Bursa):')
    for r in tanpa:
        print(' ', r['hasil'], '|', r['lowongan'], '|', r['perusahaan'])

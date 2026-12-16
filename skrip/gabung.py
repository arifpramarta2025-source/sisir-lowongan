"""Gabungkan mentah_*.json satu sisiran, buang duplikat, lalu saring awal dari judul/perusahaan/lokasi.

Pemakaian:  python skrip/gabung.py sisir/YYYYMMDD
Keluaran di folder itu:
  mentah.csv          semua iklan unik + kolom kunci
  kandidat.csv        lolos saringan awal -> JD-nya dibaca (ambil_jd.py), lalu dinilai
  gugur_awal.csv      dibuang dari judul/perusahaan/lokasi (TANPA filter gaji: gaji bukan alasan gugur)
  duplikat.csv        sudah ada di tabel (kunci sama) atau kemungkinan duplikat (perusahaan+posisi mirip) -> putuskan manual
"""
import sys, os, re, json, glob
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

D = sys.argv[1]
rows = []
for f in sorted(glob.glob(os.path.join(D, 'mentah_*.json'))):
    rows += json.load(open(f, encoding='utf-8'))
df = pd.DataFrame(rows).fillna('')
df['kunci'] = [U.kunci(l) for l in df.link]
df['kunci_nama'] = [U.kunci_nama(o, t) for o, t in zip(df.perusahaan, df.judul)]
df = df.drop_duplicates('kunci').drop_duplicates(['kunci_nama', 'sumber'])
df.to_csv(os.path.join(D, 'mentah.csv'), index=False, encoding='utf-8-sig')

T = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
ada_kunci = dict(zip(T.kunci, T.hasil))
ada_nama = {U.kunci_nama(o, p): k for o, p, k in zip(T.perusahaan, T.lowongan, T.kunci)}
TOK = lambda o: set(re.sub(r'[^a-z0-9]+', ' ', str(o).lower()).split()) - {'pt', 'tbk', 'indonesia', 'group', 'grup', 'the', 'and', 'dan'}
per_posisi = {}
for o, p, k in zip(T.perusahaan, T.lowongan, T.kunci):
    per_posisi.setdefault(U.norm_nama(p), []).append((TOK(o), k))


def mirip(org, pos):
    for tok, k in per_posisi.get(U.norm_nama(pos), []):
        if tok & TOK(org):
            return k
    return ''

# Semua daftar kata ada di profil.json (lihat config.py)
REL, NOTROLE, LUAR = C.REL, C.PERAN_DIBUANG, C.LUAR
LUNAK, ANALIS = C.PERAN_LUNAK, C.KATA_ANALIS

kand, gug, dup = [], [], []
for r in df.to_dict('records'):
    if r['kunci'] in ada_kunci:
        dup.append({**r, 'alasan': 'sudah di tabel: ' + ada_kunci[r['kunci']]}); continue
    k2 = ada_nama.get(r['kunci_nama']) or mirip(r['perusahaan'], r['judul'])
    if k2:
        dup.append({**r, 'alasan': 'KEMUNGKINAN duplikat dari ' + k2 + ' (putuskan manual)'}); continue
    t, o, l, x = r['judul'], r['perusahaan'], r['lokasi'], r['extra']
    why = ''
    if not REL.search(t): why = f'judul bukan bidang {C.BIDANG}'
    elif NOTROLE.search(t) or (LUNAK.search(t) and not ANALIS.search(t)): why = 'peran dibuang (lihat peran_dibuang di profil.json)'
    else:
        nilai = next((n for n, p in C.SARINGAN_NILAI if p.search(o) or p.search(t)), '')
        if nilai: why = nilai
        elif LUAR.search(l) and not re.search(r'remote', l + x, re.I): why = f'di luar {C.NAMA_WILAYAH}'
    (gug if why else kand).append({**r, 'alasan': why})

for nama, isi in [('kandidat', kand), ('gugur_awal', gug), ('duplikat', dup)]:
    pd.DataFrame(isi or [dict(sumber='')]).to_csv(os.path.join(D, nama + '.csv'), index=False, encoding='utf-8-sig')
print(f'mentah unik {len(df)} | kandidat {len(kand)} | gugur awal {len(gug)} | duplikat {len(dup)}')
print(df.groupby('sumber').size().to_string())

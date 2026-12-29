"""Gabungkan mentah_*.json satu sisiran, buang duplikat, lalu saring awal dari judul/perusahaan/lokasi.

Pemakaian:  python skrip/gabung.py sisir/YYYYMMDD
Keluaran di folder itu:
  mentah.csv          semua iklan unik + kolom kunci
  kandidat.csv        lolos saringan awal -> JD-nya dibaca (ambil_jd.py), lalu dinilai
  gugur_awal.csv      dibuang dari judul/perusahaan/lokasi (TANPA filter gaji: gaji bukan alasan gugur)
  duplikat.csv        sudah ada di tabel (kunci sama) atau kemungkinan duplikat (perusahaan+posisi mirip) -> putuskan manual
"""
import sys, os, re, glob
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

U.argumen(__doc__)
D = sys.argv[1]
KOLOM = ['sumber', 'judul', 'perusahaan', 'lokasi', 'tanggal', 'link', 'gaji', 'deskripsi', 'extra']
rows = []
for f in sorted(glob.glob(os.path.join(D, 'mentah_*.json'))):
    rows += U.baca_json(f)
if not rows:
    sys.exit(f'Tidak ada iklan di {D} (mentah_*.json tidak ada atau kosong). Jalankan sisir_api.py dulu, atau mundurkan tanggalnya.')
df = pd.DataFrame(rows)
df = df.reindex(columns=KOLOM + [c for c in df.columns if c not in KOLOM]).fillna('')
df['kunci'] = [U.kunci(l) for l in df.link]
df['kunci_nama'] = [U.kunci_nama(o, t) for o, t in zip(df.perusahaan, df.judul)]
# Iklan tanpa tautan (kunci kosong) bukan duplikat satu sama lain; bandingkan lewat perusahaan+posisi saja.
df = df[(df.kunci == '') | ~df.duplicated('kunci')].drop_duplicates(['kunci_nama', 'sumber'])
df.to_csv(os.path.join(D, 'mentah.csv'), index=False, encoding='utf-8-sig')

T = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
ada_kunci = {k: h for k, h in zip(T.kunci, T.hasil) if k}
ada_nama = {U.kunci_nama(o, p): k for o, p, k in zip(T.perusahaan, T.lowongan, T.kunci)}
KATA_UMUM = {'pt', 'tbk', 'indonesia', 'group', 'grup', 'the', 'and', 'dan'}


def kata_perusahaan(o):
    return set(re.sub(r'[^a-z0-9]+', ' ', str(o).lower()).split()) - KATA_UMUM


per_posisi = {}
for o, p, k in zip(T.perusahaan, T.lowongan, T.kunci):
    per_posisi.setdefault(U.norm_nama(p), []).append((kata_perusahaan(o), k))


def mirip(org, pos):
    """Kunci lowongan di tabel yang posisinya sama dan nama perusahaannya beririsan."""
    for kata, k in per_posisi.get(U.norm_nama(pos), []):
        if kata & kata_perusahaan(org):
            return k
    return ''


def alasan_gugur(r):
    """Saringan awal. '' = lolos. Semua daftar kata ada di profil.json (lihat config.py)."""
    judul, org = r['judul'], r['perusahaan']
    if not C.REL.search(judul):
        return f'judul bukan bidang {C.BIDANG}'
    if C.PERAN_DIBUANG.search(judul) or (C.PERAN_LUNAK.search(judul) and not C.KATA_ANALIS.search(judul)):
        return 'peran dibuang (lihat peran_dibuang di profil.json)'
    for nama, pola in C.SARINGAN_NILAI:
        if pola.search(org) or pola.search(judul):
            return nama
    if C.LUAR.search(r['lokasi']) and not re.search(r'remote', r['lokasi'] + r['extra'], re.I):
        return f'di luar {C.NAMA_WILAYAH}'
    return ''


kand, gug, dup = [], [], []
for r in df.to_dict('records'):
    if r['kunci'] in ada_kunci:
        dup.append({**r, 'alasan': 'sudah di tabel: ' + ada_kunci[r['kunci']]})
        continue
    k2 = ada_nama.get(r['kunci_nama']) or mirip(r['perusahaan'], r['judul'])
    if k2:
        dup.append({**r, 'alasan': 'KEMUNGKINAN duplikat dari ' + k2 + ' (putuskan manual)'})
        continue
    alasan = alasan_gugur(r)
    (gug if alasan else kand).append({**r, 'alasan': alasan})

for nama, isi in [('kandidat', kand), ('gugur_awal', gug), ('duplikat', dup)]:
    pd.DataFrame(isi or [dict(sumber='')]).to_csv(os.path.join(D, nama + '.csv'), index=False, encoding='utf-8-sig')
print(f'mentah unik {len(df)} | kandidat {len(kand)} | gugur awal {len(gug)} | duplikat {len(dup)}')
n_tanpa = sum(1 for r in kand if not r['kunci'])
if n_tanpa:
    print(f'{n_tanpa} kandidat tanpa tautan: cari tautan atau emailnya dulu; kalau tidak ada, hasilnya masuk data/tanpa_tautan.csv')
print(df.groupby('sumber').size().to_string())

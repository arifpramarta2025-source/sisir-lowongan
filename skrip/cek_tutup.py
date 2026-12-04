"""Cek ulang apakah lowongan di Bursa masih buka.

Pemakaian:
  python skrip/cek_tutup.py              -> laporan saja: sisir/YYYYMMDD/cek_tutup.csv
  python skrip/cek_tutup.py --terapkan   -> yang terdeteksi tutup ditandai "Sudah tutup (cek DD Mon)" di tabel
Jalankan --terapkan hanya setelah kamu menyetujui daftar di laporan.

Yang dicek: semua baris tabel yang saat ini masuk Bursa (hasil Masuk, belum dilamar, belum tutup).
Tautan email, Threads, Instagram, bit.ly tidak bisa dicek otomatis -> "tidak bisa dicek".
Selain itu, iklan tanpa tenggat yang sudah >30 hari sejak terakhir dicek ditandai "perlu dicek manual".
"""
import sys, os, re, time, datetime as dt
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U
from ambil_jd import ambil

TERAPKAN = '--terapkan' in sys.argv
HARI = dt.date.today()
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
OUT = os.path.join(C.SISIR, HARI.strftime('%Y%m%d'))
os.makedirs(OUT, exist_ok=True)
A = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
TUTUP = re.compile(r'^(sudah tutup|tutup \(kedaluwarsa\)|kedaluwarsa)', re.I)
cek = A[A.hasil.str.startswith('Masuk') & (A.dilamar == 'tidak') & ~A.status_lowongan.str.match(TUTUP)]

lap = []
for i, r in cek.iterrows():
    if re.fullmatch(r'20\d\d-\d\d-\d\d', r.tenggat) and r.tenggat < HARI.isoformat():
        st = 'tutup (tenggat lewat)'
    else:
        x = ambil(r.link)
        st = x['status']
        time.sleep(7 if 'linkedin' in r.link else 1.5)
    umur = (HARI - dt.date.fromisoformat(r.tgl_cek)).days if re.fullmatch(r'20\d\d-\d\d-\d\d', r.tgl_cek) else 0
    if st.startswith('tidak bisa dicek') and umur > 30:
        st = 'perlu dicek manual (>30 hari)'
    lap.append(dict(status=st, lowongan=r.lowongan, perusahaan=r.perusahaan, hasil=r.hasil, link=r.link, idx=i))
    print(st, '|', r.lowongan[:45], '|', r.perusahaan[:30], flush=True)
    if TERAPKAN:
        if st.startswith('tutup'):
            A.at[i, 'status_lowongan'] = f'Sudah tutup (cek {HARI.day} {BULAN[HARI.month - 1]} {HARI.year})'
        if st in ('buka',) or st.startswith('tutup'):
            A.at[i, 'tgl_cek'] = HARI.isoformat()

L = pd.DataFrame(lap)
L.drop(columns='idx').to_csv(os.path.join(OUT, 'cek_tutup.csv'), index=False, encoding='utf-8-sig')
if TERAPKAN:
    A.to_csv(C.TABEL, index=False, encoding='utf-8-sig')
print('\nringkasan:', L.status.value_counts().to_dict(), '| diterapkan ke tabel' if TERAPKAN else '| belum diterapkan (pakai --terapkan setelah disetujui)')

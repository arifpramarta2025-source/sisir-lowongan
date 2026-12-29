"""Sisir daftar lowongan Glints tanpa browser.

Pemakaian:
  python skrip/sisir_glints.py SEJAK
  SEJAK = YYYY-MM-DD (hanya iklan yang dibuat sejak tanggal ini)

Cara kerja: halaman pencarian Glints memuat datanya di <script id="__NEXT_DATA__">, jadi cukup diambil
dengan HTTP biasa. Satu halaman (±30 iklan terbaru) per kata kunci di profil.json.
Keluaran: sisir/YYYYMMDD/mentah_glints.json, format baris sama dengan sisir_api.py.
JD lengkap dan status buka/tutup tetap dibaca per lowongan (lihat skrip/browser/catatan_browser.md).
"""
import sys, os, re, json, time, datetime as dt
from urllib.parse import quote_plus
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

if len(sys.argv) < 2 or not re.fullmatch(r'20\d\d-\d\d-\d\d', sys.argv[1]):
    sys.exit('Pemakaian: python skrip/sisir_glints.py YYYY-MM-DD')
SEJAK = sys.argv[1]
OUT = os.path.join(C.SISIR, dt.date.today().strftime('%Y%m%d'))
os.makedirs(OUT, exist_ok=True)
rows, gagal = {}, []


def catat(o):
    """Satu objek lowongan Glints -> baris seragam."""
    loc = o.get('location') if isinstance(o.get('location'), dict) else {}
    lokasi = ', '.join(x for x in [loc.get('formattedName', '')] +
                       [p.get('formattedName', '') for p in (loc.get('parents') or [])] if x) or 'Indonesia'
    gaji = ''
    for s in o.get('salaries') or []:
        if s.get('minAmount'):
            gaji = f"Rp {s.get('minAmount')} - Rp {s.get('maxAmount')}"
    slug = re.sub(r'[^a-z0-9]+', '-', o['title'].lower()).strip('-')
    return dict(sumber='Glints', judul=o['title'], perusahaan=o['company'].get('name') or '', lokasi=lokasi,
                tanggal=(o.get('createdAt') or '')[:10], link=f"https://glints.com/id/opportunities/jobs/{slug}/{o['id']}",
                gaji=gaji, deskripsi='', extra=f"{o.get('type') or ''} {o.get('workArrangementOption') or ''}".strip())


def jalan(o):
    if isinstance(o, dict):
        if o.get('id') and o.get('title') and isinstance(o.get('company'), dict) and 'createdAt' in o:
            # objek yang sama bisa muncul dua kali; pertahankan yang nama perusahaannya terisi
            if not (o['id'] in rows and (rows[o['id']]['perusahaan'] or not o['company'].get('name'))):
                rows[o['id']] = catat(o)
        for v in o.values():
            jalan(v)
    elif isinstance(o, list):
        for v in o:
            jalan(v)


for kw in C.KATA_KUNCI:
    url = ('https://glints.com/id/opportunities/jobs/explore?keyword=' + quote_plus(kw) +
           '&country=ID&locationName=All+Cities%2FProvinces&sortBy=LATEST')
    sebelum, kode = len(rows), ''
    for _ in range(2):
        h, kode = U.unduh(url, kode=True)
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
        if m:
            jalan(json.loads(m.group(1)))
            break
        time.sleep(5)
    else:
        gagal.append(f'{kw} (HTTP {kode})')
    print(f'  {kw}: HTTP {kode}, {len(rows) - sebelum} iklan baru terbaca', flush=True)
    time.sleep(3)

baru = [r for r in rows.values() if r['tanggal'] >= SEJAK]
U.tulis_json(os.path.join(OUT, 'mentah_glints.json'), baru)
print(f'glints: {len(baru)} iklan sejak {SEJAK} (dari {len(rows)} yang terbaca)')
if gagal:
    print('TIDAK LENGKAP, sebutkan di laporan. Gagal dibaca: ' + '; '.join(gagal))

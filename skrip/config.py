"""Pengaturan sisir. Semua preferensi pribadi dibaca dari profil.json di akar repo; jangan ubah angka di sini.

Dipakai oleh: umum.py (skor, mode, gaji, kunci), gabung.py (saringan awal), bangun_bursa.py (saringan Bursa),
sisir_api.py (kata kunci, lokasi portal).
"""
import os, re, json, sys

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFIL = os.path.join(AKAR, 'profil.json')
if not os.path.exists(PROFIL):
    sys.exit('profil.json belum ada. Jalankan:  python skrip/mulai.py   lalu isi profil.json (lihat PROFIL.md).')
with open(PROFIL, encoding='utf-8') as _f:
    P = json.load(_f)
CV = os.path.join(AKAR, 'PROFIL-CV.md')
_belum = []
if not P.get('profil_selesai'):
    _belum.append('profil.json masih contoh ("profil_selesai": false)')
_isi_cv = 'STATUS: CONTOH'
if os.path.exists(CV):
    with open(CV, encoding='utf-8') as _f:
        _isi_cv = _f.read()
if 'STATUS: CONTOH' in _isi_cv:
    _belum.append('PROFIL-CV.md belum diisi (masih ada baris "STATUS: CONTOH")')
if _belum and os.environ.get('SISIR_IZINKAN_CONTOH') != '1':
    sys.exit('Profil belum siap: ' + '; '.join(_belum) + '.\n'
             'Isi profil dulu: buka folder ini di Claude Code dan ketik "buat profil" (atau lihat PROFIL.md).\n'
             'Setelah selesai, ubah "profil_selesai" menjadi true dan hapus baris "STATUS: CONTOH" di PROFIL-CV.md.')

DATA = os.path.join(AKAR, 'data')
BURSA = os.path.join(AKAR, 'bursa')
SISIR = os.path.join(AKAR, 'sisir')
TABEL = os.path.join(DATA, 'tabel_kualifikasi.csv')
TANPA_TAUTAN = os.path.join(DATA, 'tanpa_tautan.csv')
TEKS_BURSA = os.path.join(DATA, 'bursa_teks.json')      # teks kartu Bursa per lowongan (ditulis Claude)
META_BURSA = os.path.join(DATA, 'bursa_meta.json')      # pipe, excl, src
TERKIRIM = os.path.join(DATA, 'terkirim.json')          # lamaran terkirim dan tawaran
SLUG_BURSA = P.get('artefak_bursa', {}).get('slug', '')
URL_BURSA = P.get('artefak_bursa', {}).get('url', '')

NAMA = P.get('nama', '')
TARGET_MULAI = P.get('target_mulai', '')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'


def pola(kata):
    """Daftar kata -> regex. Kata dicocokkan utuh; akhiran * berarti awalan kata (mis. 'statist*')."""
    bag = []
    for k in kata or []:
        k = str(k).strip().lower()
        if not k:
            continue
        if k.endswith('*'):
            bag.append(r'(?<![a-z0-9])' + re.escape(k[:-1]))
        else:
            bag.append(r'(?<![a-z0-9])' + re.escape(k) + r'(?![a-z0-9])')
    return re.compile('|'.join(bag) if bag else r'(?!x)x', re.I)


# ---------------- Pencarian ----------------
_C = P['pencarian']
BIDANG = _C.get('bidang', '')
KATA_KUNCI = _C['kata_kunci']
LOKASI_PORTAL = _C.get('lokasi_portal') or ['Jakarta']
JOBSTREET_WILAYAH = _C.get('jobstreet_wilayah') or ['in-Jakarta-Raya']
if isinstance(JOBSTREET_WILAYAH, str):
    JOBSTREET_WILAYAH = [JOBSTREET_WILAYAH]
REL = pola(_C.get('kata_relevan'))
PERAN_DIBUANG = pola(_C.get('peran_dibuang'))
# Kata lunak: judul dibuang hanya kalau tidak memuat kata_analis (mis. "Sales Data Analyst" tetap lolos).
PERAN_LUNAK = pola(_C.get('peran_lunak'))
KATA_ANALIS = pola(_C.get('kata_analis'))

# ---------------- Lokasi ----------------
_L = P['lokasi']
NAMA_WILAYAH = _L.get('nama_wilayah', 'wilayah pilihan')
SKALA_MODE = [(float(x['nilai']), pola(x['kata'])) for x in _L['skala_mode']]   # dicek dari atas; yang pertama cocok dipakai
MODE_DEFAULT = float(_L.get('mode_default', 2.5))
LUAR = pola(_L.get('di_luar_wilayah'))

# ---------------- Saringan nilai (dibuang di saringan awal, tidak masuk tabel) ----------------
SARINGAN_NILAI = [(x['nama'], pola(x['kata'])) for x in P.get('saringan_nilai', []) if x.get('aktif')]

# ---------------- Skor ----------------
_S = P['skor']
BOBOT = _S.get('bobot') or dict(fit=35, lolos=20, mode=20, emp=15, time=10)
_TOT = sum(BOBOT.values())
if _TOT != 100:
    sys.exit(f'Jumlah bobot di profil.json harus 100 (sekarang {_TOT}).')
AMBANG_MASUK = _S.get('ambang_masuk', 60)
LOLOS_KNOCKOUT = 2          # nilai lolos <= 2 -> total x 0,6
FAKTOR_KNOCKOUT = 0.6

# ---------------- Bursa ----------------
AMBANG_BURSA = _S.get('ambang_bursa', 70)
KUOTA_MINGGUAN = _S.get('kuota_mingguan', 10)
TENGGAT_DEKAT_HARI = _S.get('tenggat_dekat_hari', 7)
OPSIONAL_DEKAT_HARI = TENGGAT_DEKAT_HARI
GAJI_MAKS_MINIMAL_BURSA = P.get('gaji', {}).get('maks_minimal_bursa', 0) or 0
PATOKAN_GAJI = P.get('gaji', {}).get('patokan', 0) or 0

# ---------------- Alasan gugur kategoris (dipakai Claude di penilaian.json) ----------------
ALASAN_GUGUR = [
    f'bukan bidang {BIDANG}', 'syarat knockout (pengalaman, S2, bahasa, domain)', f'lokasi di luar {NAMA_WILAYAH}',
    *[n for n, _ in SARINGAN_NILAI], 'vendor outsourcing/IT', 'gig/paruh waktu (termasuk retainer tanpa jam minimum)',
    'identitas pemberi kerja tidak disebut', 'magang/fresh graduate', f'skor <{AMBANG_MASUK}',
]

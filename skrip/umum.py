"""Fungsi bersama: unduh, bersihkan HTML, skor, mode dari lokasi, gaji, kunci duplikat."""
import re, html, subprocess, unicodedata, sys
import config as C

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def unduh(url, header=None, kode=False):
    """curl -sL; kembalikan teks (dan kode HTTP kalau kode=True)."""
    cmd = ['curl', '-sL', '-A', C.UA, '-w', '\n%{http_code}']
    for h in (header or []):
        cmd += ['-H', h]
    r = subprocess.run(cmd + [url], capture_output=True)
    t, _, c = r.stdout.decode('utf-8', 'replace').rpartition('\n')
    return (t, c) if kode else t


def teks(h):
    """HTML -> teks polos dengan baris baru di batas paragraf/daftar."""
    h = re.sub(r'<(br|/p|/li|/div|/h\d)[^>]*>', '\n', h or '', flags=re.I)
    h = re.sub(r'<li[^>]*>', '\n- ', h, flags=re.I)
    h = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    return re.sub(r'[ \t]+', ' ', re.sub(r'\n\s*\n+', '\n', h)).strip()


# ---------------- skor ----------------
def skor(s):
    """s = dict(fit, lolos, mode, emp, time) -> (total, ko)."""
    v = sum(C.BOBOT[k] * float(s[k]) for k in C.BOBOT) / 5
    ko = float(s['lolos']) <= C.LOLOS_KNOCKOUT
    if ko:
        v *= C.FAKTOR_KNOCKOUT
    v = round(v * 2) / 2
    return (int(v) if v == int(v) else v), ko


def mode_dari_lokasi(*teks_lokasi):
    t = ' '.join(x for x in teks_lokasi if x).lower()
    for nilai, pola in C.SKALA_MODE:
        if pola.search(t):
            return int(nilai) if nilai == int(nilai) else nilai
    return C.MODE_DEFAULT


def label_hasil(total, awalan='Masuk'):
    if total >= C.AMBANG_MASUK:
        return f'{awalan} {angka(total)}'
    return f'Gugur: skor <{C.AMBANG_MASUK} ({angka(total)})'


def angka(x):
    x = float(x)
    return str(int(x)) if x == int(x) else str(x)


# ---------------- gaji ----------------
def _ke_rupiah(s):
    s = s.strip().lower().replace(' ', '')
    if not s or s == 'nan':
        return None
    jt = 'jt' in s or 'juta' in s
    s = re.sub(r'[^0-9.,]', '', s)
    if not s:
        return None
    if re.fullmatch(r'\d+(\.\d+)?', s) and (jt or float(s) < 1000 or float(s) >= 100_000):   # "7.5" jt atau 6000000.0
        v = float(s)
        return int(v * 1_000_000) if v < 1000 else int(v)
    if re.fullmatch(r'\d{1,3}([.,]\d{3})+', s):          # 9.000.000 atau 9,000,000
        v = float(re.sub(r'[.,]', '', s))
    else:                                               # 7,5 (jt)
        v = float(s.replace('.', '').replace(',', '.'))
    return int(v * 1_000_000) if v < 1000 else int(v)


def parse_gaji(t):
    """Cari kisaran gaji bulanan di teks bebas. -> (min, maks) dalam rupiah, atau (None, None)."""
    t = str(t or '')
    m = re.search(r'gaji[^0-9]{0,6}([0-9][0-9.,]*)(?:\s*(?:jt|juta))?\s*[-–]\s*(?:rp\.?\s*)?([0-9][0-9.,]*|nan)', t, re.I) \
        or re.search(r'rp\.?\s*([0-9][0-9.,]*)\s*(?:jt|juta)?\s*[-–]\s*rp\.?\s*([0-9][0-9.,]*)', t, re.I)
    if m:
        a, b = _ke_rupiah(m.group(1)), _ke_rupiah(m.group(2))
        if a and a < 300_000 and b is None:      # USD atau angka aneh
            return None, None
        return a, b or a
    m = re.search(r'rp\.?\s*([0-9][0-9.,]{5,})\s*(per|/|perbulan|per month)', t, re.I)
    if m:
        a = _ke_rupiah(m.group(1))
        return a, a
    return None, None


def lolos_gaji_bursa(gmin, gmaks):
    """Saringan gaji KHUSUS Bursa. Tidak disebut -> lolos."""
    try:
        g = float(gmaks) if str(gmaks) not in ('', 'nan', 'None') else None
    except ValueError:
        g = None
    return g is None or not C.GAJI_MAKS_MINIMAL_BURSA or g >= C.GAJI_MAKS_MINIMAL_BURSA


# ---------------- kunci duplikat ----------------
POLA_ID = [
    ('js', r'jobstreet\.com/(?:id/)?job/(\d+)'),
    ('li', r'linkedin\.com/jobs/view/(?:[^/?#]*-)?(\d{8,})'),
    ('in', r'indeed\.com/.*[?&]jk=([0-9a-f]+)'),
    ('kb', r'kalibrr\.com/.*/jobs/(\d+)'),
    ('as', r'career\.astra\.co\.id/.*detail-page/(\d+)'),
    ('hi', r'himalayas\.app/companies/([^?#]+)'),
    ('dl', r'dealls\.com/loker/([^?#]+)'),
    ('kl', r'kitalulus\.com/lowongan/detail/([^?#/]+)'),
    ('gl', r'glints\.com/.*/opportunities/jobs/[^/]+/([0-9a-f-]{36})'),
]


def kunci(link='', email=''):
    """ID platform kalau ada (js:96118885, li:4495451455, ...), kalau tidak URL ternormalisasi atau email."""
    link = str(link or '').strip()
    if link.lower().startswith(('mailto:', 'email:')):
        email, link = link.split(':', 1)[1], ''
    for pre, pola in POLA_ID:
        m = re.search(pola, link, re.I)
        if m:
            return f'{pre}:{m.group(1).rstrip("/").lower()}'
    if link.startswith('http'):
        u = re.sub(r'^https?://(www\.)?', '', link.lower()).split('#')[0].rstrip('/')
        return 'url:' + u
    e = str(email or '').strip().lower() or (link.lower() if '@' in link else '')
    return ('em:' + e.replace('email:', '').strip()) if e else ''


def norm_nama(s):
    s = unicodedata.normalize('NFKD', str(s or '')).lower()
    s = re.sub(r'\(.*?\)', ' ', s)
    s = re.sub(r'\b(pt|tbk|cv|persero|indonesia|group|grup|the|inc|ltd|limited|co)\b', ' ', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def kunci_nama(perusahaan, posisi):
    """Kunci longgar perusahaan+posisi untuk menandai KEMUNGKINAN duplikat lintas platform."""
    o = norm_nama(perusahaan).split()
    p = norm_nama(posisi)
    return (o[0] if o else '') + '|' + p

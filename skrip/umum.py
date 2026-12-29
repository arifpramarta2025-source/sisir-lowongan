"""Fungsi bersama: unduh, bersihkan HTML, skor, mode dari lokasi, gaji, kunci duplikat."""
import re, html, json, subprocess, unicodedata, sys
import config as C

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
STATUS_TUTUP = re.compile(r'^(sudah tutup|tutup \(kedaluwarsa\)|kedaluwarsa)', re.I)     # isi kolom status_lowongan
BATAS_SAMBUNG, BATAS_UNDUH = '15', '60'                                                # detik


def tgl_id(d):
    return f'{d.day} {BULAN[d.month - 1]} {d.year}'


def baca_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def tulis_json(path, isi, indent=0):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(isi, f, ensure_ascii=False, indent=indent)


def argumen(doc, n=1):
    """Hentikan dengan petunjuk pemakaian (docstring skrip) kalau argumen wajibnya kurang."""
    if len(sys.argv) <= n:
        sys.exit(doc.strip())


def unduh(url, header=None, kode=False):
    """curl -sL; kembalikan teks (dan kode HTTP kalau kode=True; '000' = tidak tersambung atau kehabisan waktu)."""
    cmd = ['curl', '-sL', '--connect-timeout', BATAS_SAMBUNG, '--max-time', BATAS_UNDUH, '-A', C.UA, '-w', '\n%{http_code}']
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
_ANGKA = r'(\d[\d.,]*|nan)'
_SATUAN = r'\s*(jt|juta|rb|ribu)?(?![a-z])'
_MATA_UANG = r'(?:\b(?:rp|idr)\.?\s*)'
_ASING = r'(?:usd|sgd|eur|us\$|\$|€)'
_GAJI = r'(?:\bgaji(?![^0-9]{0,12}' + _ASING + r')[^0-9]{0,12})'
_AWAL = r'(?:\b(?:rp|idr)\.?\s*|' + _GAJI + ')'
_BUKAN = r'(?!\s*\(?\s*(?:' + _ASING + r'|(?:/|per)\s*(?:hour|jam|day|hari|year|tahun|annum)))'     # valas atau bukan bulanan
_SAMPAI = r'\s*(?:[-–—]|s/d|sampai|hingga)\s*'
_KISARAN = _ANGKA + _SATUAN + _SAMPAI + _MATA_UANG + '?' + _ANGKA + r'(?![\d.,]*\d)' + _SATUAN + _BUKAN
_PER_BULAN = r'\s*(?:/|per\s*)\s*(?:bulan|bln|month)'
POLA_KISARAN = re.compile(_AWAL + _KISARAN, re.I)
POLA_TUNGGAL = [re.compile(_MATA_UANG + _ANGKA + _SATUAN + _PER_BULAN, re.I),       # Rp 9 juta per bulan
                re.compile(_GAJI + _ANGKA + r'(?![\d.,]*\d)' + _SATUAN + _BUKAN + r'(?!\s*[-–—]\s*\d)', re.I)]     # Gaji: Rp 9.000.000
POLA_UTUH = [re.compile(r'\s*' + _MATA_UANG + '?' + _KISARAN + r'\s*', re.I),       # seluruh teks hanya berisi gaji
             re.compile(r'\s*' + _MATA_UANG + _ANGKA + _SATUAN + r'\s*', re.I)]
GAJI_MASUK_AKAL = 300_000       # di bawah ini kemungkinan USD atau angka lain


def _ke_rupiah(s, satuan=''):
    """'7,5' + 'jt' -> 7500000; '9.000.000' -> 9000000. Angka < 1000 tanpa satuan dianggap juta."""
    s = str(s or '').strip().lower().strip('.,')
    if not re.fullmatch(r'\d[\d.,]*', s):
        return None
    if re.fullmatch(r'\d{1,3}([.,]\d{3})+', s) and satuan not in ('jt', 'juta'):      # 9.000.000 atau 9,000,000
        v = float(re.sub(r'[.,]', '', s))
    elif re.fullmatch(r'\d+([.,]\d+)?', s):                                          # 7.5 | 7,5 | 6000000.0
        v = float(s.replace(',', '.'))
    else:
        return None
    if satuan in ('rb', 'ribu'):
        return int(v * 1_000)
    return int(v * 1_000_000) if v < 1000 else int(v)


def parse_gaji(t):
    """Cari kisaran gaji bulanan di teks bebas. -> (min, maks) dalam rupiah, atau (None, None)."""
    t = str(t or '')
    m = POLA_KISARAN.search(t) or POLA_UTUH[0].fullmatch(t)
    if m:
        a, sa, b, sb = (x.lower() if x else '' for x in m.groups())
        lo, hi = _ke_rupiah(a, sa or sb), _ke_rupiah(b, sb or sa)                     # "7 - 10 jt": satuan berlaku untuk keduanya
    else:
        m = POLA_TUNGGAL[0].search(t) or POLA_TUNGGAL[1].search(t) or POLA_UTUH[1].fullmatch(t)
        if not m:
            return None, None
        lo = hi = _ke_rupiah(m.group(1), (m.group(2) or '').lower())
    hi = hi or lo
    if not hi or hi < GAJI_MASUK_AKAL:
        return None, None
    return lo, hi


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

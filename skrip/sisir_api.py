"""Sisir sumber yang bisa diambil tanpa login dan tanpa browser.

Pemakaian:
  python skrip/sisir_api.py SEJAK [sumber ...]
  SEJAK = YYYY-MM-DD (hanya iklan yang diposting sejak tanggal ini)
  sumber = kalibrr himalayas dealls kitalulus devjobs indeed linkedin  (kosong = semua)

Keluaran: sisir/YYYYMMDD/mentah_<sumber>.json, baris seragam:
  sumber, judul, perusahaan, lokasi, tanggal, link, gaji, deskripsi, extra
Permintaan yang gagal dicatat dan dirangkum di akhir, supaya sumber yang error tidak terbaca sebagai "0 iklan".
Jobstreet dan portal Astra butuh browser (lihat skrip/browser/ dan README).
"""
import sys, os, json, re, time, datetime as dt, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

if len(sys.argv) < 2 or not re.fullmatch(r'20\d\d-\d\d-\d\d', sys.argv[1]):
    sys.exit(__doc__.strip())
SEJAK = sys.argv[1]
PILIH = sys.argv[2:] or ['kalibrr', 'himalayas', 'dealls', 'kitalulus', 'devjobs', 'indeed', 'linkedin']
OUT = os.path.join(C.SISIR, dt.date.today().strftime('%Y%m%d'))
os.makedirs(OUT, exist_ok=True)
GAGAL = {}              # sumber -> daftar keterangan permintaan yang gagal


def catat_gagal(sumber, ket):
    GAGAL.setdefault(sumber, []).append(ket)
    print(f'  GAGAL {sumber}: {ket}', flush=True)


def unduh(sumber, url, ket, header=None, boleh_404=False):
    """Isi halaman, atau None (dan tercatat gagal) kalau HTTP bukan 200.
    boleh_404: 404 wajar (halaman terakhir sudah lewat, atau iklan sudah dihapus), jadi tidak dihitung gagal."""
    t, kode = U.unduh(url, header, kode=True)
    if kode != '200':
        if not (boleh_404 and kode == '404'):
            catat_gagal(sumber, f'{ket} (HTTP {kode})')
        return None
    return t


def unduh_json(sumber, url, ket, header=None):
    t = unduh(sumber, url, ket, header)
    if t is None:
        return None
    try:
        return json.loads(t)
    except ValueError:
        catat_gagal(sumber, f'{ket} (balasan bukan JSON)')
        return None


def baris(sumber, judul, perusahaan, lokasi, tanggal, link, gaji='', deskripsi='', extra=''):
    return dict(sumber=sumber, judul=str(judul or ''), perusahaan=str(perusahaan or ''), lokasi=str(lokasi or ''),
                tanggal=str(tanggal or '')[:10], link=link, gaji=str(gaji or ''), deskripsi=U.teks(str(deskripsi or ''))[:4000], extra=extra)


def simpan(nama, rows):
    U.tulis_json(os.path.join(OUT, f'mentah_{nama}.json'), rows)
    print(f'{nama}: {len(rows)} iklan sejak {SEJAK}' + (' (TIDAK LENGKAP)' if GAGAL.get(nama) else ''), flush=True)


def kalibrr():
    rows, seen = [], set()
    for kw in C.KATA_KUNCI:
        for off in range(0, 500, 100):
            u = 'https://www.kalibrr.com/kjs/job_board/search?' + urllib.parse.urlencode(dict(limit=100, offset=off, sort='Freshness', text=kw))
            isi = unduh_json('kalibrr', u, f'{kw}, mulai {off}')
            if isi is None:
                break
            jobs = isi.get('jobs', [])
            for j in jobs:
                tgl = (j.get('activation_date') or '')[:10]
                if tgl < SEJAK or j['id'] in seen:
                    continue
                seen.add(j['id'])
                co = j.get('company') or {}
                loc = json.dumps(j.get('google_location') or {}, ensure_ascii=False)
                kota = ', '.join(re.findall(r'"(?:city|region)":\s*"([^"]+)"', loc)) or loc[:80]
                gaji = f"{j.get('base_salary')}-{j.get('maximum_salary')}" if j.get('base_salary') else ''
                rows.append(baris('Kalibrr', j['name'], j.get('company_name'), kota, tgl,
                                  f"https://www.kalibrr.com/c/{co.get('code')}/jobs/{j['id']}/{j.get('slug', '')}", gaji,
                                  (j.get('description') or '') + '\nKualifikasi:\n' + (j.get('qualifications') or ''),
                                  f"tutup {(j.get('application_end_date') or '')[:10]}" + (' WFH' if j.get('is_work_from_home') else '') + (' hybrid' if j.get('is_hybrid') else '')))
            if not jobs or min((j.get('activation_date') or '9')[:10] for j in jobs) < SEJAK:
                break
            time.sleep(1)
    simpan('kalibrr', rows)


def himalayas():
    rows, seen = [], set()
    batas = dt.datetime.fromisoformat(SEJAK).timestamp()
    for kw in C.KATA_KUNCI:
        for page in range(1, 6):
            u = f'https://himalayas.app/jobs/api/search?q={urllib.parse.quote(kw)}&country=Indonesia&sort=recent&page={page}'
            isi = unduh_json('himalayas', u, f'{kw}, halaman {page}')
            if isi is None:
                break
            jobs = isi.get('jobs', [])
            for j in jobs:
                if float(j.get('pubDate') or 0) < batas or j['guid'] in seen:
                    continue
                seen.add(j['guid'])
                neg = j.get('locationRestrictions') or []
                if len(neg) > 8:            # terbuka untuk banyak negara -> persaingan global, lewati
                    continue
                gaji = f"{j.get('minSalary')}-{j.get('maxSalary')} {j.get('currency')}/{j.get('salaryPeriod')}" if j.get('minSalary') else ''
                rows.append(baris('Himalayas', j['title'], j.get('companyName'), 'Remote: ' + ', '.join(neg),
                                  dt.datetime.fromtimestamp(float(j['pubDate'])).date(), j['guid'], gaji, j.get('description'),
                                  f"{j.get('employmentType')} {j.get('seniority')}"))
            if not jobs or float(jobs[-1].get('pubDate') or 0) < batas:
                break
            time.sleep(1)
    simpan('himalayas', rows)


def dealls():
    rows, seen = [], set()
    H = ['Origin: https://dealls.com']
    for kw in C.KATA_KUNCI:
        for page in range(1, 4):
            u = ('https://api.sejutacita.id/v1/explore-job/job?' + urllib.parse.urlencode(dict(page=page, limit=30, search=kw, published='true',
                 status='active', sortParam='publishedAt', sortBy='desc')))
            isi = unduh_json('dealls', u, f'{kw}, halaman {page}', H)
            if isi is None:
                break
            docs = (isi.get('data') or {}).get('docs', [])
            for d in docs:
                tgl = (d.get('publishedAt') or '')[:10]
                if tgl < SEJAK or d['id'] in seen:
                    continue
                seen.add(d['id'])
                co = d.get('company') or {}
                rows.append(baris('Dealls', d.get('role'), co.get('name'), (d.get('city') or {}).get('name'), tgl,
                                  f"https://dealls.com/loker/{d['slug']}~{co.get('slug')}", json.dumps(d.get('salaryRange'), ensure_ascii=False) if d.get('salaryRange') else '', '',
                                  f"{d.get('workplaceType')} {d.get('employmentTypes')}"))
            if not docs or (docs[-1].get('publishedAt') or '')[:10] < SEJAK:
                break
            time.sleep(1)
    simpan('dealls', rows)


def kitalulus():
    rows, links = [], {}
    for kw in C.KATA_KUNCI:
        for page in (1, 2, 3):
            param = {'keyword': kw} | ({'page': page} if page > 1 else {})
            t = unduh('kitalulus', 'https://www.kitalulus.com/lowongan/cari?' + urllib.parse.urlencode(param), f'{kw}, halaman {page}', boleh_404=page > 1)
            if t is None:
                break
            L = set(re.findall(r'href="(/lowongan/detail/[^"#?]+)"', t))
            new = L - set(links)
            for l in L:
                links.setdefault(l, kw)
            if not new:
                break
            time.sleep(1)
    for l in links:
        t = unduh('kitalulus', 'https://www.kitalulus.com' + l, l, boleh_404=True)
        if t is None:
            continue
        for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
            try:
                j = json.loads(m)
            except ValueError:
                continue
            if not (isinstance(j, dict) and j.get('@type') == 'JobPosting') or (j.get('datePosted') or '')[:10] < SEJAK:
                continue
            loc = j.get('jobLocation') or {}
            loc = loc[0] if isinstance(loc, list) and loc else loc
            adr = (loc.get('address') or {}) if isinstance(loc, dict) else {}
            v = ((j.get('baseSalary') or {}).get('value') or {}) if isinstance(j.get('baseSalary'), dict) else {}
            rows.append(baris('Kitalulus', j.get('title'), (j.get('hiringOrganization') or {}).get('name'),
                              ', '.join(x for x in [adr.get('addressLocality'), adr.get('addressRegion')] if x), j.get('datePosted'),
                              'https://www.kitalulus.com' + l, f"{v.get('minValue')}-{v.get('maxValue')}" if v else '', j.get('description'),
                              f"tutup {(j.get('validThrough') or '')[:10]} {j.get('employmentType')}"))
        time.sleep(0.8)
    simpan('kitalulus', rows)


def devjobs():
    from email.utils import parsedate_to_datetime
    rows = []
    for page in range(1, 15):
        t = unduh('devjobs', 'https://devjobsindo.org/ngo-jobs/feed/' + (f'?paged={page}' if page > 1 else ''), f'halaman {page}',
                  boleh_404=page > 1)
        if t is None:
            break
        items = re.findall(r'<item>(.*?)</item>', t, re.S)
        stop = False
        for it in items:
            g = lambda tag: (re.search('<' + tag + r'>(.*?)</' + tag + '>', it, re.S) or [None, ''])[1]
            tgl = parsedate_to_datetime(g('pubDate')).date().isoformat()
            if tgl < SEJAK:
                stop = True
                continue
            isi = re.sub(r'<!\[CDATA\[|\]\]>', '', g('content:encoded') or g('description'))
            rows.append(baris('devjobsindo', U.teks(g('title')), '(lihat deskripsi)', '', tgl, U.teks(g('link')), '', isi,
                              ', '.join(U.teks(c) for c in re.findall(r'<category>(.*?)</category>', it, re.S))))
        if stop or not items:
            break
        time.sleep(1.5)
    simpan('devjobs', rows)


def jobspy(site):
    """Indeed: kota di profil (pencarian.lokasi_portal) + remote Indonesia. LinkedIn: kota pertama. Butuh python-jobspy."""
    from jobspy import scrape_jobs
    jam = max(24, int((dt.datetime.now() - dt.datetime.fromisoformat(SEJAK)).total_seconds() // 3600))
    rows, seen = [], set()
    def run(**kw):
        for coba in range(2):
            try:
                return scrape_jobs(**kw)
            except Exception as e:
                print('  error', kw.get('search_term'), str(e)[:120], flush=True)
                if coba == 0 and ('403' in str(e) or '429' in str(e)):
                    time.sleep(60)
        catat_gagal(site, f"{kw.get('search_term')}, {kw.get('location')}")
        return None
    for k in C.KATA_KUNCI:
        if site == 'indeed':
            panggil = [dict(location=l, hours_old=jam) for l in C.LOKASI_PORTAL] + [dict(location='Indonesia', is_remote=True)]
            for p in panggil:
                df = run(site_name=['indeed'], search_term=k, country_indeed='Indonesia', fetch_description=True, results_wanted=50, **p)
                if df is not None:
                    _tambah(rows, seen, df, 'Indeed (JobSpy)')
                time.sleep(4)
        else:
            df = run(site_name=['linkedin'], search_term=k, location=C.LOKASI_PORTAL[0] + ', Indonesia', results_wanted=30, hours_old=jam,
                     linkedin_fetch_description=True)
            if df is not None:
                _tambah(rows, seen, df, 'LinkedIn (JobSpy)')
            time.sleep(6)
    simpan(site, rows)


def _tambah(rows, seen, df, label):
    for _, r in df.iterrows():
        u = str(r['job_url']).split('?')[0] if 'linkedin' in str(r['job_url']) else str(r['job_url'])
        tgl = str(r.get('date_posted') or '')[:10]
        if u in seen or (tgl and tgl != 'nan' and tgl < SEJAK):
            continue
        seen.add(u)
        g = '' if str(r.get('min_amount')) == 'nan' else f"{r.get('min_amount')}-{r.get('max_amount')} {r.get('interval')}"
        rows.append(baris(label, r['title'], r['company'], r.get('location', ''), tgl, u, g,
                          '' if str(r.get('description')) == 'nan' else r.get('description'), 'remote' if r.get('is_remote') is True else ''))


SUMBER = {'kalibrr': kalibrr, 'himalayas': himalayas, 'dealls': dealls, 'kitalulus': kitalulus, 'devjobs': devjobs,
          'indeed': lambda: jobspy('indeed'), 'linkedin': lambda: jobspy('linkedin')}

for s in PILIH:
    if s not in SUMBER:
        catat_gagal(s, 'nama sumber tidak dikenal; pilihan: ' + ' '.join(SUMBER))
        continue
    try:
        SUMBER[s]()
    except Exception as e:                  # satu sumber rusak tidak boleh menghentikan sumber lain
        catat_gagal(s, f'berhenti di tengah jalan: {e!r}')

if GAGAL:
    print('\nTIDAK LENGKAP, sebutkan di laporan:')
    for s, ket in GAGAL.items():
        print(f'  {s}: {len(ket)} permintaan gagal, mis. {ket[0]}')

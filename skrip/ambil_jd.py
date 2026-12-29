"""Ambil JD lengkap + status buka/tutup untuk satu daftar lowongan.

Pemakaian:
  python skrip/ambil_jd.py sisir/YYYYMMDD/kandidat.csv      -> sisir/YYYYMMDD/jd.json
Dipakai juga oleh cek_tutup.py (fungsi `ambil`).

Platform yang didukung tanpa login: Jobstreet (/job/ID), LinkedIn (guest API), Kalibrr, Dealls, Kitalulus,
Himalayas, devjobsindo, portal Astra (hanya status). Lainnya: teks dari kolom deskripsi mentah.
"""
import sys, os, re, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umum as U

TUTUP = re.compile(r'kedaluwarsa|no longer advertised|tidak diiklankan|no longer accepting|this job has expired|lowongan (ini )?(sudah )?(ditutup|tidak tersedia)|job is closed|closed-job', re.I)


def ambil(link):
    """-> dict(status: buka/tutup/tidak bisa dicek, kode, text, judul, lokasi, tipe, gaji)."""
    k = U.kunci(link)
    out = dict(status='tidak bisa dicek', kode='', text='', judul='', lokasi='', tipe='', gaji='')
    if not k or k.startswith('em:') or 'threads.com' in link or 'instagram.com' in link or 'bit.ly' in link:
        return out
    pre, idx = k.split(':', 1)
    if pre == 'gl':                     # halaman Glints memuat teks yang mirip tanda tutup -> sering salah baca; cek di browser
        out['status'] = 'tidak bisa dicek (Glints: cek di browser)'
        return out
    if pre == 'li':
        for _ in range(3):
            h, c = U.unduh('https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/' + idx, kode=True)
            if c != '429': break
            time.sleep(30)
        m = re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', h, re.S)
        out.update(kode=c, text=U.teks(m.group(1)) if m else '',
                   tipe=' | '.join(U.teks(x) for x in re.findall(r'description__job-criteria-item[^>]*>(.*?)</li>', h, re.S)))
        out['status'] = 'tutup' if (c == '404' or 'closed-job' in h or TUTUP.search(h)) else ('buka' if c == '200' else 'tidak bisa dicek')
        return out
    h, c = U.unduh(link, kode=True)
    out['kode'] = c
    if pre == 'js':
        m = re.search(r'data-automation="jobAdDetails"(.*?)data-automation="(?:company-profile|jdv-badges-section|Language|footer)', h, re.S)
        blok = lambda a: U.teks((re.search(r'data-automation="' + a + r'"[^>]*>(.*?)</(?:div|span|h1|a)>', h, re.S) or [None, ''])[1])
        out.update(text=U.teks(m.group(1)) if m else '', judul=blok('job-detail-title'), lokasi=blok('job-detail-location'),
                   tipe=blok('job-detail-work-type'), gaji=blok('job-detail-salary'))
    elif pre == 'kb':
        for key in ['description', 'qualifications']:
            m = re.search('"' + key + r'":"((?:[^"\\]|\\.)*)"', h)
            if m: out['text'] += U.teks(json.loads('"' + m.group(1) + '"')) + '\n'
        e = re.search(r'"application_end_date":"([0-9-]{10})', h)
        if e and e.group(1) < time.strftime('%Y-%m-%d'): out['status'] = 'tutup'
    elif pre == 'dl':
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
        if m:
            def cari(o):
                if isinstance(o, dict):
                    if isinstance(o.get('requirements'), str) or isinstance(o.get('responsibilities'), str):
                        return o
                    for v in o.values():
                        r = cari(v)
                        if r: return r
                elif isinstance(o, list):
                    for v in o:
                        r = cari(v)
                        if r: return r
            o = cari(json.loads(m.group(1))) or {}
            out['text'] = U.teks((o.get('responsibilities') or '') + '\nKualifikasi:\n' + (o.get('requirements') or ''))
    elif pre in ('kl', 'hi') or 'devjobsindo' in link:
        for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S):
            try:
                j = json.loads(m)
            except Exception:
                continue
            if isinstance(j, dict) and j.get('@type') == 'JobPosting':
                out['text'] = U.teks(j.get('description'))
                vt = (j.get('validThrough') or '')[:10]
                if vt and vt < time.strftime('%Y-%m-%d'): out['status'] = 'tutup'
        if not out['text']:
            m = re.search(r'<(?:article|main)[^>]*>(.*?)</(?:article|main)>', h, re.S)
            out['text'] = U.teks(m.group(1))[:8000] if m else ''
    if out['status'] != 'tutup':
        if c == '404' or TUTUP.search(h):
            out['status'] = 'tutup'
        elif c == '200':
            out['status'] = 'buka'
    return out


if __name__ == '__main__':
    import pandas as pd
    U.argumen(__doc__)
    f = sys.argv[1]
    K = pd.read_csv(f, keep_default_na=False)
    hasil = {}
    for r in K.itertuples():
        if not getattr(r, 'judul', ''):          # kandidat.csv kosong
            continue
        x = ambil(r.link)
        if not x['text']:
            x['text'] = U.teks(getattr(r, 'deskripsi', ''))
        hasil[r.link or 'tanpa tautan: ' + r.kunci_nama] = x
        print(x['status'], x['kode'], len(x['text']), r.judul[:50], '|', r.perusahaan[:30], flush=True)
        if r.link:
            time.sleep(7 if 'linkedin' in r.link else 1.5)
    U.tulis_json(os.path.join(os.path.dirname(f), 'jd.json'), hasil)
    print('SELESAI', len(hasil))

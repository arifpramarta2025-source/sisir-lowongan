"""Tes otomatis tanpa internet. Jalankan dari akar repo:  python -m unittest discover tests

Semua tes berjalan di salinan sementara dengan data buatan, jadi profil dan tabel milikmu tidak tersentuh.
"""
import csv, json, os, shutil, subprocess, sys, tempfile, unittest

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix='sisir-uji-')


def J(*p):
    return os.path.join(TMP, *p)


def jalankan(skrip, *arg):
    r = subprocess.run([sys.executable, J('skrip', skrip), *arg], cwd=TMP, capture_output=True, text=True, encoding='utf-8',
                       env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PYTHONDONTWRITEBYTECODE': '1'})
    return r.returncode, r.stdout + r.stderr


def tulis(rel, isi):
    os.makedirs(os.path.dirname(J(rel)), exist_ok=True)
    with open(J(rel), 'w', encoding='utf-8') as f:
        json.dump(isi, f, ensure_ascii=False)


def baca_csv(rel):
    with open(J(rel), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def setUpModule():
    for d in ['skrip', 'bursa']:
        shutil.copytree(os.path.join(AKAR, d), J(d), ignore=shutil.ignore_patterns('__pycache__', 'index.html', '*.json', '*.csv'))
    for f in ['profil.contoh.json', 'PROFIL-CV.contoh.md', 'sumber.contoh.md']:
        shutil.copy(os.path.join(AKAR, f), TMP)
    global KODE_SEBELUM_SIAP, U
    jalankan('mulai.py')
    KODE_SEBELUM_SIAP = jalankan('bangun_bursa.py')[0]
    with open(J('profil.contoh.json'), encoding='utf-8') as f:
        profil = json.load(f)
    tulis('profil.json', {**profil, 'profil_selesai': True})
    with open(J('PROFIL-CV.md'), 'w', encoding='utf-8') as f:
        f.write('# Profil uji\n')
    sys.dont_write_bytecode = True
    sys.path.insert(0, J('skrip'))
    import umum as U


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


def iklan(judul, perusahaan, link='', lokasi='Jakarta Selatan', extra=''):
    return dict(sumber='Uji', judul=judul, perusahaan=perusahaan, lokasi=lokasi, tanggal='2026-12-28', link=link, gaji='',
                deskripsi='Isi iklan', extra=extra)


class Gaji(unittest.TestCase):
    def test_terbaca(self):
        jt = 1_000_000
        for teks, harap in {
            'Rp 10.000.000 – Rp 12.000.000': (10 * jt, 12 * jt),
            'Rp 7 - 10 jt': (7 * jt, 10 * jt),
            'Rp 7 jt – Rp 10 jt': (7 * jt, 10 * jt),
            'Gaji 7,5 - 9 jt': (7.5 * jt, 9 * jt),
            'Lokasi: Jakarta; Gaji Rp 8,5 juta - Rp 9 juta': (8.5 * jt, 9 * jt),
            'IDR 8,000,000 - 10,000,000': (8 * jt, 10 * jt),
            'Rp 7000000 - Rp 10000000': (7 * jt, 10 * jt),
            '8000000-10000000': (8 * jt, 10 * jt),
            '8000000.0-10000000.0': (8 * jt, 10 * jt),
            'Rp 9 juta per bulan': (9 * jt, 9 * jt),
            'Rp 9.000.000/bulan': (9 * jt, 9 * jt),
            'Rp 9.000.000': (9 * jt, 9 * jt),
            'Gaji: Rp 9.000.000, WFO': (9 * jt, 9 * jt),
            'Rp 800 - 900 ribu': (800_000, 900_000),
            'gaji pokok IDR 170 juta per tahun (±Rp14,2 jt/bulan)': (14.2 * jt, 14.2 * jt),
        }.items():
            with self.subTest(teks):
                self.assertEqual(U.parse_gaji(teks), harap)

    def test_bukan_gaji(self):
        for teks in ['', None, 'tidak disebut', 'Pengalaman 3 - 5 tahun', 'USD 1,000 - 2,000', 'Gaji kompetitif, 5 hari kerja',
                     'Mengelola omzet Rp 5 miliar', 'Mengelola dana Rp 500 juta', 'Rp 5.000 - Rp 7.000',
                     'gaji: 80-170 USD/hourly', 'gaji: $15 – $20 per month (USD)', 'Gaji: USD 80 - 170', 'Rp 400.000 - 500.000 per hari']:
            with self.subTest(teks):
                self.assertEqual(U.parse_gaji(teks), (None, None))


class SkorDanKunci(unittest.TestCase):
    def test_skor(self):
        self.assertEqual(U.skor(dict(fit=5, lolos=5, mode=5, emp=5, time=5)), (100, False))
        self.assertEqual(U.skor(dict(fit=5, lolos=2, mode=5, emp=5, time=5)), (53, True))      # knockout: 88 x 0,6

    def test_kunci(self):
        self.assertEqual(U.kunci('https://id.jobstreet.com/id/job/123?x=1'), 'js:123')
        self.assertEqual(U.kunci('https://www.linkedin.com/jobs/view/data-analyst-at-x-4499305903/?trk=a'), 'li:4499305903')
        self.assertEqual(U.kunci('mailto:HR@contoh.id'), 'em:hr@contoh.id')
        self.assertEqual(U.kunci(''), '')

    def test_unduh_punya_batas_waktu(self):
        U.BATAS_SAMBUNG, U.BATAS_UNDUH = '1', '2'
        self.assertEqual(U.unduh('http://10.255.255.1/', kode=True)[1], '000')


class Alur(unittest.TestCase):
    def test_1_profil_contoh_ditolak(self):
        self.assertNotEqual(KODE_SEBELUM_SIAP, 0)

    def test_2_data_kosong_memberi_pesan_jelas(self):
        tulis('sisir/kosong/mentah_uji.json', [])
        for skrip, arg, pesan in [('gabung.py', ['sisir/kosong'], 'Tidak ada iklan'), ('cek_tutup.py', [], 'Tidak ada lowongan'),
                                  ('gabung.py', [], 'Pemakaian'), ('ambil_jd.py', [], 'Pemakaian'), ('tambah_tabel.py', [], 'Pemakaian'),
                                  ('sisir_api.py', [], 'Pemakaian'), ('sisir_glints.py', [], 'Pemakaian')]:
            with self.subTest(skrip=skrip, arg=arg):
                keluaran = jalankan(skrip, *arg)[1]
                self.assertIn(pesan, keluaran)
                self.assertNotIn('Traceback', keluaran)

    def test_3_gabung(self):
        tulis('sisir/a/mentah_uji.json', [
            iklan('Data Analyst', 'PT Satu', 'https://id.jobstreet.com/id/job/1'),
            iklan('Data Analyst', 'PT Satu', 'https://id.jobstreet.com/id/job/1'),
            iklan('Research Analyst', 'PT Dua'), iklan('Statistician', 'PT Tiga'),
            iklan('Data Engineer', 'PT Empat', 'https://x.id/4'), iklan('Data Analyst', 'Bank Lima', 'https://x.id/5'),
            iklan('Data Analyst', 'PT Enam', 'https://x.id/6', 'Surabaya'),
            iklan('Data Analyst', 'PT Tujuh', 'https://x.id/7', 'Surabaya', 'remote')])
        kode, keluaran = jalankan('gabung.py', 'sisir/a')
        self.assertEqual(kode, 0, keluaran)
        self.assertEqual([r['perusahaan'] for r in baca_csv('sisir/a/kandidat.csv')], ['PT Satu', 'PT Dua', 'PT Tiga', 'PT Tujuh'])
        self.assertEqual([r['perusahaan'] for r in baca_csv('sisir/a/gugur_awal.csv')], ['PT Empat', 'Bank Lima', 'PT Enam'])
        self.assertIn('2 kandidat tanpa tautan', keluaran)

    def test_4_tabel_dan_bursa(self):
        kartu = dict(pos='Data Analyst', org='PT Satu', tipe='Swasta', lok='Jaksel', mode='Onsite', kontrak='-', deadline='-',
                     alasan='a', gap='g', aksi='k')
        nilai = dict(sumber='Uji', lokasi='Jakarta Selatan', status_lowongan='Buka per 28 Des 2026', s=dict(fit=4, lolos=4, emp=4, time=4))
        tulis('sisir/a/penilaian.json', [
            dict(nilai, link='https://id.jobstreet.com/id/job/1', lowongan='Data Analyst', perusahaan='PT Satu', gaji='Rp 10 - 12 jt', bursa=kartu),
            dict(nilai, link='https://x.id/8', lowongan='Data Analyst', perusahaan='PT Murah', gaji='Rp 5 - 6 jt', bursa=kartu),
            dict(nilai, lowongan='Statistician', perusahaan='PT Tiga', bursa=kartu)])
        for ulang in range(2):                  # dijalankan dua kali: tidak boleh ada baris ganda
            kode, keluaran = jalankan('tambah_tabel.py', 'sisir/a/penilaian.json')
            self.assertEqual(kode, 0, keluaran)
        self.assertEqual([(r['perusahaan'], r['gaji_maks']) for r in baca_csv('data/tabel_kualifikasi.csv')],
                         [('PT Satu', '12000000'), ('PT Murah', '6000000')])
        self.assertEqual([r['perusahaan'] for r in baca_csv('data/tanpa_tautan.csv')], ['PT Tiga'])
        kode, keluaran = jalankan('bangun_bursa.py')
        self.assertEqual(kode, 0, keluaran)
        self.assertIn('Bursa: 1 lowongan', keluaran)       # PT Murah tersaring batas gaji
        kode, keluaran = jalankan('buat_xlsx.py')
        self.assertEqual(kode, 0, keluaran)

    def test_5_sumber_gagal_dilaporkan(self):
        # curl palsu lewat proxy yang tidak ada: semua permintaan gagal, dan itu harus terlihat
        lama = {k: os.environ.get(k) for k in ('https_proxy', 'http_proxy')}
        os.environ.update(https_proxy='http://127.0.0.1:9', http_proxy='http://127.0.0.1:9')
        try:
            keluaran = jalankan('sisir_api.py', '2026-12-28', 'devjobs', 'tidakada')[1]
        finally:
            for k, v in lama.items():
                os.environ.pop(k) if v is None else os.environ.update({k: v})
        self.assertIn('devjobs: 0 iklan sejak 2026-12-28 (TIDAK LENGKAP)', keluaran)
        self.assertIn('nama sumber tidak dikenal', keluaran)


if __name__ == '__main__':
    unittest.main()

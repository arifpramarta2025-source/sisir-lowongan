"""Bangun halaman Bursa dari tabel kualifikasi (+ teks manual) -> bursa/index.html

Pemakaian:  python skrip/bangun_bursa.py [YYYY-MM-DD]
Tanggal default = hari ini. Halaman ini lalu diterbitkan ke artefak dengan publish_files (lihat README).

Aturan masuk Bursa (semua harus terpenuhi):
  1. hasil di tabel diawali "Masuk" dan skor >= config.AMBANG_BURSA (70; tabel sendiri tetap memakai 60)
  2. dilamar == "tidak"
  3. status tidak "Sudah tutup"/"Tutup (kedaluwarsa)" dan tenggat belum lewat
  4. gaji: batas atas >= config.GAJI_MAKS_MINIMAL_BURSA, atau tidak disebut
  5. punya teks di data/bursa_teks.json (kalau belum, dicatat di bursa/perlu_teks.csv)
Urutan apply: "pilihan": true di bursa_teks.json (dipilih pengguna) -> tenggat <= 7 hari (non-opsional) urut skor
-> opsional tenggat <= 7 hari -> sisanya skor tertinggi.
"formalitas": true di bursa_teks.json = lowongan itu tidak ikut didahulukan karena tenggatnya dekat (skor tetap).
config.KUOTA_MINGGUAN teratas ditandai minggu=True ("Minggu ini"); sisanya tampil di bagian "Cadangan" yang dilipat.
"""
import sys, os, json, re, datetime as dt
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C, umum as U

HARI = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
tgl_id = lambda d: f'{d.day} {BULAN[d.month - 1]} {d.year}'

A = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
TEKS = json.load(open(C.TEKS_BURSA, encoding='utf-8'))
META = json.load(open(C.META_BURSA, encoding='utf-8'))
KIRIM = json.load(open(C.TERKIRIM, encoding='utf-8'))
TUTUP = re.compile(r'^(sudah tutup|tutup \(kedaluwarsa\)|kedaluwarsa)', re.I)


def tenggat_iso(r, t):
    for v in (t.get('iso') if t else None, r.tenggat):
        if v and re.fullmatch(r'20\d\d-\d\d-\d\d', str(v)):
            return v
    return None


items, perlu, keluar = [], [], []
for r in A.itertuples():
    if not r.hasil.startswith('Masuk'):
        continue
    if r.dilamar != 'tidak':
        keluar.append((r.kunci, 'sudah dilamar')); continue
    if TUTUP.search(r.status_lowongan):
        keluar.append((r.kunci, 'sudah tutup')); continue
    if not U.lolos_gaji_bursa(r.gaji_min, r.gaji_maks):
        keluar.append((r.kunci, f'gaji maks {r.gaji_maks}')); continue
    t = TEKS.get(r.kunci)
    iso = tenggat_iso(r, t)
    if iso and dt.date.fromisoformat(iso) < HARI:
        keluar.append((r.kunci, 'tenggat lewat')); continue
    if not t:
        perlu.append(dict(kunci=r.kunci, lowongan=r.lowongan, perusahaan=r.perusahaan, hasil=r.hasil, link=r.link)); continue
    try:
        s = {k: float(getattr(r, 's_' + k)) for k in C.BOBOT}
    except ValueError:                       # baris skala lama: pakai komponen manual Bursa
        s = t['s_manual']
    s = {k: (int(v) if float(v) == int(float(v)) else float(v)) for k, v in s.items()}
    total, ko = U.skor(s)
    if total < C.AMBANG_BURSA:
        keluar.append((r.kunci, f'skor {total} < {C.AMBANG_BURSA}')); continue
    it ={k: t[k] for k in ['pos', 'org', 'tipe', 'lok', 'mode', 'kontrak', 'deadline']}
    it.update(iso=iso, link=t['link'], email=t['email'], subj=t['subj'], s=s, total=float(total), ko=ko, wfh=t['wfh'],
              alasan=t['alasan'], gap=t['gap'], aksi=t['aksi'], kunci=r.kunci)
    if t.get('opsional'):
        it['opsional'] = True
    if t.get('formalitas'):                  # dianggap formalitas oleh pengguna: tidak didahulukan karena tenggat
        it['formalitas'] = True
    if t.get('pilihan'):                     # ditandai pengguna sendiri: selalu masuk "minggu ini", paling atas
        it['pilihan'] = True
    items.append(it)


def esc_html(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def judul_tab():
    return f'Bursa Lowongan {C.NAMA}'.strip()


def judul_halaman():
    return f'Lowongan yang cocok untuk mulai {C.TARGET_MULAI}' if C.TARGET_MULAI else 'Lowongan yang cocok'


def metode():
    """Isi bagian 'Cara skor dihitung' dari profil.json + PROFIL.md (ringkasan)."""
    b = C.BOBOT
    skala = ' · '.join(f"{v:g}: {', '.join(k['kata'][:4])}" for v, k in
                       ((float(x['nilai']), x) for x in C.P['lokasi']['skala_mode']))
    rows = [('Fit', b['fit'], 'Kemiripan tugas dengan pengalaman dan portofolio di profil.'),
            ('Lolos syarat', b['lolos'], '5 = semua syarat wajib terpenuhi. ≤2 = ada syarat wajib yang hampir pasti tidak terpenuhi; skor akhir dikali 0,6.'),
            ('Mode', b['mode'], skala),
            ('Pemberi kerja', b['emp'], 'Reputasi dan kestabilan pemberi kerja menurut preferensi di profil.'),
            ('Timing', b['time'], 'Tenggat cukup, waktu mulai dan lama kontrak sesuai target.')]
    g = (f'Lowongan masuk Bursa kalau batas atas gajinya ≥ Rp{C.GAJI_MAKS_MINIMAL_BURSA / 1_000_000:g} jt atau gajinya tidak disebut. '
         if C.GAJI_MAKS_MINIMAL_BURSA else '')
    teks = (f'Skor tidak memasukkan besaran gaji. {g}Bursa hanya menampilkan lowongan berskor ≥{C.AMBANG_BURSA} '
            f'(tabel kualifikasi mencatat semua yang ≥{C.AMBANG_MASUK}). Urutan apply: lowongan yang kamu tandai pilihan, '
            f'lalu tenggat ≤{C.TENGGAT_DEKAT_HARI} hari, lalu skor tertinggi. {C.KUOTA_MINGGUAN} teratas menjadi "Lowongan minggu ini"; sisanya cadangan.')
    return dict(baris=[(n, w, t) for n, w, t in rows], teks=teks)


def urut(it):
    if it.get('pilihan'):
        return (-1, 0, -it['total'])
    if it.get('formalitas'):
        return (2, 0, -it['total'])
    sisa = (dt.date.fromisoformat(it['iso']) - HARI).days if it['iso'] else None
    if sisa is not None and not it.get('opsional') and sisa <= C.TENGGAT_DEKAT_HARI:
        return (0, -it['total'], sisa)          # tenggat dekat: didahulukan, di dalamnya urut skor
    if sisa is not None and it.get('opsional') and sisa <= C.OPSIONAL_DEKAT_HARI:
        return (1, sisa, -it['total'])
    return (2, 0, -it['total'])


items.sort(key=urut)
for n, it in enumerate(items):
    it['minggu'] = n < C.KUOTA_MINGGUAN
n_kel = sum(1 for s in META['src'] if not s[0].lower().startswith('belum tercakup'))
n_bawah = sum(1 for k, a in keluar if a.startswith('skor '))
CATATAN_GAJI = (f'Lowongan dengan gaji maks di bawah Rp{C.GAJI_MAKS_MINIMAL_BURSA / 1_000_000:g} jt tidak ditampilkan. '
                if C.GAJI_MAKS_MINIMAL_BURSA else '')
sub = (f'<b>{min(len(items), C.KUOTA_MINGGUAN)} lowongan untuk minggu ini</b>, ditambah {max(len(items) - C.KUOTA_MINGGUAN, 0)} cadangan '
       f'(semuanya skor ≥{C.AMBANG_BURSA}), per {tgl_id(HARI)}, disaring dari {n_kel} kelompok sumber (lihat di bawah). '
       f'{n_bawah} lowongan lain berskor {C.AMBANG_MASUK}–{C.AMBANG_BURSA - 0.5:g} tetap tercatat di tabel kualifikasi, tidak ditampilkan di sini. '
       f'Urutan <b>#1, #2, dst. adalah urutan apply</b>: lowongan pilihanmu dulu, lalu tenggat ≤{C.TENGGAT_DEKAT_HARI} hari, lalu skor tertinggi. '
       + CATATAN_GAJI +
       'Tombol urutkan bisa menampilkan yang tutup duluan, skor tertinggi, atau nama A–Z; nomor # tetap menunjukkan urutan apply.')
MET = metode()
D = dict(meta=dict(tanggal_iso=HARI.isoformat(), sub=sub, ambang=C.AMBANG_BURSA, kuota=C.KUOTA_MINGGUAN,
                   judul=judul_halaman(), metode=MET), items=items, pipe=META['pipe'], excl=META['excl'], src=META['src'],
         tawaran=KIRIM['tawaran'], terkirim=KIRIM['terkirim'])
html = open(os.path.join(C.BURSA, 'template.html'), encoding='utf-8').read().replace('__JUDUL_TAB__', esc_html(judul_tab()))
data = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
open(os.path.join(C.BURSA, 'index.html'), 'w', encoding='utf-8').write(html.replace('/*__DATA__*/', data))

# laporan perubahan dibanding build sebelumnya
p_lalu = os.path.join(C.BURSA, 'build_terakhir.json')
lalu = json.load(open(p_lalu, encoding='utf-8')) if os.path.exists(p_lalu) else []
kini = [it['kunci'] for it in items]
json.dump(kini, open(p_lalu, 'w', encoding='utf-8'))
pd.DataFrame(perlu or [dict(kunci='', lowongan='', perusahaan='', hasil='', link='')]).to_csv(
    os.path.join(C.BURSA, 'perlu_teks.csv'), index=False, encoding='utf-8-sig')
print(f'Bursa: {len(items)} lowongan -> bursa/index.html')
print('  baru masuk :', [k for k in kini if k not in lalu] if lalu else '(build pertama)')
print('  keluar     :', [k for k in lalu if k not in kini])
print('  perlu teks :', len(perlu), '(lihat bursa/perlu_teks.csv)')
print('  disaring   :', keluar)
print('  4 teratas  :', [f"{it['org'][:25]} ({it['total']})" for it in items if not it['ko'] and not it.get('opsional')][:4])

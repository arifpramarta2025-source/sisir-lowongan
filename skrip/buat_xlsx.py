"""Tabel kualifikasi -> tabel_kualifikasi.xlsx (sheet Kualifikasi + Tanpa tautan).

Pemakaian:  python skrip/buat_xlsx.py
Juga memastikan tidak ada sel kosong (diisi label).
"""
import sys, os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as C

A = pd.read_csv(C.TABEL, keep_default_na=False, dtype=str)
A['lain'] = A['lain'].replace('', 'tidak ada catatan tambahan')
A = A.replace('', 'tidak disebut')
A.to_csv(C.TABEL, index=False, encoding='utf-8-sig')
T = pd.read_csv(C.TANPA_TAUTAN, keep_default_na=False, dtype=str)
W = dict(sumber=14, lowongan=40, perusahaan=30, pendidikan=40, pengalaman=32, skill_wajib=40, lain=45, lokasi=24, gaji_min=12,
         gaji_maks=12, tenggat=12, skor=8, catatan_skor=22, hasil=28, status_lowongan=24, dilamar=9, tgl_cek=11, kunci=22, link=50)
wb = Workbook()
for i, (nama, df) in enumerate([('Kualifikasi', A), ('Tanpa tautan', T)]):
    ws = wb.active if i == 0 else wb.create_sheet()
    ws.title = nama
    ws.append(list(df.columns))
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='0F6B57')
        c.alignment = Alignment(vertical='center', wrap_text=True)
    for row in df.itertuples(index=False):
        ws.append([float(v) if (col.startswith('s_') or col in ('skor', 'gaji_min', 'gaji_maks')) and v.replace('.', '', 1).isdigit() else v
                   for col, v in zip(df.columns, row)])
    li = list(df.columns).index('link') + 1
    for r in range(2, ws.max_row + 1):
        c = ws.cell(r, li)
        if str(c.value).startswith('http'):
            c.hyperlink = c.value; c.font = Font(color='0563C1', underline='single')
        for cc in ws[r]:
            cc.alignment = Alignment(vertical='top', wrap_text=True)
    for j, col in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(j)].width = W.get(col, 7 if col.startswith('s_') else 20)
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = ws.dimensions
out = os.path.join(C.AKAR, 'tabel_kualifikasi.xlsx')
wb.save(out)
print('xlsx:', len(A), 'baris Kualifikasi,', len(T), 'baris Tanpa tautan ->', out)
print('hasil:', A.hasil.str.split(' ').str[0].value_counts().to_dict())

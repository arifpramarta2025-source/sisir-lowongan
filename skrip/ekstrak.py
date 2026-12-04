"""Ekstraksi kasar pendidikan/pengalaman/skill dari teks JD + potongan bagian syarat."""
import re

def bersih(t):
    t = re.sub(r'<[^>]+>', ' ', str(t or ''))
    t = t.replace('\\-', '-').replace('\\*', '').replace('**', '').replace('\\', '')
    return re.sub(r'[ \t]+', ' ', t)

REQ = re.compile(r'(requirement|qualification|kualifikasi|persyaratan|syarat|what you.ll need|what we.re looking for|who you are|you have|must have|criteria|kriteria)', re.I)

def bagian_syarat(t, n=900):
    t = bersih(t)
    m = None
    for mm in REQ.finditer(t):
        m = mm
        break
    s = t[m.start():] if m else t[-n:]
    return re.sub(r'\s+', ' ', s)[:n]

def pendidikan(t):
    t = bersih(t)
    pats = [r'((?:minimal|minimum|min\.?|pendidikan|lulusan|gelar)?\s*(?:S1|S2|S-1|D3|D-3|D4|SMA|SMK)[^.\n;]{0,140})',
            r"((?:bachelor|master|degree|diploma|sarjana)[^.\n;]{0,160})"]
    for p in pats:
        m = re.search(p, t, re.I)
        if m:
            return re.sub(r'\s+', ' ', m.group(1)).strip(' -•:*')[:170]
    return ''

def pengalaman(t):
    t = bersih(t)
    pats = [r'([^.\n;]{0,60}\b(?:\d+\s*(?:[-–]|to|sampai|s/d)\s*\d+|\d+\+?)\s*(?:\+\s*)?(?:years?|yrs?|tahun|thn)[^.\n;]{0,90})',
            r'([^.\n;]{0,40}(?:fresh ?graduate|lulusan baru|entry level)[^.\n;]{0,60})']
    for p in pats:
        m = re.search(p, t, re.I)
        if m:
            return re.sub(r'\s+', ' ', m.group(1)).strip(' -•:*')[:170]
    return ''

SK = ['SQL', 'Python', 'R', 'Excel', 'Power BI', 'Tableau', 'Looker', 'Google Data Studio', 'Metabase', 'SPSS', 'Stata', 'SAS',
      'BigQuery', 'Spark', 'Hadoop', 'Airflow', 'dbt', 'ETL', 'Power Query', 'DAX', 'VBA', 'Machine Learning', 'Statistik', 'Statistics',
      'GIS', 'ArcGIS', 'QGIS', 'Google Analytics', 'GA4', 'SAP', 'Oracle', 'Java', 'JavaScript', 'C#', 'Scala', 'AWS', 'GCP', 'Azure',
      'Jira', 'BPMN', 'UML', 'Figma', 'NetSuite', 'Odoo', 'Mandarin', 'Korean', 'English', 'Bahasa Inggris', 'TensorFlow', 'PyTorch',
      'Pandas', 'NLP', 'Google Sheets', 'Kobo', 'ODK', 'NVivo', 'Microsoft Office', 'MS Office', 'HPLC', 'GMP', 'AutoCAD']

def skill(t):
    t = bersih(t)
    out = []
    for s in SK:
        p = r'(?<![A-Za-z])' + re.escape(s) + r'(?![A-Za-z])'
        if s == 'R':
            p = r'(?<![A-Za-z/&])R(?=[,/ )]|$)(?![A-Za-z&])'
        if re.search(p, t, re.I if len(s) > 2 else 0):
            out.append(s)
    return ', '.join(out)

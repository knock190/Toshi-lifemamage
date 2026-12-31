"""サプリ管理DB を xlsx で書き出したファイルから log を全部読む（G42。標準ライブラリだけ）。

使い方：python3 -I departments/growth/notes/read_log_xlsx.py <ダウンロードした.xlsx> [出す件数。既定 10]
"""
import datetime as dt
import sys
import xml.etree.ElementTree as ET
import zipfile

M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

z = zipfile.ZipFile(sys.argv[1])
n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
strings = []
if 'xl/sharedStrings.xml' in z.namelist():
    strings = [''.join(t.text or '' for t in si.iter(M + 't'))
               for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
rid = next(s.get(R + 'id') for s in ET.fromstring(z.read('xl/workbook.xml')).iter(M + 'sheet')
           if s.get('name') == 'log')
rows = []
for row in ET.fromstring(z.read('xl/' + rels[rid].lstrip('/').removeprefix('xl/'))).iter(M + 'row'):
    cells = []
    for c in row.iter(M + 'c'):
        v = c.find(M + 'v')
        if v is None or v.text is None:
            continue
        if c.get('t') == 's':
            cells.append(strings[int(v.text)])
        elif c.get('t') in ('str', 'inlineStr'):
            cells.append(v.text)
        else:  # 日時はシートの時刻（日本時間）のまま
            d = dt.datetime(1899, 12, 30) + dt.timedelta(seconds=round(float(v.text) * 86400))
            cells.append(d.strftime('%Y-%m-%d %H:%M:%S'))
    if cells:
        rows.append(cells)
print('記録', len(rows) - 1, '件（見出しを除く）')
for r in rows[1:][-n:]:
    print(' | '.join(r))

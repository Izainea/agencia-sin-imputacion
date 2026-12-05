"""Cruza las referencias de un .docx con la Matriz Q.
Uso: python cruce_citas_matriz.py <documento.docx> <matriz_q.xlsx>"""
import sys, zipfile, re, html, unicodedata
import openpyxl

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()

docx, matriz = sys.argv[1:3]
d = zipfile.ZipFile(docx).read('word/document.xml').decode('utf8')
parrafos = re.findall(r'<w:p[ >].*?</w:p>', d, flags=re.S)
textos = [html.unescape(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))) for p in parrafos]
patron = r'^(?:de |van |von )?[A-ZÁÉÍÓÚŞÖÜ][^()]{2,140}\((\d{4}[a-z]?|s\.f\.|en prensa)[^)]*\)\.'
refs = [re.match(r'^(.{0,140}?\(([^)]*)\))', t) for t in textos if re.match(patron, t)]

hoja = openpyxl.load_workbook(matriz, data_only=True).worksheets[0]
filas = [r for r in hoja.iter_rows(min_row=2, values_only=True) if r[0]]
indice = {}
for r in filas:
    a = norm(str(r[1])); anio = re.search(r'\((\d{4})', a)
    indice.setdefault((a.split(',')[0], anio.group(1) if anio else ''), r)

dentro = 0
for rf in refs:
    a = norm(rf.group(1)); anio = re.search(r'(\d{4})', rf.group(2))
    r = indice.get((a.split(',')[0], anio.group(1) if anio else ''))
    if r:
        dentro += 1
        print('%-5s %-9s %-14s | %s' % (r[6], r[5], r[12], rf.group(1)[:80]))
    else:
        print('%-30s | %s' % ('fuera de la matriz', rf.group(1)[:80]))
print('\nreferencias: %d · en la matriz: %d · filas de la matriz sin cita: %d' % (len(refs), dentro, len(filas) - dentro))

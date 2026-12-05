import re, sys, html, zipfile, unicodedata
S, SRC, OUT = sys.argv[1:4]
z = zipfile.ZipFile(SRC); d = z.read('word/document.xml').decode('utf8')
PARA = re.compile(r'<w:p\b[^>]*>.*?</w:p>', re.S)
spans = [(m.start(), m.end()) for m in PARA.finditer(d)]
ps = [d[a:b] for a, b in spans]
tx = lambda p: html.unescape(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p)))
esc = lambda t: html.escape(t, quote=False)
RPR = '<w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>{x}<w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>'
def runs(text, bold=False):
    out = ''
    for i, seg in enumerate(text.split('*')):
        if not seg: continue
        x = ('<w:b/>' if bold else '') + ('<w:i/><w:iCs/>' if i % 2 else '')
        out += '<w:r>' + RPR.format(x=x) + '<w:t xml:space="preserve">' + esc(seg) + '</w:t></w:r>'
    return out
def from_tpl(idx, text, bold=False):
    p = ps[idx]
    m = re.match(r'(<w:p\b[^>]*>)(<w:pPr>.*?</w:pPr>)?(.*)(</w:p>)$', p, flags=re.S)
    return m.group(1) + (m.group(2) or '') + runs(text, bold) + m.group(4)
by_text = {tx(p).strip(): p for p in ps}
TPL = {'H2': 40, 'H3': 85, 'P': 45, 'Q': 68, 'PREG': 70, 'OBJ': 158, 'CAP': 174, 'CAPD': 175}
BOLD = {'H2', 'H3', 'Q', 'CAP'}
gen, titulo, secciones, cur = [], None, {}, 'Resumen'
for line in open(S + '/v2_contenido.txt', encoding='utf8'):
    line = line.rstrip('\n')
    if not line.strip(): continue
    m = re.match(r'\[(\w+)\]\s?(.*)', line); tag, text = m.group(1), m.group(2)
    if tag == 'TITULO': titulo = text; continue
    if tag == 'EMPTY': gen.append(ps[39]); continue
    if tag == 'KEEP': gen.append(ps[int(text)]); secciones.setdefault(cur, []).append(tx(ps[int(text)])); continue
    if tag == 'H1':
        cur = text
        gen.append(by_text[text.strip()] if text.strip() in by_text else from_tpl(192, text, True)); continue
    gen.append(from_tpl(TPL[tag], text, tag in BOLD))
    if tag in ('P', 'Q', 'PREG', 'OBJ', 'CAPD'): secciones.setdefault(cur, []).append(text)
for k, v in secciones.items(): print(f'{sum(len(t.split()) for t in v):5d} palabras  {k[:60]}')
head = list(ps[:25]); head[19] = from_tpl(19, titulo)
i8 = next(i for i, p in enumerate(ps) if tx(p).startswith('8. Un cronograma'))
i10 = next(i for i, p in enumerate(ps) if tx(p).strip().startswith('10. Referencias'))
mid = [p for i, p in enumerate(ps[i8:i10], i8) if not tx(p).startswith('Los resultados deben ser coherentes')]
ifirm = next(i for i, p in enumerate(ps) if tx(p).strip().startswith('Firmas'))
refs_old = [(tx(p).strip(), p) for p in ps[i10 + 1:ifirm] if tx(p).strip() and not tx(p).startswith('Este listado')]
QUITAR = ['Hattiangadi', 'Hauswald', 'Mizrahi', 'de Vaujany', 'Wu, Q.', 'Li, A.', 'Bragazzi', 'Pantsar', 'Hongladarom', 'Muldoon', 'Murcia Carbonell', 'Álvarez', 'Bórquez', 'Galasso', 'Valmeekam']
refs = [(t, p) for t, p in refs_old if not any(t.startswith(q) for q in QUITAR)]
PPR = re.search(r'<w:pPr>.*?</w:pPr>', refs[0][1], flags=re.S).group(0)
def refpara(s):
    body = ''
    for i, seg in enumerate(s.split('*')):
        if seg: body += '<w:r>' + RPR.format(x='<w:i/><w:iCs/>' if i % 2 else '').replace('<w:szCs w:val="22"/>', '<w:szCs w:val="22"/><w:lang w:val="en-US"/>') + '<w:t xml:space="preserve">' + esc(seg) + '</w:t></w:r>'
    return '<w:p>' + PPR + body + '</w:p>'
NUEVAS = [
 'Charmaz, K. (2014). *Constructing grounded theory* (2.ª ed.). SAGE.',
 'McDonald, N., Schoenebeck, S., & Forte, A. (2019). Reliability and inter-rater reliability in qualitative research: Norms and guidelines for CSCW and HCI practice. *Proceedings of the ACM on Human-Computer Interaction, 3*(CSCW), Artículo 72. https://doi.org/10.1145/3359174',
 'Parlamento Europeo y Consejo de la Unión Europea. (2024). Reglamento (UE) 2024/1689 del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen normas armonizadas en materia de inteligencia artificial. *Diario Oficial de la Unión Europea*, L, 12 de julio de 2024. https://eur-lex.europa.eu/eli/reg/2024/1689/oj',
 'Tracy, S. J. (2010). Qualitative quality: Eight "big-tent" criteria for excellent qualitative research. *Qualitative Inquiry, 16*(10), 837–851. https://doi.org/10.1177/1077800410383121',
]
for s in NUEVAS: refs.append((s.replace('*', ''), refpara(s)))
def clave(t):
    autores, _, resto = t.partition(' (')
    n = unicodedata.normalize('NFD', autores.lower()); n = ''.join(c for c in n if unicodedata.category(c) != 'Mn').replace('ı', 'i')
    n = re.sub(r'[^a-z ,]', '', n.replace('&', '')).replace(',', ' ,')
    y = re.match(r'[\d–a-z]+', resto); return (re.sub(r'\s+', ' ', n).strip(), y.group(0) if y else '')
refs.sort(key=lambda e: clave(e[0]))
new_ps = head + gen + mid + [ps[i10], ps[i10 + 1]] + [p for _, p in refs] + list(ps[ifirm - 1:])
body_text = ' '.join(tx(p) for p in head + gen + mid)
lista = ' '.join(t for t, _ in refs)
# control 1: citas con año sin entrada
falt = set()
for m in re.finditer(r'([A-ZÁÉÍÓÚÑŞ][\w’\-]+(?: [A-ZÁÉÍÓÚÑ][\w\-]+)?)(?:,? (?:y [A-ZÁÉÍÓÚÑ][\w\-]+(?: [A-Z][\w\-]+)*|et al\.))?,? \(?((?:19|20)\d\d)', body_text):
    ap, an = m.group(1).split(' ')[0], m.group(2); ap2 = {'Ricœur': 'Ricoeur'}.get(ap, ap)
    if not re.search(re.escape(ap2) + r'[^()]{0,220}\(' + an, lista): falt.add((ap, an))
print('citas sin entrada:', sorted(falt))
# control 2: entradas no citadas
for t, _ in refs:
    ap = re.split(r',', t)[0].strip(); ap = {'Ricoeur': 'Ricœur', 'Parlamento Europeo y Consejo de la Unión Europea.': 'Parlamento Europeo'}.get(ap, ap)
    if ap not in body_text: print('   entrada no citada:', t[:60])
print('referencias:', len(refs), '| párrafos:', len(new_ps))
new_d = d[:spans[0][0]] + ''.join(new_ps) + d[spans[-1][1]:]
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in z.infolist():
        zo.writestr(it, new_d.encode('utf8') if it.filename == 'word/document.xml' else z.read(it.filename))
print('escrito', OUT)

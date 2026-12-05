"""Genera docs/corta.html: la versión de veinte minutos como página del sitio.

Toma la cabecera, la portada y el cierre de docs/index.html y dibuja las diez
secciones intermedias con los diagramas de esquemas_20min.py.
Uso: python generar_corta_web.py
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import esquemas
import esquemas_20min

DOCS = AQUI.parent / "docs"
base = (DOCS / "index.html").read_text(encoding="utf8")
DIAG = esquemas_20min.make_diagrams_20()
IDS = list(esquemas_20min.SLIDE_IDS_20)
assert IDS[0] == "portada" and IDS[-1] == "cierre", IDS
N = len(IDS)

HILO = ["", "¿Cuál es el problema?", "¿Qué significa validar?", "¿Qué esperamos encontrar?", "¿Qué dice el campo?", "¿Con qué categorías?",
        "¿Qué le falta al modelo?", "¿Qué acto resulta?", "¿Cómo se gobierna?", "¿Cómo se pone a prueba?", "¿Cómo se escribe y en cuánto tiempo?", "¿Qué queda?"]
BLOQUE = ["apertura", "planteamiento", "planteamiento", "justificacion", "marco", "marco", "marco", "marco", "marco", "metodologia", "metodologia", "cierre"]
NOMBRE = {"apertura": "Apertura", "planteamiento": "Planteamiento", "justificacion": "Hipótesis", "marco": "Marco teórico", "metodologia": "Metodología", "cierre": "Cierre"}
assert len(HILO) == N and len(BLOQUE) == N, (N, len(HILO))


def segmento(t, sid):
    m = re.search(r'<section[^>]*id="%s"' % re.escape(sid), t)
    assert m, sid
    n = re.search(r'<section[^>]*id="', t[m.end():])
    fin = m.end() + n.start() if n else t.index("</main>")
    return t[m.start():fin]


def numerar(s, n):
    return re.sub(r'(<p class="num">(?:<span class="vh">Sección </span>)?)\d+ / \d+(</p>)', lambda m: m.group(1) + "%d / %d" % (n, N) + m.group(2), s)


secciones = []
titulos = []
for n, sid in enumerate(IDS, 1):
    if sid == "portada":
        s = segmento(base, "portada")
        s = s.replace('href="#planteamiento"', 'href="#%s"' % IDS[1])
        s = numerar(s, n)
        s = re.sub(r">\s*1 / 24\s*<", "> 1 / %d <" % N, s)
        titulos.append("Portada")
    elif sid == "cierre":
        s = segmento(base, "cierre")
        s = numerar(s, n)
        s = re.sub(r'<p class="hilo">.*?</p>', '<p class="hilo">%s</p>' % HILO[n - 1], s)
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", s, flags=re.S)
        titulos.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h2.group(1))).strip() if h2 else "Cierre")
    else:
        d = DIAG[sid]
        extra = ""
        cuerpo = esquemas.web_diagram(d)
        if sid == "campo":
            cuerpo = cuerpo.replace("Explorar el mapa del campo", '<a href="mapa.html">Explorar el mapa del campo</a>', 1)
        s = ('<section class="slide" id="%s" data-bloque="%s" aria-labelledby="c%02d">\n<div class="lienzo">\n'
             '<div class="cab"><p class="bloque">%s</p><p class="hilo">%s</p><h2 id="c%02d">%s</h2></div>\n'
             '<div class="cuerpo">%s%s</div>\n<div class="pie">\n'
             '<p class="firma" aria-hidden="true">Carlos Isaac Zainea Maya · X Coloquio de Posgrados · 5 de diciembre de 2026</p>\n'
             '<p class="num"><span class="vh">Sección </span>%d / %d</p>\n</div>\n</div>\n</section>\n\n'
             % (sid, BLOQUE[n - 1], n, NOMBRE[BLOQUE[n - 1]], HILO[n - 1], n, d.title, cuerpo, extra, n, N))
        titulos.append(d.title)
    secciones.append(s)

# cabecera
i = base.index("<body")
j = base.index("<main")
cab = base[:j]
SEL_OFF = '<a class="selector-pc" role="switch" aria-checked="false" href="corta.html" title="Presentación corta" aria-label="Presentación corta"><span class="pista" aria-hidden="true"><span class="perilla"></span></span>PC</a>'
SEL_ON = '<a class="selector-pc" role="switch" aria-checked="true" href="index.html" title="Presentación corta" aria-label="Presentación corta"><span class="pista" aria-hidden="true"><span class="perilla"></span></span>PC</a>'
cab = re.sub(r'<a class="selector-pc".*?</a>', '', cab, flags=re.S)
cab = cab.replace('<a href="jerarquia.html">Jerarquía de autores</a></nav>', '<a href="jerarquia.html">Jerarquía de autores</a>' + SEL_ON + '</nav>')
assert SEL_ON in cab
cab = re.sub(r"<title>.*?</title>", "<title>Versión de veinte minutos</title>", cab, flags=re.S)
primeros = {}
for sid, b in zip(IDS, BLOQUE):
    primeros.setdefault(b, sid)
nav = "".join('<a href="#%s" data-bloque="%s">%s</a>' % (primeros[b], b, NOMBRE[b]) for b in ["planteamiento", "justificacion", "marco", "metodologia", "cierre"])
cab = re.sub(r'(<nav class="bloques"[^>]*>).*?(</nav>)', lambda m: m.group(1) + nav + m.group(2), cab, count=1, flags=re.S)
panel = ""
anterior = None
for n, (sid, b, tit) in enumerate(zip(IDS, BLOQUE, titulos), 1):
    if b != anterior:
        if anterior is not None:
            panel += "</ol>\n"
        panel += '<p class="ind-b">%s</p>\n<ol>\n' % NOMBRE[b]
        anterior = b
    panel += '<li><a href="#%s"><span>%d</span>%s</a></li>\n' % (sid, n, tit)
panel += "</ol>\n"
cab = re.sub(r'(<div class="panel">).*?(</div>\s*</details>)', lambda m: m.group(1) + "\n" + panel + m.group(2), cab, count=1, flags=re.S)
cab = cab.replace(" / 24</p>", " / %d</p>" % N)
cab = re.sub(r'aria-valuemax="\d+"', 'aria-valuemax="%d"' % N, cab)

pie = base[base.index("</main>"):]
html = cab + '<main id="presentacion">\n\n' + "".join(secciones) + pie
assert "corpus-0" not in html and "Ampliación" not in html
(DOCS / "corta.html").write_text(html, encoding="utf8", newline="\n")

# selector PC en la presentación completa
base2 = re.sub(r'<a class="selector-pc".*?</a>', '', base, flags=re.S)
base2 = base2.replace('<a href="corta.html">Versión de 20 minutos</a>', '')
base2 = base2.replace('<a href="jerarquia.html">Jerarquía de autores</a></nav>', '<a href="jerarquia.html">Jerarquía de autores</a>' + SEL_OFF + '</nav>', 1)
assert SEL_OFF in base2
(DOCS / "index.html").write_text(base2, encoding="utf8", newline=chr(10))
css = DOCS / "assets" / "estilos.css"
c = css.read_text(encoding="utf8")
if "/* Selector PC" not in c:
    c += """

/* Selector PC: presentación corta */
.selector-pc { display: inline-flex; align-items: center; gap: .4rem; margin-left: .9rem; font-weight: 700; font-size: .82rem; letter-spacing: .04em; text-decoration: none !important; border: 0 !important; color: inherit; opacity: .92; }
.selector-pc .pista { display: inline-block; width: 2.1rem; height: 1.1rem; border-radius: 1rem; background: rgba(255,255,255,.28); position: relative; transition: background .2s; }
.selector-pc .perilla { position: absolute; top: .14rem; left: .16rem; width: .82rem; height: .82rem; border-radius: 50%; background: #FCFBF8; transition: left .2s; }
.selector-pc[aria-checked="true"] .pista { background: #CFBA97; }
.selector-pc[aria-checked="true"] .perilla { left: 1.12rem; }
.selector-pc:hover { opacity: 1; }
"""
    css.write_text(c, encoding="utf8", newline=chr(10))
print("corta.html:", N, "secciones |", " · ".join(titulos))
for sid in IDS[1:-1]:
    d = DIAG[sid]
    print(sid, "alto máximo:", max(e["y"] + e.get("h", 0) for e in d.items if e["kind"] != "edge"))

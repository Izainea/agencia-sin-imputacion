"""Genera artefactos/jerarquia_autores.html a partir de la jerarquía declarada abajo.
Los niveles salen de bibliografia/matriz_q.xlsx (pregunta y estado de cada trabajo) y de
las referencias de la versión 1 del documento, que es la vigente. Cambiar un autor de nivel es una decisión
del autor de la tesis: se edita aquí y se vuelve a generar.
Uso: python jerarquia_autores.py"""
import os

NUCLEO = ("Ricœur", "Triple mímesis · imputabilidad · validar una interpretación no es verificarla")
INTERLOCUTORES = [
    ("Austin", "El infortunio: ocupa el lugar de la alucinación"),
    ("Habermas", "Pretensiones de validez que se redimen ante otros"),
    ("Floridi", "Agente sin estados mentales; <i>answerability</i>"),
]
# Apoyos de los conceptos propios (decisión del autor, 5 de diciembre de 2026). Siguen listados en
# TRASFONDO porque el mapa de conocimiento lee de ahí su grupo; aquí se muestran en su propio nivel.
APOYOS = [("Ihde", "Sostiene la prótesis hermenéutica: leer el instrumento en vez de creerle"),
          ("Fricker", "Sostiene el infortunio de prefiguración: injusticia hermenéutica")]
FUENTES = ["Glaser y Strauss", "Lincoln y Guba", "Denzin", "Yin", "Panofsky", "Peirce", "Van Evera"]
# En negrilla (prefijo *): los mejor valorados por pregunta en la Matriz Q.
CAMPO = [
    ("Q1", "Aserción y responsabilidad", ["*Massaguer Gómez", "*Löhr", "*Cousens", "*Sbisà", "Gubelmann", "Butlin y Viebahn", "Williams y Bayne", "Green y Michel", "Hattiangadi y Schoubye", "Sparrow y Flenady", "Hauswald", "Mizrahi", "Wu", "de Vaujany et al.", "Broncano", "Murcia Carbonell", "Álvarez", "Bórquez", "Ramos-Zaga", "García-Hidalgo"]),
    ("Q2", "El nombre del error", ["*Hicks et al.", "*Ariso y Bannister", "Gunkel y Coghlan", "Slater y Humphries", "Skiba", "Förster y Skop", "Pantsar y Fabry", "Li", "Bragazzi et al."]),
    ("Q3", "Criterios y método", ["*Lightman et al.", "*Valmeekam et al.", "He et al.", "Dunivin", "Şahinol et al."]),
    ("Q4", "Hermenéutica de la IA, exterioridad y prótesis", ["*Coeckelbergh y Reijers", "*Milano y Prunkl", "*Vallor", "*Rincón", "Razeghi", "Chen y Fadzil", "Kay et al.", "Mollema", "Arzberger y Zhang", "Correa Lucero y Martens", "Smart et al.", "Hongladarom y Van der Vaeren", "Muldoon y Wu", "Galasso", "Venegas Ramos", "Pardo León"]),
]
TRASFONDO = [
    ("Crítica ontológica", ["Searle", "Dreyfus", "Heidegger", "Gadamer", "Smith"]),
    ("Técnica y prótesis", ["Ihde", "Clark", "Feenberg"]),
    ("Exterioridad e injusticia hermenéutica", ["Fricker", "Dussel", "Hui"]),
    ("Objeción a Austin", ["Derrida"]),
]
RESPALDO = 43
MATRIZ = 105

def nombres(lista):
    return " · ".join("<b>%s</b>" % n[1:] if n.startswith("*") else n for n in lista)

_ap = {a for a, _ in APOYOS}
TRAS_VISTA = [(g, [n for n in l if n not in _ap]) for g, l in TRASFONDO]
TRAS_VISTA = [(g, l) for g, l in TRAS_VISTA if l]
n_campo = sum(len(c[2]) for c in CAMPO); n_tras = sum(len(t[1]) for t in TRAS_VISTA)
niveles = [
    ("1", "Núcleo", "1 autor", "Se lee completo y se desarrolla en toda la tesis."),
    ("2", "Interlocutores", "3 autores", "Se toma una pieza de cada uno. No se desarrolla su sistema."),
    ("3", "Apoyos de conceptos propios", "%d autores" % len(APOYOS), "Cada uno sostiene una categoría nueva de la tesis."),
    ("4", "Fuentes del criterio", "%d autores" % len(FUENTES), "La tradición cualitativa. Da los criterios que la tipología clasifica."),
    ("5", "Campo en discusión", "%d trabajos" % n_campo, "Se discute con ellos, por pregunta. En negrilla, los mejor valorados en la Matriz Q."),
    ("6", "Trasfondo", "%d autores" % n_tras, "Se cita en un punto preciso. No se desarrolla."),
    ("7", "Respaldo", "%d trabajos" % RESPALDO, "Queda en la matriz, disponible si se pregunta."),
]
bandas = [
    '<div class="b n1"><div class="big">%s</div><div class="sub">%s</div></div>' % NUCLEO,
    '<div class="b n2">%s</div>' % "".join('<div class="cel"><div class="med">%s</div><div class="sub">%s</div></div>' % i for i in INTERLOCUTORES),
    '<div class="b n2 n2b">%s</div>' % "".join('<div class="cel"><div class="med">%s</div><div class="sub">%s</div></div>' % i for i in APOYOS),
    '<div class="b n3"><div class="lin">%s</div></div>' % nombres(FUENTES),
    '<div class="b n4">%s</div>' % "".join('<div class="col"><div class="q"><span>%s</span>%s</div><div class="lin">%s</div></div>' % (q, t, nombres(l)) for q, t, l in CAMPO),
    '<div class="b n5">%s</div>' % "".join('<div class="col"><div class="q">%s</div><div class="lin">%s</div></div>' % (t, nombres(l)) for t, l in TRAS_VISTA),
    '<div class="b n6"><div class="lin">%d de los %d trabajos contrastados en la Matriz Q no se citan en el texto. Brandom y Dilthey se nombran sin desarrollarse: Brandom entra por el campo (Sparrow y Flenady, y dos trabajos inferencialistas en la matriz).</div></div>' % (RESPALDO, MATRIZ),
]
filas = "".join('<div class="fila f%s"><div class="et"><div class="nom"><span>%s</span>%s</div><div class="cnt">%s</div><div class="des">%s</div></div><div class="zona">%s</div></div>' % (n, n, nom, cnt, des, b) for (n, nom, cnt, des), b in zip(niveles, bandas))

HTML = """<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Jerarquía de autores</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1600px;height:900px;background:#FCFBF8;color:#233848;font-family:"PT Sans",Arial,sans-serif;padding:26px 40px 0 40px;overflow:hidden}
h1{font-family:"Helvetica Neue","PT Sans",Arial,sans-serif;font-size:30px;color:#416174;line-height:1.1}
.lead{font-size:15.5px;color:#233848;margin:4px 0 12px 0}
.fila{display:flex;align-items:stretch;margin-bottom:8px}
.et{width:270px;padding-right:18px;display:flex;flex-direction:column;justify-content:center}
.nom{font-size:19px;font-weight:700;color:#416174;line-height:1.1}
.nom span{display:inline-block;width:26px;height:26px;border-radius:50%;background:#416174;color:#FCFBF8;font-size:15px;text-align:center;line-height:26px;margin-right:8px}
.cnt{font-size:13px;font-weight:700;color:#304958;margin:3px 0 1px 34px}
.des{font-size:12px;line-height:1.2;margin-left:34px;color:#233848}
.zona{flex:1;display:flex;justify-content:center}
.b{border-radius:12px;display:flex;align-items:center;justify-content:center;text-align:center;padding:10px 18px}
.n1{width:480px;height:80px;background:#304958;color:#FCFBF8;flex-direction:column}
.n2{width:780px;height:86px;background:#416174;color:#FCFBF8;gap:0;padding:8px 6px}
.n2b{width:860px;height:70px;background:#566E7C}.n2b .med{font-size:19px}.n2b .sub{font-size:12.5px}
.n3{width:940px;height:50px;background:#547080;color:#FCFBF8}
.n4{width:1250px;height:192px;background:#E8EEF0;align-items:stretch;text-align:left;gap:16px;padding:14px 18px}
.n5{width:1250px;height:84px;background:#E2E8E8;align-items:stretch;text-align:left;gap:16px;padding:11px 18px}
.n6{width:1250px;height:54px;background:transparent;border:2px dashed #BDCBD0}
.big{font-size:32px;font-weight:700;line-height:1.05}
.med{font-size:23px;font-weight:700;line-height:1.1}
.sub{font-size:14px;line-height:1.25;margin-top:3px;color:#E8EEF0}
.cel{flex:1;padding:0 12px;border-right:1px solid #547080}.cel:last-child{border-right:0}
.lin{font-size:15px;line-height:1.4}
.n3 .lin{font-size:17px}.n6 .lin{font-size:14px;color:#304958}
.col{flex:1}.n4 .col:nth-child(1){flex:1.6}.n4 .col:nth-child(4){flex:1.35}.n4 .col:nth-child(3){flex:.7}
.q{font-size:14.5px;font-weight:700;color:#416174;margin-bottom:5px;line-height:1.15}
.q span{display:inline-block;background:#416174;color:#FCFBF8;border-radius:9px;padding:1px 8px;margin-right:6px;font-size:13px}
.n5 .q{color:#304958;font-size:13.5px;margin-bottom:3px}
.n4 b{color:#304958}
.pie{font-size:12px;color:#304958;margin-top:2px;display:flex;justify-content:space-between}
</style></head><body>
<h1>Jerarquía de autores del proyecto</h1>
<div class="lead">Cada autor entra con un nivel, y el nivel dice cuánto se le va a leer. La selección sale de la Matriz Q: __M__ trabajos contrastados, asignados a cuatro preguntas.</div>
__FILAS__
<div class="pie"><span>Además: trabajos propios (Zainea Maya, 2026a, 2026b), apertura (Yaraghi) y ética y normas (Warr et al.; Ley 1581 de 2012). Fuente: versión 1 del documento, 85 referencias.</span><span>Carlos Isaac Zainea Maya · X Coloquio de Posgrados · 5 de diciembre de 2026</span></div>
</body></html>"""
salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jerarquia_autores.html")
open(salida, "w", encoding="utf8").write(HTML.replace("__FILAS__", filas).replace("__M__", str(MATRIZ)))
print("escrito", salida, "| campo:", n_campo, "| trasfondo:", n_tras)

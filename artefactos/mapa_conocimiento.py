"""Genera docs/mapa.html, el mapa de conocimiento del proyecto, y deja en
artefactos/mapa_conocimiento.html una página mínima que redirige a él.

Lee, sin modificarlos:
  bibliografia/matriz_q.xlsx              (hojas "Matriz Q" y "Resumen")
  bibliografia/matriz_de_contraste.xlsx   (hojas "Precedencias" y "Leyenda")
  artefactos/jerarquia_autores.py         (niveles vigentes; se lee con ast, no se ejecuta)
  ../Coloquio Doctoral - Carlos Zainea.docx  (versión 1, la vigente; de ahí sale "citado en la v1")

Los datos van incrustados en el HTML como JSON. Solo hay aristas que salen de los datos;
las decisiones de agrupamiento que son lectura de quien arma el mapa están declaradas abajo
(CONCEPTOS, PREGUNTA_CONCEPTO, APORTES, BRECHA_CONCEPTO) para que el autor las revise.

Uso: python mapa_conocimiento.py
"""
import ast, html, json, os, re, sys, unicodedata, zipfile
import openpyxl

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
MATRIZ_Q = os.path.join(RAIZ, "bibliografia", "matriz_q.xlsx")
CONTRASTE = os.path.join(RAIZ, "bibliografia", "matriz_de_contraste.xlsx")
JERARQUIA = os.path.join(AQUI, "jerarquia_autores.py")
DOCX_V1 = os.path.join(os.path.dirname(RAIZ), "Coloquio Doctoral - Carlos Zainea.docx")
SALIDA = os.path.join(RAIZ, "docs", "mapa.html")              # la página del sitio
REDIRECCION = os.path.join(AQUI, "mapa_conocimiento.html")     # copia local que redirige

# ---------------------------------------------------------------------------
# Decisiones declaradas (revisables por el autor)
# ---------------------------------------------------------------------------
# Conceptos del proyecto. Cada uno agrupa redacciones de la columna "Tesis" de la matriz
# de contraste; la asignación va por el número de fila (#) de la hoja "Precedencias".
CONCEPTOS = [
    ("C_AGENCIA", "Agencia sin imputación",
     [3, 4, 5, 6, 7, 8, 23, 38, 41, 69, 71, 72, 73, 75, 76, 78, 79, 82, 92]),
    ("C_INFORTUNIO", "Infortunio de autoridad epistémica",
     [1, 2, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 77, 80, 81, 83]),
    ("C_RESPONDER", "Validación como responder",
     [34, 39, 40, 70, 74]),
    ("C_MIMESIS", "Triple mímesis y validación de la interpretación",
     [24, 25, 26, 27, 28, 84]),
    ("C_PROTESIS", "Prótesis hermenéutica",
     [29, 30, 31, 32, 33, 35, 36, 37, 46, 60, 61]),
    ("C_TIPOLOGIA", "Tipología de criterios",
     [42, 43, 44, 45, 47, 48, 49, 62, 88, 89]),
    ("C_PASO", "Criterio de validez por paso",
     [50, 51, 52, 53, 54, 85, 86, 87]),
    ("C_PREFIGURACION", "Infortunio de prefiguración",
     [55, 56, 57, 58, 59, 66, 67, 68, 90, 91, 93, 94]),
    ("C_CASO", "Caso de la narcoestética",
     [63, 64, 65]),
]
# Pregunta -> conceptos que la responden (lectura del texto de las subpreguntas).
PREGUNTA_CONCEPTO = {
    "Q1": ["C_AGENCIA", "C_RESPONDER"],
    "Q2": ["C_INFORTUNIO"],
    "Q3": ["C_TIPOLOGIA", "C_PASO"],
    "Q4": ["C_PREFIGURACION", "C_PROTESIS", "C_MIMESIS", "C_CASO"],
}
# Interlocutor -> concepto que aporta (lista fijada por el autor del proyecto).
APORTES = {
    "ricoeur": ["C_AGENCIA", "C_MIMESIS"],
    "austin": ["C_INFORTUNIO"],
    "habermas": ["C_RESPONDER"],
    "floridi": ["C_AGENCIA"],
    "fricker": ["C_PREFIGURACION"],
    "ihde": ["C_PROTESIS"],
}
CONCEPTO_FUENTES = "C_TIPOLOGIA"   # las fuentes del criterio aportan a la tipología
# Grupo de trasfondo de jerarquia_autores.py -> concepto, solo cuando el nombre del grupo lo dice.
TRASFONDO_CONCEPTO = {
    "Técnica y prótesis": "C_PROTESIS",
    "Exterioridad e injusticia hermenéutica": "C_PREFIGURACION",
    "Objeción a Austin": "C_INFORTUNIO",
}
# Brecha -> conceptos (lectura del texto de cada brecha en la hoja "Resumen").
BRECHA_CONCEPTO = {
    "B1": ["C_AGENCIA"], "B2": ["C_INFORTUNIO"], "B3": ["C_PASO"], "B4": ["C_TIPOLOGIA"],
    "B5": ["C_PREFIGURACION", "C_MIMESIS"], "B6": ["C_AGENCIA", "C_INFORTUNIO", "C_RESPONDER"],
}
# Referencias de la v1 que no son autores con nivel (ética y normas): no entran al mapa.
FUERA_DEL_MAPA = ("congreso de la republica", "warr")

NIVELES = [
    ("nucleo", "Núcleo"), ("interlocutores", "Interlocutores"), ("apoyos", "Apoyos de conceptos propios"),
    ("fuentes", "Fuentes del criterio"),
    ("campo", "Campo citado"), ("trasfondo", "Trasfondo"), ("respaldo", "Respaldo en matriz"),
    ("propios", "Trabajos propios y apertura"),
]
VEREDICTOS = ["ALIADO", "CONVERGE", "COMPITE", "REFUTA", "AMENAZA", "PRECEDE"]
# Postura frente a la tesis: reunión de los veredictos de la hoja "Leyenda" en tres bandas.
POSTURAS = [
    ("aporta", "Aporta a la tesis", ["ALIADO", "CONVERGE"]),
    ("disputa", "Disputa la tesis", ["COMPITE", "REFUTA", "AMENAZA"]),
    ("antecede", "La antecede", ["PRECEDE"]),
    ("sin", "Sin veredicto", []),
]

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def norm(s):
    s = str(s).replace("œ", "oe").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()

def limpio(s):
    """Texto para mostrar: comillas angulares a comillas dobles, espacios en orden."""
    if s is None:
        return ""
    s = str(s).replace("«", '"').replace("»", '"').replace("—", ", ").replace(" ,", ",")
    return re.sub(r"\s+", " ", s).strip()

def clave(autor):
    """(primer apellido normalizado, año) como en herramientas/cruce_citas_matriz.py."""
    a = norm(autor)
    anio = re.search(r"\((\d{4}[a-z]?)", a)
    return (a.split(",")[0].split(" (")[0].strip(), anio.group(1) if anio else "")

def etiqueta(autor):
    """Etiqueta corta: primer autor y año (dos autores: "A y B"; tres o más: "A et al.")."""
    partes = []
    for trozo in re.split(r"\)\s+y\s+", limpio(autor)):   # filas compuestas: "A (2025) y B (2025)"
        anio = re.search(r"\((\d{4}[a-z]?(?:–\d{4})?)", trozo)
        cabeza = trozo.split(" (")[0]
        fichas = [f.strip() for f in re.split(r",\s*&\s*|\s*&\s*|,\s*", cabeza) if f.strip()]
        apellidos = [f for f in fichas if not re.match(r"^([A-ZÀ-ÝİŞ]\.[\s-]?)+$", f) and f != "et al."]
        if "et al" in cabeza or len(apellidos) > 2:
            nombre = apellidos[0] + " et al."
        elif len(apellidos) == 2:
            nombre = apellidos[0] + " y " + apellidos[1]
        else:
            nombre = apellidos[0] if apellidos else cabeza
        partes.append("%s %s" % (nombre, anio.group(1) if anio else ""))
    return " y ".join(p.strip() for p in partes)

def avisar(msg):
    print("AVISO:", msg)

# ---------------------------------------------------------------------------
# Lectura de fuentes
# ---------------------------------------------------------------------------
def leer_jerarquia():
    arbol = ast.parse(open(JERARQUIA, encoding="utf8").read())
    v = {}
    for n in arbol.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            try:
                v[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception:
                pass
    return v

def leer_docx():
    d = zipfile.ZipFile(DOCX_V1).read("word/document.xml").decode("utf8")
    parrafos = re.findall(r"<w:p[ >].*?</w:p>", d, flags=re.S)
    textos = [html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))).strip() for p in parrafos]
    patron = r"^(?:de |van |von )?[A-ZÁÉÍÓÚŞÖÜ][^()]{2,140}\((\d{4}[a-z]?|s\.f\.|en prensa)[^)]*\)\."
    return [t for t in textos if re.match(patron, t)]

def hoja(ruta, nombre):
    return [r for r in openpyxl.load_workbook(ruta, data_only=True)[nombre].iter_rows(values_only=True)]

J = leer_jerarquia()
refs_v1 = leer_docx()
filas_q = [r for r in hoja(MATRIZ_Q, "Matriz Q")[1:] if r[0]]
filas_c = [r for r in hoja(CONTRASTE, "Precedencias")[1:] if r[0]]
resumen = hoja(MATRIZ_Q, "Resumen")
leyenda = hoja(CONTRASTE, "Leyenda")

# Hoja Resumen: pregunta general, subpreguntas, síntesis, brechas.
pregunta_general, subpreguntas, sintesis, brechas, generada = "", {}, {}, {}, ""
seccion = ""
for r in resumen:
    k, val = (r[0] or ""), (r[1] if len(r) > 1 else None)
    if val is None:
        seccion = k
        continue
    if k == "Pregunta de investigación":
        pregunta_general = limpio(val)
    elif k == "Generada":
        generada = limpio(val)
    elif seccion.startswith("Subpreguntas") and re.match(r"Q\d$", k):
        subpreguntas[k] = limpio(re.sub(r"^[a-d]\)\s*", "", val))
    elif seccion.startswith("Síntesis") and re.match(r"Q\d$", k):
        sintesis[k] = limpio(val)
    elif seccion.startswith("Brechas") and re.match(r"B\d$", k):
        brechas[k] = limpio(val)

# Hoja Leyenda: significado de veredictos y frentes.
sig_veredicto, sig_frente = {}, {}
for r in leyenda:
    if r[0] in VEREDICTOS:
        sig_veredicto[r[0]] = {"significado": limpio(r[1]), "accion": limpio(r[2])}
    elif r[0] in ("F1", "F2", "F3", "F5", "IB"):
        sig_frente[r[0]] = limpio(r[1])
sig_frente["MARCO"] = "Marco teórico, caso y apertura."
sig_frente["FUERA"] = "Referencia de la versión 1 que no está en la Matriz Q."

# ---------------------------------------------------------------------------
# Cruce 1: matriz Q contra matriz de contraste, por autor y año
# ---------------------------------------------------------------------------
idx_c = {}
for r in filas_c:
    idx_c.setdefault((norm(r[4]), ), r)
contraste_de, sin_cruce_q = {}, []
usadas = set()
for r in filas_q:
    c = idx_c.get((norm(r[1]), ))
    if c is None and r[4] != "MARCO":
        cand = [x for x in filas_c if clave(x[4]) == clave(r[1])]
        c = cand[0] if len(cand) == 1 else None
    if c is not None:
        contraste_de[r[0]] = c
        usadas.add(c[0])
    elif r[4] != "MARCO":
        sin_cruce_q.append(r)
sin_cruce_c = [c for c in filas_c if c[0] not in usadas]

concepto_de_fila = {}
for cid, _, ids in CONCEPTOS:
    for i in ids:
        if i in concepto_de_fila:
            avisar("la fila %s de Precedencias está en dos conceptos" % i)
        concepto_de_fila[i] = cid

# ---------------------------------------------------------------------------
# Cruce 2: referencias de la versión 1 contra la matriz Q (citado en la v1)
# ---------------------------------------------------------------------------
idx_q = {}
for r in filas_q:
    idx_q.setdefault(clave(r[1]), r)
cita_de, fuera_matriz, cruce_por_titulo = {}, [], []
for t in refs_v1:
    cab = re.match(r"^(.{0,140}?\(([^)]*)\))", t).group(1)
    r = idx_q.get(clave(cab))
    if r is None:  # segundo intento: mismo primer autor y mismo título (año distinto)
        for x in filas_q:
            if clave(x[1])[0] == clave(cab)[0] and norm(x[2])[:40] in norm(t):
                r = x
                cruce_por_titulo.append((x[1], cab))
                break
    if r is None:  # tercer intento: fila compuesta ("A (2025) y B (2025)")
        for x in filas_q:
            if " y " + clave(cab)[0] + "," in norm(x[1]) and clave(cab)[1] in str(x[1]):
                r = x
                break
    if r is not None:
        cita_de.setdefault(r[0], []).append(t)
    else:
        fuera_matriz.append(t)

# ---------------------------------------------------------------------------
# Niveles desde jerarquia_autores.py
# ---------------------------------------------------------------------------
def primer_nombre(n):
    return norm(n.lstrip("*").split(" y ")[0].split(" et al")[0]).strip()

nucleo = primer_nombre(J["NUCLEO"][0])
interloc = {primer_nombre(n): limpio(re.sub(r"<[^>]+>", "", d)) for n, d in J["INTERLOCUTORES"]}
fuentes = [primer_nombre(n) for n in J["FUENTES"]]
apoyos = {primer_nombre(n): limpio(d) for n, d in J.get("APOYOS", [])}   # nivel decidido el 5 de diciembre de 2026
trasfondo = {}
for grupo, nombres in J["TRASFONDO"]:
    for n in nombres:
        trasfondo[primer_nombre(n)] = grupo
campo = {}   # (pregunta, primer apellido) -> destacado
titulo_pregunta = {}
for q, titulo, nombres in J["CAMPO"]:
    titulo_pregunta[q] = titulo
    for n in nombres:
        campo[(q, primer_nombre(n))] = n.startswith("*")
campo_visto = set()

def nivel_de(apellido, frente, pregunta, citado, autor_completo):
    """Devuelve (nivel, destacado, grupo de trasfondo)."""
    en_marco = frente in ("MARCO", "FUERA")
    if en_marco and apellido == nucleo:
        return "nucleo", False, ""
    if apellido in interloc:
        return "interlocutores", False, ""
    if en_marco and apellido in apoyos:
        return "apoyos", False, ""
    if en_marco and apellido in fuentes:
        return "fuentes", False, ""
    if en_marco and apellido in trasfondo:
        return "trasfondo", False, trasfondo[apellido]
    if pregunta in titulo_pregunta:
        dest = False
        for (q, n), d in campo.items():
            if q == pregunta and (apellido == n or apellido.startswith(n + " ") or (" y " + n + ",") in norm(autor_completo)):
                campo_visto.add((q, n))
                dest = dest or d
        if citado:
            return "campo", dest, ""
        return "respaldo", False, ""
    return "propios", False, ""

# ---------------------------------------------------------------------------
# Nodos y aristas
# ---------------------------------------------------------------------------
nodos, aristas = [], []
def arista(tipo, o, d, **extra):
    aristas.append(dict(id="e%d" % len(aristas), tipo=tipo, source=o, target=d, **extra))

nodos.append(dict(id="PI", clase="general", label="Pregunta de investigación", texto=pregunta_general))
for q in sorted(subpreguntas):
    nodos.append(dict(id=q, clase="pregunta", label=q, titulo=titulo_pregunta.get(q, ""),
                      texto=subpreguntas[q], sintesis=sintesis.get(q, ""), pregunta=q))
    arista("subpregunta", "PI", q)
for cid, nombre, ids in CONCEPTOS:
    red = [dict(n=c[0], autor=limpio(c[4]), tesis=limpio(c[2]), veredicto=c[3]) for c in filas_c if c[0] in ids]
    preguntas = [q for q, cs in PREGUNTA_CONCEPTO.items() if cid in cs]
    nodos.append(dict(id=cid, clase="concepto", label=nombre, redacciones=red, pregunta=preguntas[0] if preguntas else ""))
for q, cs in PREGUNTA_CONCEPTO.items():
    for c in cs:
        arista("responde", q, c)
for b in sorted(brechas):
    nodos.append(dict(id=b, clase="brecha", label=b, texto=brechas[b]))
    for c in BRECHA_CONCEPTO.get(b, []):
        arista("brecha", b, c)

por_apellido = {}
def nodo_trabajo(nid, autor, titulo, publicacion, frente, veredicto, pregunta, citado, **extra):
    ap = clave(autor)[0]
    nivel, dest, gtras = nivel_de(ap, frente, pregunta, citado, autor)
    n = dict(id=nid, clase="trabajo", label=etiqueta(autor), autor=limpio(autor), titulo=limpio(titulo),
             publicacion=limpio(publicacion), frente=frente, veredicto=veredicto or "", pregunta=pregunta,
             nivel=nivel, destacado=dest, citado=citado, grupo_trasfondo=gtras, **extra)
    nodos.append(n)
    por_apellido.setdefault(ap, []).append(n)
    return n

for r in filas_q:
    c = contraste_de.get(r[0])
    pert, rig = r[8], r[9]
    val = r[10] if isinstance(r[10], (int, float)) else ((pert + rig) / 2 if pert and rig else None)
    preg = r[6] if r[6] in subpreguntas else "MARCO"
    citas = cita_de.get(r[0], [])
    n = nodo_trabajo("T%d" % r[0], r[1], r[2], r[3], r[4], r[5], preg, bool(citas),
                     en_matriz=True, que_responde=limpio(r[7]), pertinencia=pert, rigor=rig, valoracion=val,
                     afirmaciones=r[11], verificacion=limpio(r[13]), enlace=limpio(r[14]),
                     referencia_v1=[limpio(t) for t in citas],
                     tesis=limpio(c[2]) if c else "", hallazgo=limpio(c[8]) if c else "",
                     diferencia=limpio(c[9]) if c else "", seccion=limpio(c[11]) if c else "")
    if preg != "MARCO":
        arista("pregunta", n["id"], preg)
    if c:
        cid = concepto_de_fila.get(c[0])
        if cid:
            n["concepto"] = cid
            arista("tesis", n["id"], cid, veredicto=c[3])
        else:
            avisar("la fila %s de Precedencias (%s) no tiene concepto asignado" % (c[0], c[4]))

k = 0
for t in fuera_matriz:
    if norm(t).startswith(FUERA_DEL_MAPA):
        continue
    k += 1
    m = re.match(r"^(.{0,140}?\([^)]*\))\.\s*(.*)$", t)
    autor, resto = m.group(1), m.group(2)
    enlace = re.search(r"https?://\S+$", t)
    preg = "MARCO"
    for (q, nom) in campo:
        if nom == clave(autor)[0] or clave(autor)[0].startswith(nom + " "):
            preg = q
    n = nodo_trabajo("X%d" % k, autor, re.sub(r"https?://\S+$", "", resto).strip(), "", "FUERA", "", preg, True,
                     en_matriz=False, referencia_v1=[limpio(t)], enlace=enlace.group(0) if enlace else "")
    if preg != "MARCO":
        arista("pregunta", n["id"], preg, origen="jerarquia_autores.py")

# Nodos de autor para quienes tienen varias obras en el mapa (núcleo e interlocutores).
ejes = {}
for ap in [nucleo] + list(interloc):
    obras = por_apellido.get(ap, [])
    if len(obras) > 1:
        hid = "A_" + ap.upper()
        nombre = J["NUCLEO"][0] if ap == nucleo else [n for n, _ in J["INTERLOCUTORES"] if primer_nombre(n) == ap][0]
        pieza = limpio(J["NUCLEO"][1]) if ap == nucleo else interloc[ap]
        nodos.append(dict(id=hid, clase="autor", label=nombre, nivel="nucleo" if ap == nucleo else "interlocutores",
                          pieza=pieza, citado=True, obras=[o["id"] for o in obras]))
        ejes[ap] = hid
        for o in obras:
            arista("obra", hid, o["id"])
    elif len(obras) == 1:
        ejes[ap] = obras[0]["id"]
        obras[0]["pieza"] = limpio(J["NUCLEO"][1]) if ap == nucleo else interloc[ap]
    else:
        avisar("sin obras en el mapa para %s" % ap)

for n in nodos:
    if n.get("nivel") == "apoyos":
        n["pieza"] = apoyos[clave(n["autor"])[0]]

# Fundamento y diálogo, según la redacción de la pregunta de investigación.
arista("fundamenta", ejes[nucleo], "PI")
for ap in interloc:
    if ap in ejes:
        arista("dialoga", ejes[ap], "PI")
# Aportes de interlocutores, fuentes y trasfondo a los conceptos.
for ap, cs in APORTES.items():
    if ap in ejes:
        origen = [ejes[ap]]
    else:
        origen = [o["id"] for o in por_apellido.get(ap, []) if o["frente"] in ("MARCO", "FUERA")]
    if not origen:
        avisar("sin nodo para el aporte de %s" % ap)
    for o in origen:
        for c in cs:
            arista("aporta", o, c)
ya = {(a["source"], a["target"]) for a in aristas if a["tipo"] == "aporta"}
for n in nodos:
    if n.get("clase") != "trabajo":
        continue
    if n["nivel"] == "fuentes" and (n["id"], CONCEPTO_FUENTES) not in ya:
        arista("aporta", n["id"], CONCEPTO_FUENTES)
    if n["nivel"] == "trasfondo" and n["grupo_trasfondo"] in TRASFONDO_CONCEPTO:
        par = (n["id"], TRASFONDO_CONCEPTO[n["grupo_trasfondo"]])
        if par not in ya:
            arista("aporta", *par, origen="grupo de trasfondo")

# Grupos para el agrupamiento (nodos compuestos).
NOMBRE_FRENTE = {"MARCO": "Marco, caso y apertura", "FUERA": "Citado en la v1, fuera de la matriz"}
NOMBRE_V = {"ALIADO": "Aliado", "CONVERGE": "Converge", "COMPITE": "Compite", "REFUTA": "Refuta", "AMENAZA": "Amenaza",
            "PRECEDE": "Precede", "NINGUNO": "Marco, fuentes y trasfondo"}
# Cada vista es una lista de grupos (id, rótulo, fila, banda). La página reparte los grupos en filas:
# con fila fija cuando se da, y si no por peso, en el orden de la lista. La banda es un grupo de grupos.
def G(gid, rotulo, fila=None, banda=None):
    return dict(id=gid, label=rotulo, fila=fila, banda=banda)

vistas = {
    "pregunta": dict(nombre="Por pregunta", grupos=[
        G("G_Q1", "Q1 · " + titulo_pregunta.get("Q1", ""), 0), G("G_Q2", "Q2 · " + titulo_pregunta.get("Q2", ""), 0),
        G("G_M_NI", "Núcleo, interlocutores y apoyos", 1), G("G_M_FU", "Fuentes del criterio", 1),
        G("G_M_TR", "Trasfondo", 1), G("G_M_PR", "Propios y apertura", 1),
        G("G_Q3", "Q3 · " + titulo_pregunta.get("Q3", ""), 2), G("G_Q4", "Q4 · " + titulo_pregunta.get("Q4", ""), 2)]),
    "tema": dict(nombre="Por tema", grupos=
        [G("G_T_" + c, n, 0) for c, n, _ in CONCEPTOS[:3]]
        + [G("G_T_EST", "Preguntas y núcleo", 1)] + [G("G_T_" + c, n, 1) for c, n, _ in CONCEPTOS[3:4]]
        + [G("G_T_" + c, n, 1) for c, n, _ in CONCEPTOS[5:7]] + [G("G_T_MARCO", "Marco sin tesis asignada", 1)]
        + [G("G_T_" + c, n, 2) for c, n, _ in (CONCEPTOS[4], CONCEPTOS[7], CONCEPTOS[8])]),
    "postura": dict(nombre="Por postura", altos=[0.28, 0.41, 0.31], bandas=[dict(id="B_" + k, label=n) for k, n, _ in POSTURAS], grupos=
        [G("G_V_ALIADO", "Aliado", 0, "B_aporta"), G("G_V_CONVERGE", "Converge", 0, "B_aporta"),
         G("G_V_PRECEDE", "Precede", 0, "B_antecede"),
         G("G_EST", "Preguntas y conceptos", 1), G("G_V_NINGUNO", "Marco, fuentes y trasfondo", 1, "B_sin"),
         G("G_V_COMPITE", "Compite", 2, "B_disputa"), G("G_V_REFUTA", "Refuta", 2, "B_disputa"),
         G("G_V_AMENAZA", "Amenaza", 2, "B_disputa")]),
    "nivel": dict(nombre="Por nivel", grupos=
        [G("G_campo", "Campo citado", 0), G("G_EST", "Preguntas y conceptos", 0)]
        + [G("G_%s" % k_, dict(NIVELES)[k_], 1) for k_ in ("nucleo", "interlocutores", "apoyos", "fuentes", "propios")]
        + [G("G_respaldo", "Respaldo en matriz", 2), G("G_trasfondo", "Trasfondo", 2)]),
    "frente": dict(nombre="Por frente", grupos=
        [G("G_F1", "F1", 0), G("G_F2", "F2", 0), G("G_EST", "Preguntas y conceptos", 1),
         G("G_MARCO", NOMBRE_FRENTE["MARCO"], 1), G("G_FUERA", NOMBRE_FRENTE["FUERA"], 1),
         G("G_F3", "F3", 2), G("G_F5", "F5", 2), G("G_IB", "IB", 2)]),
}
MARCO_GRUPO = {"nucleo": "G_M_NI", "interlocutores": "G_M_NI", "apoyos": "G_M_NI", "fuentes": "G_M_FU",
               "trasfondo": "G_M_TR", "propios": "G_M_PR", "campo": "G_M_PR", "respaldo": "G_M_PR"}
aporta_a, eje_de = {}, {}
for a in aristas:
    if a["tipo"] == "aporta":
        aporta_a.setdefault(a["source"], []).append(a["target"])
    elif a["tipo"] == "obra":
        eje_de[a["target"]] = a["source"]

def grupo_tema(n):
    """Región del tema: el concepto que el trabajo toca; si no toca ninguno, el concepto al que aporta."""
    if n.get("concepto"):
        return "G_T_" + n["concepto"]
    propios = aporta_a.get(n["id"], [])
    if len(propios) == 1:
        return "G_T_" + propios[0]
    del_eje = aporta_a.get(eje_de.get(n["id"]), [])
    if len(del_eje) == 1:
        return "G_T_" + del_eje[0]
    if n.get("nivel") == "nucleo" or propios or del_eje:
        return "G_T_EST"
    return "G_T_MARCO"

for n in nodos:
    cl = n["clase"]
    if cl == "general":
        n["g"] = dict(pregunta="G_M_NI", tema="G_T_EST", postura="G_EST", nivel="G_EST", frente="G_EST")
    elif cl == "brecha":   # la brecha se dibuja junto a su primer concepto
        c0 = BRECHA_CONCEPTO[n["id"]][0]
        q = [q for q, cs in PREGUNTA_CONCEPTO.items() if c0 in cs][0]
        n["g"] = dict(pregunta="G_%s" % q, tema="G_T_" + c0, postura="G_EST", nivel="G_EST", frente="G_EST")
    elif cl == "pregunta":
        n["g"] = dict(pregunta="G_%s" % n["id"], tema="G_T_EST", postura="G_EST", nivel="G_EST", frente="G_EST")
    elif cl == "concepto":
        n["g"] = dict(pregunta="G_%s" % n["pregunta"], tema="G_T_" + n["id"], postura="G_EST", nivel="G_EST", frente="G_EST")
    elif cl == "autor":
        n["g"] = dict(pregunta="G_M_NI", tema=grupo_tema(n), postura="G_V_NINGUNO", nivel="G_%s" % n["nivel"], frente="G_MARCO")
    else:
        gp = "G_%s" % n["pregunta"] if n["pregunta"] != "MARCO" else MARCO_GRUPO[n["nivel"]]
        n["g"] = dict(pregunta=gp, tema=grupo_tema(n), postura="G_V_%s" % (n["veredicto"] or "NINGUNO"),
                      nivel="G_%s" % n["nivel"], frente="G_%s" % n["frente"])
        n["postura"] = ([k for k, _, vs in POSTURAS if n["veredicto"] in vs] or ["sin"])[0]
for v, d in vistas.items():
    ids = {g["id"] for g in d["grupos"]}
    for n in nodos:
        if n["g"][v] not in ids:
            avisar("grupo %s sin definir en la vista %s (%s)" % (n["g"][v], v, n["label"]))

# ---------------------------------------------------------------------------
# Informe en consola
# ---------------------------------------------------------------------------
from collections import Counter
print("referencias en la v1:", len(refs_v1), "| filas de la matriz citadas:", len(cita_de),
      "| filas de la matriz sin cita:", len(filas_q) - len(cita_de))
print("cruces por título con año distinto:", cruce_por_titulo)
print("referencias de la v1 fuera de la matriz:", len(fuera_matriz),
      "| fuera del mapa:", [t[:40] for t in fuera_matriz if norm(t).startswith(FUERA_DEL_MAPA)])
print("filas Q (no MARCO) sin fila en contraste:", [(r[0], r[1]) for r in sin_cruce_q])
print("filas de contraste sin fila en Q:", [(c[0], c[4]) for c in sin_cruce_c])
print("nombres de CAMPO (jerarquia_autores.py) sin nodo:", sorted(set(campo) - campo_visto))
print("citados con pregunta que no están en CAMPO:", [n["label"] for n in nodos if n.get("nivel") == "campo"
      and not any(q == n["pregunta"] and (clave(n["autor"])[0] == nm or clave(n["autor"])[0].startswith(nm + " ") or (" y " + nm + ",") in norm(n["autor"])) for (q, nm) in campo)])
print("nodos:", dict(Counter(n["clase"] for n in nodos)), "total", len(nodos))
print("niveles:", dict(Counter(n.get("nivel") for n in nodos if n["clase"] in ("trabajo", "autor"))))
print("destacados:", [n["label"] for n in nodos if n.get("destacado")])
print("aristas:", dict(Counter(a["tipo"] for a in aristas)), "total", len(aristas))
print("tesis por veredicto:", dict(Counter(a["veredicto"] for a in aristas if a["tipo"] == "tesis")))
tab = Counter((n.get("concepto"), n["pregunta"]) for n in nodos if n.get("concepto"))
for cid, nombre, ids in CONCEPTOS:
    print("  %-50s %2d  %s" % (nombre, len(ids), {q: v for (c, q), v in sorted(tab.items()) if c == cid}))
print("\nMatriz cruzada, concepto por veredicto:")
print("  %-50s %s  total" % ("", " ".join("%-8s" % v[:8] for v in VEREDICTOS)))
for cid, nombre, ids in CONCEPTOS:
    fila = [sum(1 for n in nodos if n.get("concepto") == cid and n["veredicto"] == v) for v in VEREDICTOS]
    print("  %-50s %s  %d" % (nombre, " ".join("%-8d" % x for x in fila), sum(fila)))
print("  %-50s %s  %d" % ("Total", " ".join("%-8d" % sum(1 for n in nodos if n.get("concepto") and n["veredicto"] == v) for v in VEREDICTOS),
      sum(1 for n in nodos if n.get("concepto"))))
print("postura:", dict(Counter(n["postura"] for n in nodos if n["clase"] == "trabajo")))
if "--tesis" in sys.argv:
    for cid, nombre, ids in CONCEPTOS:
        print("\n" + nombre)
        for c in filas_c:
            if c[0] in ids:
                print("   %2d %-9s %-28s %s" % (c[0], c[3], etiqueta(c[4]), limpio(c[2])))

datos = dict(
    nodos=nodos, aristas=aristas, vistas=vistas,
    niveles=NIVELES, veredictos=VEREDICTOS, posturas=POSTURAS, sig_veredicto=sig_veredicto, sig_frente=sig_frente,
    conceptos=[dict(id=c, nombre=n) for c, n, _ in CONCEPTOS],
    rutas=[dict(id=q, nombre=titulo_pregunta.get(q, q), texto=subpreguntas[q]) for q in sorted(subpreguntas)],
    pregunta_general=pregunta_general,
    cifras=dict(matriz=len(filas_q), contraste=len(filas_c), refs_v1=len(refs_v1), citadas=len(cita_de),
                respaldo=len(filas_q) - len(cita_de)),
)

REDIRIGE = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Mapa de conocimiento del proyecto</title>
<meta http-equiv="refresh" content="0; url=../docs/mapa.html"></head>
<body style="font-family:'PT Sans',Arial,sans-serif;background:#FCFBF8;color:#233848;padding:24px">
<p>El mapa de conocimiento está en <a href="../docs/mapa.html" style="color:#416174">docs/mapa.html</a>.</p>
</body></html>
"""

def escribir(plantilla):
    incrustado = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pagina = plantilla.replace("__DATOS__", incrustado)
    assert chr(171) not in pagina and chr(187) not in pagina
    for privado in ("Users" + chr(92), "/Users/", "Dropbox", "@usantotomas", "@fiscalia", "@gmail"):
        assert privado not in pagina, "la página no debe llevar rutas locales ni correos: " + privado
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    open(SALIDA, "w", encoding="utf8").write(pagina)
    open(REDIRECCION, "w", encoding="utf8").write(REDIRIGE)
    print("escrito docs/mapa.html | %d KB | y la redirección en artefactos/mapa_conocimiento.html" % (len(pagina.encode("utf8")) // 1024))

# ---------------------------------------------------------------------------
# Plantilla de la página (HTML, CSS y JavaScript). __DATOS__ se reemplaza por el JSON.
# ---------------------------------------------------------------------------
PLANTILLA = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa de conocimiento del proyecto</title>
<meta name="author" content="Carlos Isaac Zainea Maya">
<meta name="description" content="Mapa interactivo del campo bibliográfico del proyecto doctoral, por pregunta, por tema y por postura frente a la tesis.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=PT+Sans:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.4/cytoscape.min.js"></script>
<script src="https://unpkg.com/layout-base@2.0.1/layout-base.js"></script>
<script src="https://unpkg.com/cose-base@2.2.0/cose-base.js"></script>
<script src="https://unpkg.com/cytoscape-fcose@2.2.0/cytoscape-fcose.js"></script>
<style>
:root{--v9:#304958;--v7:#416174;--v6:#566E7C;--v5:#547080;--v4:#BDCBD0;--v3:#E2E8E8;--v2:#E8EEF0;--papel:#FCFBF8;--tinta:#233848;--izq:262px;--der:372px}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:var(--papel);color:var(--tinta);font-family:"PT Sans",Arial,sans-serif;font-size:14px;line-height:1.4;display:flex;flex-direction:column;overflow:hidden}
header{display:flex;align-items:center;gap:12px;padding:8px 14px;border-bottom:1px solid var(--v3);flex:0 0 auto}
header h1{font-family:"Helvetica Neue","PT Sans",Arial,sans-serif;font-size:20px;line-height:1.15;margin:0;color:var(--v7)}
header p{margin:1px 0 0 0;font-size:12.5px;color:var(--v9)}
header .tit{flex:1;min-width:0}
header nav{display:flex;gap:12px;font-size:13px;white-space:nowrap}
button{font:inherit;color:var(--v9);background:var(--papel);border:1px solid var(--v5);border-radius:6px;padding:4px 10px;cursor:pointer}
button:hover{background:var(--v2)}
button.activo{background:var(--v7);color:var(--papel);border-color:var(--v7)}
button:focus-visible,li:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:2px solid var(--v9);outline-offset:2px}
main{flex:1;display:flex;min-height:0;position:relative}
aside{flex:0 0 auto;overflow-y:auto;background:var(--papel)}
#controles{width:var(--izq);border-right:1px solid var(--v3);padding:12px 14px 20px 14px}
#ficha{width:var(--der);border-left:1px solid var(--v3);display:flex;flex-direction:column;overflow:hidden}
#pestanas{display:flex;gap:4px;padding:8px 12px 0 12px;border-bottom:1px solid var(--v3);flex:0 0 auto}
#pestanas button{border-radius:6px 6px 0 0;border-bottom:0;padding:5px 12px}
#cuerpo{flex:1;overflow-y:auto;padding:12px 14px 22px 14px}
aside.cerrado{display:none !important}
#lienzo{flex:1;min-width:0;display:flex;flex-direction:column}
#barra{display:flex;align-items:center;gap:6px;padding:7px 10px 5px 10px;flex-wrap:wrap}
#barra .sep{flex:1}
#barra .rot{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--v7);font-weight:700;margin-right:2px}
#vistas{display:flex;gap:0}
#vistas button{border-radius:0;margin-left:-1px}
#vistas button:first-child{border-radius:6px 0 0 6px;margin-left:0}
#vistas button:last-child{border-radius:0 6px 6px 0}
#franja{display:flex;align-items:stretch;gap:2px;height:24px;margin:0 10px 4px 10px}
#franja button{border-radius:3px;padding:0 6px;font-size:11.5px;line-height:22px;white-space:nowrap;overflow:hidden;text-overflow:clip;min-width:0;border:1px solid var(--v9)}
#franja .hueco{width:8px;flex:0 0 8px}
#franja button.sel{outline:2px solid var(--tinta);outline-offset:1px}
.t-ALIADO{background:var(--v9);color:var(--papel)}
.t-CONVERGE{background:var(--v6);color:var(--papel)}
.t-COMPITE{background:repeating-linear-gradient(135deg,var(--v4) 0 6px,var(--v3) 6px 9px);color:var(--tinta)}
.t-REFUTA{background:repeating-linear-gradient(135deg,var(--v3) 0 4px,var(--papel) 4px 7px);color:var(--tinta)}
.t-AMENAZA{background:repeating-linear-gradient(90deg,var(--v2) 0 3px,var(--papel) 3px 6px);color:var(--tinta)}
.t-PRECEDE{background:var(--papel);color:var(--v9);border-style:dotted !important}
#escena{flex:1;position:relative;min-height:0}
#cy{position:absolute;inset:0}
h2{font-family:"Helvetica Neue","PT Sans",Arial,sans-serif;font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--v7);margin:14px 0 5px 0;padding-top:9px;border-top:1px solid var(--v3)}
#controles h2:first-child,#cuerpo h2:first-child{margin-top:0;padding-top:0;border-top:0}
h3{font-size:17px;line-height:1.2;margin:0 0 4px 0;color:var(--v9)}
label{display:flex;align-items:flex-start;gap:6px;margin:2px 0;cursor:pointer}
label input{margin:3px 0 0 0;accent-color:var(--v7)}
label .n{margin-left:auto;color:var(--v5);font-size:12px}
select,input[type=search]{font:inherit;width:100%;padding:5px 7px;border:1px solid var(--v5);border-radius:6px;background:#fff;color:var(--tinta)}
.rutas{display:grid;gap:5px;margin-top:6px}
.rutas button{text-align:left;line-height:1.2;padding:5px 8px}
.rutas button b{display:inline-block;min-width:26px}
.fila-botones{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
#hallados{margin:4px 0 0 0;padding:0;list-style:none;max-height:170px;overflow:auto}
#hallados li{padding:2px 4px;cursor:pointer;border-radius:4px}
#hallados li:hover{background:var(--v2)}
.chico{font-size:12.5px;color:var(--v9)}
.campo{margin:9px 0 0 0}
.campo dt{font-size:11.5px;text-transform:uppercase;letter-spacing:.04em;color:var(--v5);font-weight:700}
.campo dd{margin:1px 0 0 0;overflow-wrap:anywhere}
.sello{display:inline-block;border:1px solid var(--v5);border-radius:10px;padding:0 8px;font-size:12px;color:var(--v9);margin:0 4px 4px 0;background:var(--v2)}
.sello.fuerte{background:var(--v7);color:var(--papel);border-color:var(--v7)}
.sello.hueco{background:transparent;border-style:dashed}
a{color:var(--v7)}
.barras{display:grid;grid-template-columns:auto 1fr auto;gap:3px 8px;align-items:center}
.barra{height:8px;background:var(--v2);border-radius:4px;overflow:hidden}
.barra i{display:block;height:100%;background:var(--v7)}
.lista{margin:4px 0 0 0;padding:0;list-style:none}
.lista li{padding:3px 4px;border-radius:4px;cursor:pointer;display:flex;gap:6px;align-items:baseline;flex-wrap:wrap}
.lista li:hover{background:var(--v2)}
.lista li .v{margin-left:auto;font-size:11.5px;color:var(--v5);white-space:nowrap}
.lista li .q{flex-basis:100%;font-size:12.5px;color:var(--v9);font-weight:400}
.lista li.dest{font-weight:700}
.ley{display:grid;grid-template-columns:30px 1fr;gap:4px 8px;align-items:center;font-size:12.5px}
.ley svg{display:block}
.ley .cab{grid-column:1 / -1;font-weight:700;color:var(--v9);margin-top:4px}
.tira{display:flex;gap:2px;height:16px;margin:4px 0 2px 0}
.tira span{display:block;border:1px solid var(--v9);border-radius:2px;min-width:3px}
table.matriz{border-collapse:separate;border-spacing:2px;width:100%;font-size:12.5px;table-layout:fixed}
table.matriz th{font-weight:700;color:var(--v9);text-align:center;padding:1px 0;line-height:1.15}
table.matriz thead th.g{border-bottom:2px solid var(--v7);font-size:11.5px;text-transform:uppercase;letter-spacing:.03em}
table.matriz thead th.g.dis{border-bottom-style:dashed}
table.matriz thead th.g.ant{border-bottom-style:dotted}
table.matriz col.c0{width:112px}
table.matriz button{width:100%;padding:3px 0;border-radius:4px;border:1px solid var(--v3);line-height:1.15;min-height:26px}
table.matriz tbody th button,table.matriz tfoot th button{text-align:left;padding:3px 5px;border-color:transparent;background:transparent;font-weight:700;font-size:12px}
table.matriz thead button{border-color:transparent;background:transparent;font-weight:700;font-size:11.5px;padding:2px 0}
table.matriz button:hover{border-color:var(--v9)}
table.matriz button.sel{outline:2px solid var(--tinta);outline-offset:1px}
table.matriz td.tot button{background:transparent;border-color:transparent;font-weight:700;color:var(--v9)}
.pasos{display:flex;align-items:center;gap:8px;margin:0 0 10px 0}
.pasos .n{flex:1;text-align:center;font-size:12.5px;color:var(--v9)}
.puntos{display:flex;gap:4px;justify-content:center;margin:0 0 10px 0}
.puntos button{width:22px;height:8px;padding:0;border-radius:4px;border-color:var(--v5)}
#aviso{display:none;position:absolute;left:12px;right:12px;top:12px;z-index:9;background:#fff;border:1px solid var(--v7);border-radius:8px;padding:10px 12px}
#pista{position:absolute;z-index:8;pointer-events:none;background:var(--v9);color:var(--papel);padding:5px 9px;border-radius:6px;font-size:12.5px;line-height:1.3;max-width:300px;display:none}
#pista b{font-weight:700}
#pista i{font-style:normal;opacity:.85}
#estado{position:absolute;left:10px;bottom:8px;z-index:5;font-size:12px;color:var(--v9);background:rgba(252,251,248,.85);padding:2px 8px;border-radius:5px}
#zoom{position:absolute;right:10px;bottom:8px;z-index:5;display:flex;gap:4px}
#zoom button{padding:2px 9px;background:rgba(252,251,248,.9)}
.pie{margin-top:14px;padding-top:8px;border-top:1px solid var(--v3);font-size:12px;color:var(--v9)}
kbd{font:inherit;font-size:11.5px;border:1px solid var(--v4);border-radius:3px;padding:0 4px;background:#fff}
@media (max-width:980px){
  header h1{font-family:"Helvetica Neue","PT Sans",Arial,sans-serif;font-size:16px} header p{display:none} header nav{gap:8px;font-size:12px}
  aside{position:absolute;top:0;bottom:0;z-index:7;box-shadow:0 0 18px rgba(48,73,88,.25);max-width:90vw}
  #controles{left:0} #ficha{right:0}
  #barra .rot{display:none}
  #vistas button{padding:4px 7px}
}
@media (prefers-reduced-motion:reduce){*{transition:none !important}}
</style>
</head>
<body>
<header>
  <button id="b-izq" class="activo" title="Mostrar u ocultar los filtros" aria-controls="controles">Filtros</button>
  <div class="tit">
    <h1>Mapa de conocimiento del proyecto</h1>
    <p>Criterios de validación epistémica de las agencias para el razonamiento artificial desde la hermenéutica de Ricœur · Carlos Isaac Zainea Maya · Doctorado en Filosofía</p>
  </div>
  <nav aria-label="Otras páginas"><a href="index.html">Presentación</a><a href="jerarquia.html">Jerarquía</a></nav>
  <button id="b-der" class="activo" title="Mostrar u ocultar el panel" aria-controls="ficha">Panel</button>
</header>
<main>
  <aside id="controles" aria-label="Filtros y caminos">
    <h2>Buscar por autor</h2>
    <input type="search" id="buscar" placeholder="Apellido, por ejemplo Floridi" autocomplete="off" aria-label="Buscar por autor">
    <ul id="hallados"></ul>

    <h2>Caminos</h2>
    <div class="chico">Un camino resalta la línea que va de Ricœur y los interlocutores a los trabajos que tocan una pregunta o un concepto, y atenúa lo demás.</div>
    <div class="rutas" id="rutas"></div>
    <select id="camino" style="margin-top:7px" aria-label="Camino por pregunta o concepto"></select>
    <div class="fila-botones"><button id="limpiar">Quitar el resalte</button></div>

    <h2>Qué se muestra</h2>
    <label><input type="checkbox" id="solo-citado"> <span>Solo lo citado en la versión 1</span></label>
    <label><input type="checkbox" id="ver-pregunta" checked> <span>Aristas de trabajo a pregunta</span></label>
    <label><input type="checkbox" id="ver-brechas"> <span>Las seis brechas</span></label>
    <label><input type="checkbox" id="ver-etiquetas" checked> <span>Etiquetas de todos los trabajos</span></label>
    <div class="fila-botones"><button id="plegar">Plegar los conceptos</button><button id="reordenar">Reordenar</button></div>

    <h2>Nivel</h2><div id="f-nivel"></div>
    <h2>Veredicto</h2><div id="f-veredicto"></div>
    <h2>Pregunta</h2><div id="f-pregunta"></div>
    <div class="fila-botones"><button id="todo">Restablecer filtros</button></div>

    <h2>Teclado</h2>
    <div class="chico"><kbd>1</kbd> a <kbd>5</kbd> cambian la vista, <kbd>/</kbd> busca, <kbd>+</kbd> y <kbd>-</kbd> acercan y alejan, <kbd>0</kbd> encuadra, <kbd>Esc</kbd> quita el resalte, y las flechas avanzan o retroceden el recorrido.</div>
  </aside>

  <div id="lienzo">
    <div id="barra">
      <span class="rot">Vista</span>
      <div id="vistas" role="group" aria-label="Vista del mapa"></div>
      <span class="sep"></span>
      <button id="b-matriz" title="Matriz de temas por postura">Matriz</button>
      <button id="b-recorrido" title="Recorrido guiado por el argumento">Recorrido</button>
      <button id="restablecer" title="Volver al estado inicial">Restablecer</button>
    </div>
    <div id="franja" role="group" aria-label="Postura de los trabajos a la vista frente a la tesis"></div>
    <div id="escena">
      <div id="cy" role="img" aria-label="Grafo de preguntas, conceptos y trabajos del proyecto"></div>
      <div id="aviso"></div>
      <div id="pista"></div>
      <div id="estado"></div>
      <div id="zoom"><button id="z-mas" title="Acercar">+</button><button id="z-menos" title="Alejar">−</button><button id="encuadrar" title="Encuadrar">Encuadrar</button></div>
    </div>
  </div>

  <aside id="ficha" aria-label="Panel de ficha, matriz y recorrido">
    <div id="pestanas" role="tablist">
      <button data-p="ficha" role="tab">Ficha</button><button data-p="matriz" role="tab">Matriz</button><button data-p="recorrido" role="tab">Recorrido</button>
    </div>
    <div id="cuerpo"></div>
  </aside>
</main>

<script type="application/json" id="datos">__DATOS__</script>
<script>
(function(){
"use strict";
var D = JSON.parse(document.getElementById("datos").textContent);
var C = {v9:"#304958", v7:"#416174", v6:"#566E7C", v5:"#547080", v4:"#BDCBD0", v3:"#E2E8E8", v2:"#E8EEF0", papel:"#FCFBF8", tinta:"#233848"};
var $ = function(id){ return document.getElementById(id); };
function esc(s){ return String(s == null ? "" : s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); }
function norm(s){ return String(s).replace(/œ/g, "oe").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
var aviso = function(t){ var a = $("aviso"); a.style.display = "block"; a.innerHTML += "<div>" + esc(t) + "</div>"; document.body.dataset.error = (document.body.dataset.error || "") + " | " + t; };
window.addEventListener("error", function(e){ aviso("Error de la página. " + (e.message || "")); });

if (typeof cytoscape === "undefined"){ aviso("No se pudo cargar Cytoscape.js. La página necesita conexión a internet para traer la biblioteca."); return; }
var hayFcose = false;
try { if (typeof cytoscapeFcose !== "undefined"){ cytoscape.use(cytoscapeFcose); hayFcose = true; } } catch (e) { hayFcose = false; }
var QUIETO = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// ---------- vocabulario visual (una sola gama; el veredicto va en la forma y en el trazo) ----------
var NIVEL = {};
D.niveles.forEach(function(p){ NIVEL[p[0]] = p[1]; });
var RELLENO = {nucleo:C.v9, interlocutores:C.v7, apoyos:C.v6, fuentes:C.v5, campo:C.v4, trasfondo:C.v3, respaldo:C.v2, propios:C.papel};
var BASE = {nucleo:40, interlocutores:34, apoyos:31, fuentes:27, campo:23, trasfondo:21, respaldo:15, propios:20};
var LETRA = {nucleo:17, interlocutores:16, apoyos:15, fuentes:14, campo:12.5, trasfondo:12.5, respaldo:11, propios:12};
var FORMA = {PRECEDE:"rectangle", COMPITE:"diamond", CONVERGE:"ellipse", REFUTA:"triangle", ALIADO:"hexagon", AMENAZA:"star", "":"ellipse"};
var FLECHA = {PRECEDE:"square", COMPITE:"diamond", CONVERGE:"circle", REFUTA:"tee", ALIADO:"triangle", AMENAZA:"vee"};
var TRAZO = {PRECEDE:"solid", COMPITE:"solid", CONVERGE:"solid", REFUTA:"dashed", ALIADO:"dotted", AMENAZA:"dashed"};
var NOMBRE_V = {PRECEDE:"Precede", COMPITE:"Compite", CONVERGE:"Converge", REFUTA:"Refuta", ALIADO:"Aliado", AMENAZA:"Amenaza", NINGUNO:"Sin veredicto (marco y fuentes)"};
var ABREV_V = {ALIADO:"Ali.", CONVERGE:"Con.", COMPITE:"Com.", REFUTA:"Ref.", AMENAZA:"Ame.", PRECEDE:"Pre."};
var NOMBRE_P = {Q1:"Q1", Q2:"Q2", Q3:"Q3", Q4:"Q4", MARCO:"Marco, fuentes y trasfondo"};
var POSTURA = {}, POSTURA_DE = {}, TRAZO_BANDA = {aporta:"solid", disputa:"dashed", antecede:"dotted", sin:"solid"};
D.posturas.forEach(function(p){ POSTURA[p[0]] = {nombre:p[1], veredictos:p[2]}; p[2].forEach(function(v){ POSTURA_DE[v] = p[0]; }); });
var ORDEN_VISTAS = ["pregunta", "tema", "postura", "nivel", "frente"];

var porId = {};
D.nodos.forEach(function(n){ porId[n.id] = n; });
var titQ = {};
D.rutas.forEach(function(r){ titQ[r.id] = r.nombre; });
var trabajos = D.nodos.filter(function(n){ return n.clase === "trabajo"; });
var conTesis = trabajos.filter(function(n){ return n.concepto; });
var idxConcepto = {};
D.conceptos.forEach(function(c, i){ idxConcepto[c.id] = i; });

function datosNodo(n){
  var d = {id:n.id, clase:n.clase, nivel:n.nivel || "", veredicto:n.veredicto || "", pregunta:n.pregunta || "", etiqueta:n.label};
  if (n.clase === "trabajo"){
    var t = BASE[n.nivel];
    if ((n.nivel === "campo" || n.nivel === "respaldo") && n.valoracion) t += (n.valoracion - 3) * 4;
    if (n.destacado) t += 5;
    d.w = d.h = Math.max(9, t);
    d.forma = FORMA[n.veredicto || ""];
    if (d.forma === "triangle" || d.forma === "star"){ d.w *= 1.2; d.h *= 1.2; }
    d.relleno = RELLENO[n.nivel];
    d.borde = n.nivel === "respaldo" ? C.v5 : C.v9;
    d.bw = n.destacado ? 3.2 : (n.veredicto ? 1 : 2.6);
    d.bs = n.veredicto ? (n.nivel === "respaldo" ? "dashed" : "solid") : "double";
    d.fs = LETRA[n.nivel] + (n.destacado ? 3.5 : 0);
    d.fw = (n.destacado || n.nivel === "nucleo" || n.nivel === "interlocutores" || n.nivel === "apoyos") ? "bold" : "normal";
    d.fijo = d.fw === "bold" || n.nivel === "fuentes" ? 1 : 0;
  }
  return d;
}
function rotuloGrupo(g, vista){
  var mios = trabajos.filter(function(n){ return n.g[vista] === g.id; });
  if (!mios.length) return g.label;
  if (vista === "tema" && g.id.indexOf("G_T_C_") === 0){
    var con = mios.filter(function(n){ return n.concepto; }).length, resto = mios.length - con;
    return g.label + " · " + con + (resto ? " + " + resto + " de marco" : "");
  }
  return g.label + " · " + mios.length;
}
function elementos(vista){
  var V = D.vistas[vista], els = [];
  (V.bandas || []).forEach(function(b){
    var k = b.id.replace("B_", ""), n = trabajos.filter(function(t){ return t.postura === k; }).length;
    els.push({group:"nodes", data:{id:b.id, clase:"banda", etiqueta:b.label + " · " + n, trazo:TRAZO_BANDA[k] || "solid"}});
  });
  V.grupos.forEach(function(g){
    var d = {id:g.id, clase:"grupo", etiqueta:rotuloGrupo(g, vista), trazo:"dashed", ancho:400};
    if (g.banda) d.parent = g.banda;
    els.push({group:"nodes", data:d});
  });
  D.nodos.forEach(function(n){
    var d = datosNodo(n);
    if (n.g && n.g[vista]) d.parent = n.g[vista];
    els.push({group:"nodes", data:d});
  });
  D.aristas.forEach(function(a){
    els.push({group:"edges", data:{id:a.id, source:a.source, target:a.target, tipo:a.tipo, veredicto:a.veredicto || "",
      flecha:FLECHA[a.veredicto] || "triangle", trazo:TRAZO[a.veredicto] || "solid"}});
  });
  return els;
}

var estilo = [
  {selector:"node", style:{"label":"data(etiqueta)", "font-family":"PT Sans, Arial, sans-serif", "color":C.tinta, "font-size":9,
    "text-valign":"bottom", "text-margin-y":3, "text-outline-color":C.papel, "text-outline-width":2, "min-zoomed-font-size":7.6,
    "background-color":C.v4, "border-color":C.v9, "border-width":1}},
  {selector:"node[clase='trabajo']", style:{"width":"data(w)", "height":"data(h)", "shape":"data(forma)", "background-color":"data(relleno)",
    "border-color":"data(borde)", "border-width":"data(bw)", "border-style":"data(bs)", "font-size":"data(fs)", "font-weight":"data(fw)"}},
  {selector:"node[?fijo]", style:{"min-zoomed-font-size":0}},
  {selector:"node[clase='grupo']", style:{"shape":"round-rectangle", "background-color":C.v2, "background-opacity":0.38, "border-color":C.v4,
    "border-width":1.2, "border-style":"dashed", "text-valign":"top", "text-halign":"center", "text-margin-y":-6, "font-size":23, "font-weight":"bold",
    "color":C.v7, "padding":"14px", "min-zoomed-font-size":4, "text-wrap":"wrap", "text-max-width":"data(ancho)", "line-height":0.95}},
  {selector:"node[clase='banda']", style:{"shape":"round-rectangle", "background-color":C.v3, "background-opacity":0.22, "border-color":C.v7,
    "border-width":3, "border-style":"data(trazo)", "text-valign":"top", "text-halign":"center", "text-margin-y":-8, "font-size":30, "font-weight":"bold",
    "color":C.v9, "padding":"20px", "min-zoomed-font-size":4}},
  {selector:"node[clase='pregunta']", style:{"shape":"ellipse", "width":78, "height":78, "background-color":C.v9, "border-width":0, "color":C.papel,
    "text-valign":"center", "text-margin-y":0, "font-size":30, "font-weight":"bold", "text-outline-width":0, "min-zoomed-font-size":4}},
  {selector:"node[clase='general']", style:{"shape":"round-rectangle", "width":250, "height":56, "background-color":C.v9, "border-width":0, "color":C.papel,
    "text-valign":"center", "text-margin-y":0, "font-size":21, "font-weight":"bold", "text-outline-width":0, "min-zoomed-font-size":4}},
  {selector:"node[clase='concepto']", style:{"shape":"round-rectangle", "width":196, "height":64, "background-color":"#FFFFFF", "border-color":C.v7,
    "border-width":3, "color":C.v9, "text-valign":"center", "text-margin-y":0, "font-size":19, "font-weight":"bold", "text-wrap":"wrap",
    "text-max-width":182, "text-outline-width":0, "min-zoomed-font-size":4}},
  {selector:"node[clase='concepto'].plegado", style:{"border-style":"double", "border-width":6, "background-color":C.v2, "height":78, "font-size":17}},
  {selector:"node[clase='autor']", style:{"shape":"ellipse", "width":70, "height":70, "background-color":C.v7, "border-width":0, "color":C.papel,
    "text-valign":"center", "text-margin-y":0, "font-size":17, "font-weight":"bold", "text-outline-width":0, "min-zoomed-font-size":4}},
  {selector:"node[clase='autor'][nivel='nucleo']", style:{"width":92, "height":92, "background-color":C.v9, "font-size":22}},
  {selector:"node[clase='brecha']", style:{"shape":"tag", "width":44, "height":30, "background-color":C.papel, "border-color":C.v7, "border-style":"dashed",
    "border-width":1.6, "color":C.v9, "text-valign":"center", "text-margin-y":0, "font-size":14, "font-weight":"bold", "text-outline-width":0}},
  {selector:"edge", style:{"curve-style":"bezier", "width":1, "line-color":C.v4, "target-arrow-color":C.v4, "arrow-scale":0.8, "opacity":0.75}},
  {selector:"edge[tipo='pregunta']", style:{"width":0.6, "line-color":C.v3, "target-arrow-shape":"none", "opacity":0.8}},
  {selector:"edge[tipo='tesis']", style:{"width":1.2, "line-color":C.v5, "target-arrow-color":C.v5, "target-arrow-shape":"data(flecha)", "line-style":"data(trazo)"}},
  {selector:"edge[tipo='aporta']", style:{"width":2, "line-color":C.v7, "target-arrow-color":C.v7, "target-arrow-shape":"triangle", "opacity":0.7}},
  {selector:"edge[tipo='responde']", style:{"width":3.4, "line-color":C.v7, "target-arrow-color":C.v7, "target-arrow-shape":"triangle", "opacity":0.95}},
  {selector:"edge[tipo='subpregunta']", style:{"width":2.4, "line-color":C.v9, "target-arrow-color":C.v9, "target-arrow-shape":"triangle", "opacity":0.8}},
  {selector:"edge[tipo='fundamenta']", style:{"width":3.4, "line-color":C.v9, "target-arrow-color":C.v9, "target-arrow-shape":"triangle", "opacity":0.95}},
  {selector:"edge[tipo='dialoga']", style:{"width":1.8, "line-color":C.v9, "target-arrow-color":C.v9, "target-arrow-shape":"triangle", "line-style":"dashed", "opacity":0.85}},
  {selector:"edge[tipo='obra']", style:{"width":1.2, "line-color":C.v5, "line-style":"dotted", "target-arrow-shape":"none"}},
  {selector:"edge[tipo='brecha']", style:{"width":1.2, "line-color":C.v7, "line-style":"dotted", "target-arrow-shape":"triangle", "target-arrow-color":C.v7}},
  {selector:".sin-etiqueta", style:{"label":""}},
  {selector:".oculto", style:{"display":"none"}},
  {selector:"node.atenuado", style:{"opacity":0.13, "text-opacity":0}},
  {selector:"edge.atenuado", style:{"opacity":0.05}},
  {selector:"edge.vivo", style:{"opacity":1, "width":2.2, "line-color":C.v9, "target-arrow-color":C.v9, "z-index":9}},
  {selector:"edge[tipo='pregunta'].vivo", style:{"width":1, "line-color":C.v5}},
  {selector:"edge[tipo='responde'].vivo, edge[tipo='fundamenta'].vivo, edge[tipo='subpregunta'].vivo, edge[tipo='aporta'].vivo", style:{"width":4}},
  {selector:"node.vivo", style:{"text-opacity":1, "min-zoomed-font-size":0, "z-index":10}},
  {selector:"node.tenue", style:{"opacity":0.22}},
  {selector:"edge.tenue", style:{"opacity":0.04}},
  {selector:"node.realce", style:{"opacity":1, "text-opacity":1, "min-zoomed-font-size":0, "z-index":11}},
  {selector:"edge.realce", style:{"opacity":1, "width":2.4, "line-color":C.v9, "target-arrow-color":C.v9, "z-index":11}},
  {selector:"node.elegido", style:{"overlay-color":C.v7, "overlay-opacity":0.22, "overlay-padding":7}},
  {selector:"node.hallado", style:{"overlay-color":C.v9, "overlay-opacity":0.28, "overlay-padding":6, "min-zoomed-font-size":0, "text-opacity":1}}
];

var cy = cytoscape({container:$("cy"), elements:[], style:estilo, minZoom:0.12, maxZoom:4, wheelSensitivity:0.25, boxSelectionEnabled:false});
window.mapa = cy;

// ---------- estado ----------
var E = {vista:"pregunta", niveles:{}, veredictos:{}, preguntas:{}, soloCitado:false, verPregunta:true, verBrechas:false, verEtiquetas:true,
         camino:null, elegido:null, celda:null, paso:null, plegados:{}, pestana:"ficha"};
function filtrosLlenos(){
  D.niveles.forEach(function(p){ E.niveles[p[0]] = true; });
  D.veredictos.concat(["NINGUNO"]).forEach(function(v){ E.veredictos[v] = true; });
  ["Q1","Q2","Q3","Q4","MARCO"].forEach(function(q){ E.preguntas[q] = true; });
}
filtrosLlenos();

function pasaFiltros(n){
  if (n.clase === "trabajo") return E.niveles[n.nivel] && E.veredictos[n.veredicto || "NINGUNO"] && E.preguntas[n.pregunta] && (!E.soloCitado || n.citado);
  if (n.clase === "autor") return E.niveles[n.nivel];
  if (n.clase === "pregunta") return E.preguntas[n.id];
  if (n.clase === "brecha") return E.verBrechas;
  return true;
}
function visible(n){
  if (n.clase === "trabajo" && n.concepto && E.plegados[n.concepto]) return false;
  return pasaFiltros(n);
}

// ---------- conjuntos que se resaltan ----------
var entrantes = {}, salientes = {};
D.aristas.forEach(function(a){ (entrantes[a.target] = entrantes[a.target] || []).push(a); (salientes[a.source] = salientes[a.source] || []).push(a); });
var NUCLEO_ID = (D.aristas.filter(function(a){ return a.tipo === "fundamenta"; })[0] || {}).source;

function conAutor(id, S){ S[id] = 1; (entrantes[id] || []).forEach(function(b){ if (b.tipo === "obra") S[b.source] = 1; }); }
function conjuntoConcepto(c, S){
  S[c] = 1; S.PI = 1; if (NUCLEO_ID) S[NUCLEO_ID] = 1;
  (entrantes[c] || []).forEach(function(a){
    if (a.tipo === "responde" || a.tipo === "aporta" || a.tipo === "tesis") conAutor(a.source, S);
    if (a.tipo === "brecha" && E.verBrechas) S[a.source] = 1;
  });
}
function conjuntoCamino(id){
  var S = {}, n = porId[id];
  if (!n) return S;
  if (n.clase === "concepto") conjuntoConcepto(id, S);
  else if (n.clase === "pregunta"){
    (salientes[id] || []).forEach(function(a){ if (a.tipo === "responde") conjuntoConcepto(a.target, S); });
    Object.keys(S).forEach(function(k){ if (porId[k].clase === "pregunta") delete S[k]; });
    S[id] = 1; S.PI = 1; if (NUCLEO_ID) S[NUCLEO_ID] = 1;
    (entrantes[id] || []).forEach(function(a){ if (a.tipo === "pregunta") conAutor(a.source, S); });
  } else {
    S[id] = 1;
    (entrantes[id] || []).concat(salientes[id] || []).forEach(function(a){ S[a.source] = 1; S[a.target] = 1; });
  }
  return S;
}
function trabajosCelda(c){
  return conTesis.filter(function(n){ return (!c.c || n.concepto === c.c) && (!c.v || c.v.indexOf(n.veredicto) >= 0); });
}
function conjuntoCelda(c){
  var S = {};
  trabajosCelda(c).forEach(function(n){ S[n.id] = 1; S[n.concepto] = 1; });
  if (c.c) S[c.c] = 1;
  return S;
}
var PASOS = [];   // se llena más abajo, con los textos del recorrido
function foco(){
  // devuelve {S, incidentes}: qué nodos quedan vivos y si solo valen las aristas del nodo elegido
  if (E.paso != null && PASOS[E.paso]){ var Sp = PASOS[E.paso].conjunto(); return Sp ? {S:Sp, incidentes:false} : null; }
  if (E.celda) return {S:conjuntoCelda(E.celda), incidentes:false};
  if (E.camino) return {S:conjuntoCamino(E.camino), incidentes:false};
  if (E.elegido) return {S:conjuntoCamino(E.elegido), incidentes:porId[E.elegido].clase !== "concepto" && porId[E.elegido].clase !== "pregunta"};
  return null;
}

function pintar(){
  cy.batch(function(){
    cy.nodes().forEach(function(x){
      var n = porId[x.id()];
      if (!n) return;
      x.toggleClass("oculto", !visible(n));
      x.toggleClass("sin-etiqueta", n.clase === "trabajo" && !E.verEtiquetas && !n.destacado && n.nivel !== "nucleo" && n.nivel !== "interlocutores" && n.nivel !== "apoyos");
      if (n.clase === "concepto"){
        var pleg = !!E.plegados[n.id], k = conTesis.filter(function(t){ return t.concepto === n.id && pasaFiltros(t); }).length;
        x.toggleClass("plegado", pleg);
        x.data("etiqueta", pleg ? n.label + "\n(" + k + " plegados)" : n.label);
      }
    });
    cy.nodes("[clase='grupo']").forEach(function(g){ g.toggleClass("oculto", g.children().filter(function(c){ return !c.hasClass("oculto"); }).length === 0); });
    cy.nodes("[clase='banda']").forEach(function(g){ g.toggleClass("oculto", g.children().filter(function(c){ return !c.hasClass("oculto"); }).length === 0); });
    cy.edges("[tipo='pregunta']").toggleClass("oculto", !E.verPregunta);
    cy.elements().removeClass("atenuado vivo elegido tenue realce");
    var f = foco();
    if (f){
      var S = f.S;
      if (E.elegido) S[E.elegido] = 1;
      cy.nodes().forEach(function(x){ var cl = x.data("clase"); if (cl !== "grupo" && cl !== "banda"){ if (S[x.id()]) x.addClass("vivo"); else x.addClass("atenuado"); } });
      cy.edges().forEach(function(e){
        var ok = S[e.data("source")] && S[e.data("target")];
        if (ok && f.incidentes && e.data("source") !== E.elegido && e.data("target") !== E.elegido) ok = false;
        e.addClass(ok ? "vivo" : "atenuado");
      });
    }
    if (E.elegido) cy.getElementById(E.elegido).addClass("elegido");
  });
  var vistos = trabajos.filter(visible);
  $("estado").textContent = vistos.length + " de " + trabajos.length + " trabajos a la vista";
  pintarFranja(vistos);
  document.body.dataset.estado = "listo vista=" + E.vista + " nodos=" + cy.nodes("[clase!='grupo'][clase!='banda']").length + " aristas=" + cy.edges().length + " visibles=" + vistos.length + " fcose=" + hayFcose;
}
function pintarFranja(vistos){
  // tira de postura: cuánto de lo que está a la vista aporta, disputa o antecede
  var h = "", total = vistos.filter(function(n){ return n.veredicto; }).length || 1;
  D.posturas.forEach(function(p, i){
    if (!p[2].length) return;
    if (i) h += '<span class="hueco"></span>';
    p[2].forEach(function(v){
      var k = vistos.filter(function(n){ return n.veredicto === v; }).length;
      if (!k) return;
      var sel = E.celda && !E.celda.c && E.celda.v && E.celda.v.length === 1 && E.celda.v[0] === v;
      h += '<button class="t-' + v + (sel ? " sel" : "") + '" data-v="' + v + '" style="flex:' + k + ' 1 0" title="' + esc(p[1] + ", " + NOMBRE_V[v].toLowerCase() + ", " + k + " de " + total + " trabajos con veredicto a la vista") + '">' + (k / total < 0.06 ? ABREV_V[v] : NOMBRE_V[v]) + " " + k + '</button>';
    });
  });
  $("franja").innerHTML = h;
}

// ---------- disposición ----------
function azar(semilla){ var s = semilla; return function(){ s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
var LARGO = {pregunta:80, tesis:95, aporta:140, responde:210, subpregunta:150, fundamenta:190, dialoga:190, obra:110, brecha:120};
function separar(nodos, bb){
  // quita los solapes que deja el ajuste a la caja: empuja cada par por el eje en que menos se montan
  var ns = nodos.toArray(), M = 10;
  for (var it = 0; it < 60; it++){
    var movio = false;
    for (var i = 0; i < ns.length; i++) for (var j = i + 1; j < ns.length; j++){
      var a = ns[i], b = ns[j], pa = a.position(), pb = b.position();
      var ox = (a.width() + b.width()) / 2 + M - Math.abs(pa.x - pb.x), oy = (a.height() + b.height()) / 2 + M + 12 - Math.abs(pa.y - pb.y);
      if (ox <= 0 || oy <= 0) continue;
      movio = true;
      var ka = a.width() * a.height(), kb = b.width() * b.height(), fa = kb / (ka + kb), fb = ka / (ka + kb);
      if (ox < oy){ var sx = pa.x <= pb.x ? -1 : 1; a.position("x", pa.x + sx * ox * fa); b.position("x", pb.x - sx * ox * fb); }
      else { var sy = pa.y <= pb.y ? -1 : 1; a.position("y", pa.y + sy * oy * fa); b.position("y", pb.y - sy * oy * fb); }
    }
    ns.forEach(function(n){ var p = n.position(); n.position({x:Math.min(bb.x2, Math.max(bb.x1, p.x)), y:Math.min(bb.y2, Math.max(bb.y1, p.y))}); });
    if (!movio) break;
  }
}
function ordenar(){
  // Dos pasos: cada grupo recibe una caja proporcional a su tamaño y, dentro de la caja,
  // sus nodos se acomodan con un layout de fuerzas (fcose; cose si la extensión no cargó).
  // Los grupos sin aristas internas van en rejilla ordenada.
  var original = Math.random;
  Math.random = azar(20261205);
  try {
    var ESC = 1.7, W = Math.max(cy.width(), 760) * ESC, H = Math.max(cy.height(), 560) * ESC, SEP = 46;
    var gs = [], PESO = {general:5, autor:4.5, concepto:4, pregunta:3, brecha:1}, PESO_N = {nucleo:3, interlocutores:3, apoyos:2.6, fuentes:1.9, trasfondo:1.5};
    var pesar = function(hijos){ var s = 0; hijos.forEach(function(x){ s += PESO[x.data("clase")] || PESO_N[x.data("nivel")] || 1; }); return Math.max(s, 6) + 3; };
    var filaDe = {}, bandaDe = {};
    D.vistas[E.vista].grupos.forEach(function(g){ filaDe[g.id] = g.fila; bandaDe[g.id] = g.banda; });
    cy.nodes("[clase='grupo']").forEach(function(g){
      var hijos = g.children().not(".oculto");
      if (hijos.length) gs.push({id:g.id(), hijos:hijos, peso:pesar(hijos), fila:filaDe[g.id()], banda:bandaDe[g.id()]});
    });
    if (!gs.length) return;
    var total = gs.reduce(function(a, g){ return a + g.peso; }, 0), filas = [];
    if (gs.every(function(g){ return g.fila != null; })){
      var porFila = {};
      gs.forEach(function(g){ (porFila[g.fila] = porFila[g.fila] || []).push(g); });
      Object.keys(porFila).sort().forEach(function(k){ filas.push(porFila[k]); });
    } else {
      var R = gs.length >= 6 ? 3 : (gs.length >= 3 ? 2 : 1), acum = 0;
      filas = [[]];
      gs.forEach(function(g){
        if (filas.length < R && filas[filas.length - 1].length && acum + g.peso / 2 > filas.length * total / R) filas.push([]);
        filas[filas.length - 1].push(g); acum += g.peso;
      });
    }
    // alto de cada fila según su peso, con un mínimo para que ninguna quede aplastada
    var pesos = filas.map(function(f){ return f.reduce(function(a, g){ return a + g.peso; }, 0); });
    var partes = pesos.map(function(p){ return Math.max(p / total, 0.6 / Math.max(filas.length, 2)); });
    var altos = D.vistas[E.vista].altos;
    if (altos && altos.length === filas.length) partes = altos.slice();
    var suma = partes.reduce(function(a, b){ return a + b; }, 0);
    var y = 0;
    filas.forEach(function(fila, i){
      var alto = H * partes[i] / suma, x = 0;
      fila.forEach(function(g){
        var ancho = W * g.peso / pesos[i];
        g.caja = {x1:x + SEP / 2, y1:y + SEP / 2, x2:x + ancho - SEP / 2, y2:y + alto - SEP / 2};
        cy.getElementById(g.id).data("ancho", Math.max(120, ancho - SEP - 30));
        x += ancho;
      });
      y += alto;
    });
    gs.forEach(function(g){
      var c = g.caja, mx = g.banda ? 124 : 78, arriba = g.banda ? 92 : 62, abajo = g.banda ? 50 : 44;
      var bb = {x1:c.x1 + mx, y1:c.y1 + arriba, x2:Math.max(c.x1 + mx + 10, c.x2 - mx), y2:Math.max(c.y1 + arriba + 10, c.y2 - abajo)};
      var internas = g.hijos.edgesWith(g.hijos).not(".oculto");
      if (g.hijos.length === 1){ g.hijos.position({x:(bb.x1 + bb.x2) / 2, y:(bb.y1 + bb.y2) / 2}); return; }
      var enRejilla = internas.length === 0;
      if (enRejilla){
        var bw = bb.x2 - bb.x1, bh = bb.y2 - bb.y1, k = g.hijos.length;
        g.hijos.layout({name:"grid", boundingBox:{x1:bb.x1, y1:bb.y1, w:bw, h:bh}, fit:false, avoidOverlap:false, condense:false,
          cols:Math.max(1, Math.min(k, Math.round(Math.sqrt(k * (bw / bh) * 0.4)))), animate:false,
          sort:function(a, b){
            var na = porId[a.id()] || {}, nb = porId[b.id()] || {};
            var ka = E.vista === "postura" ? (idxConcepto[na.concepto] == null ? 99 : idxConcepto[na.concepto]) : String(na.pregunta || "");
            var kb = E.vista === "postura" ? (idxConcepto[nb.concepto] == null ? 99 : idxConcepto[nb.concepto]) : String(nb.pregunta || "");
            return (ka < kb ? -1 : ka > kb ? 1 : 0) || (nb.valoracion || 0) - (na.valoracion || 0) || String(na.label).localeCompare(String(nb.label));
          }}).run();
      } else {
        var eles = g.hijos.union(internas);
        var op = hayFcose ? {name:"fcose", quality:"proof", randomize:true, animate:false, fit:false, nodeDimensionsIncludeLabels:true,
            uniformNodeDimensions:false, packComponents:false, nodeRepulsion:function(){ return 9000; },
            idealEdgeLength:function(e){ return LARGO[e.data("tipo")] || 80; }, edgeElasticity:function(){ return 0.35; },
            gravity:0.35, gravityRange:3.8, numIter:3000, tile:true, tilingPaddingVertical:20, tilingPaddingHorizontal:30, nodeSeparation:60}
          : {name:"cose", animate:false, fit:false, nodeDimensionsIncludeLabels:true, nodeRepulsion:function(){ return 60000; },
            idealEdgeLength:function(e){ return LARGO[e.data("tipo")] || 80; }, gravity:0.4, numIter:2000, randomize:true};
        eles.layout(op).run();
      }
      // la nube que deja el layout se lleva a la caja del grupo
      var x1 = Infinity, x2 = -Infinity, y1 = Infinity, y2 = -Infinity;
      g.hijos.forEach(function(n){ var p = n.position(); x1 = Math.min(x1, p.x); x2 = Math.max(x2, p.x); y1 = Math.min(y1, p.y); y2 = Math.max(y2, p.y); });
      var girar = !enRejilla && ((x2 - x1) > (y2 - y1)) !== ((bb.x2 - bb.x1) > (bb.y2 - bb.y1));
      g.hijos.forEach(function(n){
        var p = n.position(), u = x2 > x1 ? (p.x - x1) / (x2 - x1) : 0.5, v = y2 > y1 ? (p.y - y1) / (y2 - y1) : 0.5;
        if (girar){ var t = u; u = v; v = t; }
        n.position({x:bb.x1 + u * (bb.x2 - bb.x1), y:bb.y1 + v * (bb.y2 - bb.y1)});
      });
      if (!enRejilla) separar(g.hijos, bb);
    });
  } finally { Math.random = original; }
}
function nodosFoco(){
  var f = foco(), todos = cy.elements().not(".oculto");
  if (!f) return todos;
  var eles = cy.nodes().filter(function(x){ return f.S[x.id()] && !x.hasClass("oculto"); });
  return eles.length ? eles : todos;
}
function encuadrar(animado, soloFoco){
  var eles = soloFoco ? nodosFoco() : cy.elements().not(".oculto"), margen = soloFoco && foco() ? 60 : 16;
  cy.stop();
  if (!eles.length) return;
  // encuadre con tope de acercamiento, para que un conjunto pequeño no llene la pantalla
  var bb = eles.boundingBox(), w = cy.width(), h = cy.height();
  var z = Math.min((w - 2 * margen) / Math.max(bb.w, 1), (h - 2 * margen) / Math.max(bb.h, 1), 0.95);
  z = Math.max(cy.minZoom(), z);
  var destino = {zoom:z, pan:{x:w / 2 - z * (bb.x1 + bb.w / 2), y:h / 2 - z * (bb.y1 + bb.h / 2)}};
  if (animado && !QUIETO) cy.animate(destino, {duration:450});
  else cy.viewport(destino);
}
function posiciones(){ var P = {}; cy.nodes("[clase!='grupo'][clase!='banda']").forEach(function(n){ var p = n.position(); P[n.id()] = {x:p.x, y:p.y}; }); return P; }
function reconstruir(animado){
  // rehace los elementos para la vista actual; si se pide, los nodos viajan de su lugar anterior al nuevo
  var antes = animado && !QUIETO && cy.nodes().length ? posiciones() : null;
  cy.stop(); cy.nodes().stop();
  cy.elements().remove();
  cy.add(elementos(E.vista));
  pintar();
  ordenar();
  encuadrar(false, true);
  if (antes){
    cy.nodes("[clase!='grupo'][clase!='banda']").forEach(function(n){
      var a = antes[n.id()], d = n.position();
      if (!a) return;
      var destino = {x:d.x, y:d.y};
      n.position(a);
      n.animate({position:destino}, {duration:700, easing:"ease-in-out-cubic"});
    });
  }
}
function reacomodar(){
  // misma vista, nuevo acomodo (por ejemplo, tras cambiar los filtros o plegar un concepto)
  var antes = QUIETO ? null : posiciones();
  cy.nodes().stop();
  ordenar();
  encuadrar(false, false);
  if (antes) cy.nodes("[clase!='grupo'][clase!='banda']").not(".oculto").forEach(function(n){
    var a = antes[n.id()], d = n.position(), destino = {x:d.x, y:d.y};
    if (!a) return;
    n.position(a); n.animate({position:destino}, {duration:500, easing:"ease-in-out-cubic"});
  });
}

// ---------- piezas del panel ----------
function campo(t, v){ return v ? '<dl class="campo"><dt>' + esc(t) + '</dt><dd>' + v + '</dd></dl>' : ""; }
function enlace(u){ return /^https?:\/\//.test(u) ? '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + esc(u.replace(/^https?:\/\/(dx\.)?doi\.org\//, "doi:")) + '</a>' : esc(u); }
function barra(v){ return '<div class="barra"><i style="width:' + (v / 5 * 100) + '%"></i></div>'; }
function porValor(a, b){ return (b.destacado ? 1 : 0) - (a.destacado ? 1 : 0) || (b.valoracion || 0) - (a.valoracion || 0) || (b.pertinencia || 0) - (a.pertinencia || 0) || a.label.localeCompare(b.label); }
function itemLista(n, conResumen){
  var val = n.valoracion && n.frente !== "MARCO" ? '<span class="v">' + n.valoracion.toFixed(1) + (n.veredicto ? " · " + NOMBRE_V[n.veredicto].toLowerCase() : "") + '</span>' : "";
  return '<li data-id="' + n.id + '" tabindex="0" class="' + (n.destacado ? "dest" : "") + '"><span>' + esc(n.label) + '</span>' + val +
    (conResumen && n.que_responde ? '<span class="q">' + esc(n.que_responde) + '</span>' : "") + '</li>';
}
function lista(ns, conResumen){ return '<ul class="lista">' + ns.map(function(n){ return itemLista(n, conResumen); }).join("") + '</ul>'; }
function listaLectura(S){
  var ns = Object.keys(S).map(function(k){ return porId[k]; }).filter(function(n){ return n.clase === "trabajo" || n.clase === "autor"; });
  var h = "";
  [["Primero, el núcleo y los interlocutores", ["nucleo","interlocutores"]], ["Apoyos, fuentes del criterio y trasfondo", ["apoyos","fuentes","trasfondo"]],
   ["Campo citado en la versión 1, por valoración", ["campo"]], ["Respaldo en la matriz, sin cita", ["respaldo"]], ["Trabajos propios y apertura", ["propios"]]].forEach(function(b){
    var g = ns.filter(function(n){ return b[1].indexOf(n.nivel) >= 0 && pasaFiltros(n); }).sort(porValor);
    if (g.length) h += campo(b[0] + " (" + g.length + ")", lista(g));
  });
  return h;
}
function tira(ns){
  // barra apilada por veredicto, en el orden aporta, disputa, antecede
  var h = '<div class="tira">';
  D.veredictos.forEach(function(v){ var k = ns.filter(function(n){ return n.veredicto === v; }).length; if (k) h += '<span class="t-' + v + '" style="flex:' + k + ' 1 0" title="' + NOMBRE_V[v] + ", " + k + '"></span>'; });
  return h + '</div>';
}
function resumenPostura(ns, cuantos){
  // cuántos trabajos aportan, disputan o anteceden, y los mejor valorados de cada lado
  var con = ns.filter(function(n){ return n.veredicto; }), h = "";
  if (!con.length) return "";
  h += tira(con);
  D.posturas.forEach(function(p){
    if (!p[2].length) return;
    var g = con.filter(function(n){ return p[2].indexOf(n.veredicto) >= 0; }).sort(porValor);
    if (!g.length) return;
    var detalle = p[2].map(function(v){ var k = g.filter(function(n){ return n.veredicto === v; }).length; return k ? k + " " + NOMBRE_V[v].toLowerCase() : ""; }).filter(Boolean).join(", ");
    h += campo(p[1] + " (" + g.length + (detalle.indexOf(",") >= 0 ? "; " + detalle : "") + ")", lista(g.slice(0, cuantos || 3)) +
      (g.length > (cuantos || 3) ? '<div class="chico">Se muestran los ' + (cuantos || 3) + ' mejor valorados de ' + g.length + '.</div>' : ""));
  });
  return h;
}
function botonVolver(){
  var t = E.celda ? "Volver a la matriz" : (E.paso != null ? "Volver al recorrido" : "Leyenda y explicación");
  return '<div class="fila-botones" style="margin:0 0 10px 0"><button id="volver">' + t + '</button></div>';
}
function fichaNodo(id){
  var n = porId[id], h = "";
  if (!n) return fichaInicio();
  var volver = botonVolver();
  if (n.clase === "trabajo"){
    h += volver + '<div><span class="sello fuerte">' + esc(NIVEL[n.nivel]) + '</span>' +
      (n.postura && n.postura !== "sin" ? '<span class="sello">' + esc(POSTURA[n.postura].nombre) + '</span>' : "") +
      (n.destacado ? '<span class="sello">Entre los mejor valorados de su pregunta</span>' : "") +
      '<span class="sello ' + (n.citado ? "" : "hueco") + '">' + (n.citado ? "Citado en la versión 1" : "No citado en la versión 1") + '</span></div>';
    h += '<h3>' + esc(n.autor) + '</h3><div><i>' + esc(n.titulo) + '</i></div>';
    if (n.pieza) h += campo("La pieza que se toma", esc(n.pieza));
    h += campo("Publicación", esc(n.publicacion));
    h += campo("Enlace", n.enlace ? enlace(n.enlace) : "");
    if (n.referencia_v1 && n.referencia_v1.length) h += campo("Referencia en la versión 1", n.referencia_v1.map(esc).join("<br>"));
    if (n.pregunta && n.pregunta !== "MARCO") h += campo("Pregunta", "<b>" + n.pregunta + "</b> " + esc(porId[n.pregunta].texto));
    if (n.veredicto) h += campo("Veredicto", "<b>" + NOMBRE_V[n.veredicto] + ".</b> " + esc((D.sig_veredicto[n.veredicto] || {}).significado || ""));
    if (n.tesis) h += campo("Tesis del proyecto que toca", esc(n.tesis) + (n.concepto ? ' <span class="chico">(concepto del mapa, ' + esc(porId[n.concepto].label) + ')</span>' : ""));
    h += campo("Qué responde", esc(n.que_responde));
    h += campo("Hallazgo", esc(n.hallazgo));
    h += campo("Diferencia y plan de acción", esc(n.diferencia));
    if (n.en_matriz && n.pertinencia){
      h += campo("Pertinencia y rigor (propuesta por validar)", '<div class="barras"><span>Pertinencia</span>' + barra(n.pertinencia) + '<b>' + n.pertinencia + '</b><span>Rigor</span>' + barra(n.rigor) + '<b>' + n.rigor + '</b></div>' +
        '<div class="chico">Valoración ' + (n.valoracion ? n.valoracion.toFixed(1) : "") + (n.afirmaciones != null ? " · afirmaciones del texto que cierra, " + n.afirmaciones : "") + '</div>');
    }
    h += campo("Frente", n.frente === "FUERA" ? esc(D.sig_frente.FUERA) : "<b>" + esc(n.frente) + ".</b> " + esc(D.sig_frente[n.frente] || ""));
    h += campo("Verificación editorial", esc(n.verificacion));
    h += campo("Sección del documento", esc(n.seccion));
    if (!n.en_matriz) h += '<p class="chico">Esta referencia entró al documento por su función y no por el rastreo, de modo que no tiene veredicto ni puntajes.</p>';
  } else if (n.clase === "autor"){
    h += volver + '<div><span class="sello fuerte">' + esc(NIVEL[n.nivel]) + '</span></div><h3>' + esc(n.label) + '</h3>';
    h += campo("La pieza que se toma", esc(n.pieza));
    h += campo("Obras en el mapa", lista(n.obras.map(function(o){ return porId[o]; })));
    h += campo("Aporta a", (salientes[id] || []).filter(function(a){ return a.tipo === "aporta"; }).map(function(a){ return esc(porId[a.target].label); }).join(" · "));
  } else {
    var S = conjuntoCamino(id);
    h += volver;
    if (n.clase === "pregunta"){
      h += '<div><span class="sello fuerte">Pregunta ' + n.id + '</span></div><h3>' + esc(n.titulo) + '</h3><div>' + esc(n.texto) + '</div>';
      h += campo("Conceptos que la responden", (salientes[id] || []).filter(function(a){ return a.tipo === "responde"; }).map(function(a){ return esc(porId[a.target].label); }).join(" · "));
      h += campo("Síntesis de la Matriz Q", esc(n.sintesis));
      h += '<h2>Postura de sus trabajos</h2>' + resumenPostura(trabajos.filter(function(t){ return t.pregunta === id; }));
      h += '<h2>Orden de lectura</h2>' + listaLectura(S);
    } else if (n.clase === "concepto"){
      var mios = conTesis.filter(function(t){ return t.concepto === id; });
      h += '<div><span class="sello fuerte">Concepto del proyecto</span></div><h3>' + esc(n.label) + '</h3>';
      h += '<div class="fila-botones"><button data-plegar="' + id + '">' + (E.plegados[id] ? "Desplegar sus trabajos" : "Plegar sus trabajos") + '</button><button data-camino="' + id + '">Resaltar su camino</button></div>';
      h += campo("Responde a", (entrantes[id] || []).filter(function(a){ return a.tipo === "responde"; }).map(function(a){ return a.source; }).join(" · "));
      h += campo("Lo aportan", (entrantes[id] || []).filter(function(a){ return a.tipo === "aporta"; }).map(function(a){ return esc(porId[a.source].label); }).join(" · "));
      h += '<h2>Postura del campo ante este concepto (' + mios.length + ')</h2>' + resumenPostura(mios);
      h += '<h2>Orden de lectura</h2>' + listaLectura(S);
      h += campo("Redacciones de la columna Tesis reunidas aquí (" + n.redacciones.length + ")", '<ul class="lista">' + n.redacciones.map(function(r){
        return '<li data-id="T' + r.n + '" tabindex="0"><span>' + esc(r.tesis) + '</span><span class="v">' + NOMBRE_V[r.veredicto].toLowerCase() + '</span></li>'; }).join("") + '</ul>');
    } else if (n.clase === "general"){
      h += '<div><span class="sello fuerte">Pregunta de investigación</span></div><div style="margin-top:6px">' + esc(n.texto) + '</div>';
      h += campo("Subpreguntas", '<ul class="lista">' + D.rutas.map(function(r){ return '<li data-id="' + r.id + '" tabindex="0"><span><b>' + r.id + '</b> ' + esc(r.texto) + '</span></li>'; }).join("") + '</ul>');
    } else {
      h += '<div><span class="sello fuerte">Brecha ' + n.id + '</span></div><div style="margin-top:6px">' + esc(n.texto) + '</div>';
      h += campo("Conceptos a los que se asocia", (salientes[id] || []).map(function(a){ return esc(porId[a.target].label); }).join(" · "));
      h += '<p class="chico">La asociación entre brecha y concepto es lectura del texto de la brecha y está pendiente de revisión por el autor.</p>';
    }
  }
  return h;
}
function svgForma(v){
  var p = {PRECEDE:'<rect x="5" y="3" width="14" height="14"/>', COMPITE:'<polygon points="12,1 21,10 12,19 3,10"/>', CONVERGE:'<circle cx="12" cy="10" r="8"/>',
    REFUTA:'<polygon points="12,2 21,18 3,18"/>', ALIADO:'<polygon points="7,2 17,2 22,10 17,18 7,18 2,10"/>',
    AMENAZA:'<polygon points="12,1 14.6,7.2 21.5,7.6 16.2,12 18,18.6 12,15 6,18.6 7.8,12 2.5,7.6 9.4,7.2"/>',
    NINGUNO:'<circle cx="12" cy="10" r="8"/><circle cx="12" cy="10" r="5.4" fill="none"/>'}[v];
  return '<svg width="24" height="20" viewBox="0 0 24 20" fill="' + C.v4 + '" stroke="' + C.v9 + '" stroke-width="1.2">' + p + '</svg>';
}
function svgLinea(ancho, color, guion){ return '<svg width="28" height="10"><line x1="1" y1="5" x2="27" y2="5" stroke="' + color + '" stroke-width="' + ancho + '"' + (guion ? ' stroke-dasharray="' + guion + '"' : "") + '/></svg>'; }
function svgPunto(color, r, borde, guion){ return '<svg width="24" height="20"><circle cx="12" cy="10" r="' + r + '" fill="' + color + '" stroke="' + (borde || C.v9) + '" stroke-width="1.2"' + (guion ? ' stroke-dasharray="2 2"' : "") + '/></svg>'; }
function fichaInicio(){
  var c = D.cifras, h = "";
  h += '<h2>Qué es este mapa</h2>';
  h += '<p style="margin:0">Este mapa ordena el campo bibliográfico del proyecto por pregunta, por tema, por postura frente a la tesis y por nivel de lectura. Sirve para decidir qué leer y en qué orden, no para dejar de leer. El mapa configura; quien investiga decide la lectura y responde por ella.</p>';
  h += '<p>Los datos salen de las dos matrices del proyecto, la matriz de contraste del 30 de octubre de 2026 (' + c.contraste + ' trabajos contra las tesis del proyecto) y la Matriz Q del 31 de octubre de 2026 (' + c.matriz + ' filas), de la jerarquía de autores vigente y de las referencias de la versión 1 del documento del coloquio, que cita ' + c.citadas + ' filas de la matriz y deja ' + c.respaldo + ' como respaldo. Solo hay aristas que están en esos datos, y no se trazan relaciones entre trabajos.</p>';
  h += '<p>Los puntajes de pertinencia y rigor son una propuesta pendiente de validación por el autor, fila por fila. También están por validar la reunión de las redacciones de la columna Tesis en ' + D.conceptos.length + ' conceptos, que son los temas del mapa, y el vínculo entre cada pregunta y sus conceptos.</p>';
  h += '<h2>Cómo se usa</h2>';
  h += '<p class="chico" style="margin:0">Los botones de vista reagrupan los mismos nodos. La tira bajo los botones dice cuánto de lo que está a la vista aporta, disputa o antecede a la tesis, y cada tramo se puede elegir. La pestaña Matriz cruza tema y postura; la pestaña Recorrido cuenta el argumento en ' + PASOS.length + ' pasos. Un clic en un trabajo abre su ficha, un clic en un concepto pliega o despliega sus trabajos y el doble clic acerca.</p>';
  h += '<h2>Niveles de la jerarquía</h2><div class="ley">';
  var r = {nucleo:9, interlocutores:8, apoyos:7.5, fuentes:7, campo:6, trasfondo:5.5, respaldo:4, propios:5};
  D.niveles.forEach(function(p){ h += svgPunto(RELLENO[p[0]], r[p[0]], p[0] === "respaldo" ? C.v5 : C.v9, p[0] === "respaldo") + '<span>' + esc(p[1]) + '</span>'; });
  h += '</div><p class="chico">El tamaño crece con el nivel y, dentro del campo y del respaldo, con la valoración (promedio de pertinencia y rigor). El borde grueso marca los mejor valorados de cada pregunta.</p>';
  h += '<h2>Postura y veredicto, por forma y por trazo</h2><div class="ley">';
  D.posturas.forEach(function(p){
    if (!p[2].length) return;
    h += '<span class="cab">' + esc(p[1]) + '</span>';
    p[2].forEach(function(v){ h += svgForma(v) + '<span><b>' + NOMBRE_V[v] + '.</b> ' + esc((D.sig_veredicto[v] || {}).significado || "") + '</span>'; });
  });
  h += '<span class="cab">Sin veredicto</span>' + svgForma("NINGUNO") + '<span>Marco teórico, fuentes y trasfondo, con doble borde.</span>';
  h += '</div><p class="chico">La arista de un trabajo a la tesis que toca repite el veredicto, con trazo continuo si precede, compite o converge, discontinuo si refuta o amenaza y punteado si es aliado; la punta toma la forma del nodo. En la vista por postura, la banda que aporta lleva borde continuo, la que disputa discontinuo y la que antecede punteado.</p>';
  h += '<h2>Otros nodos y aristas</h2><div class="ley">';
  h += '<svg width="24" height="20"><circle cx="12" cy="10" r="9" fill="' + C.v9 + '"/><text x="12" y="13.5" font-size="8" font-weight="700" text-anchor="middle" fill="' + C.papel + '" font-family="PT Sans, Arial">Q1</text></svg><span>Pregunta (Q1 a Q4) y pregunta de investigación</span>';
  h += '<svg width="24" height="20"><rect x="1.5" y="4" width="21" height="12" rx="3" fill="#fff" stroke="' + C.v7 + '" stroke-width="2"/></svg><span>Concepto o tesis del proyecto; con doble borde si sus trabajos están plegados</span>';
  h += '<svg width="24" height="20"><polygon points="3,4 16,4 22,10 16,16 3,16" fill="' + C.papel + '" stroke="' + C.v7 + '" stroke-width="1.2" stroke-dasharray="2 2"/></svg><span>Brecha (B1 a B6), apagadas al abrir</span>';
  h += svgLinea(3.2, C.v7) + '<span>La pregunta se responde con el concepto</span>';
  h += svgLinea(2.6, C.v9) + '<span>Un autor aporta al concepto o fundamenta la pregunta</span>';
  h += svgLinea(1.8, C.v9, "5 3") + '<span>Interlocutor en diálogo con la pregunta</span>';
  h += svgLinea(1.2, C.v5) + '<span>Un trabajo toca una tesis del proyecto</span>';
  h += svgLinea(1, C.v3) + '<span>Un trabajo se asigna a una pregunta</span>';
  h += svgLinea(1.2, C.v5, "1.5 3") + '<span>Obra de un autor con varias obras</span>';
  h += '</div>';
  h += '<div class="pie">Carlos Isaac Zainea Maya · Doctorado en Filosofía, Universidad Santo Tomás · X Coloquio de Posgrados, diciembre de 2026</div>';
  return h;
}

// ---------- matriz de tema por postura ----------
function mismaCelda(a, b){ return !!a && !!b && (a.c || "") === (b.c || "") && (a.v || []).join() === (b.v || []).join(); }
function nombreCelda(c){
  var t = c.c ? porId[c.c].label : "Todos los conceptos", v = "";
  if (c.v){ var p = D.posturas.filter(function(x){ return x[2].join() === c.v.join(); })[0]; v = p ? p[1].toLowerCase() : c.v.map(function(x){ return NOMBRE_V[x].toLowerCase(); }).join(", "); }
  return t + (v ? ", " + v : "");
}
function fichaMatriz(){
  var h = '<h2>Tema por postura frente a la tesis</h2>';
  h += '<p class="chico" style="margin:0 0 8px 0">Cada celda cuenta los trabajos que tocan un concepto con un veredicto. Al elegir una celda, una fila o una columna, el grafo resalta esos trabajos y aquí queda la lista.</p>';
  var max = 1;
  D.conceptos.forEach(function(c){ D.veredictos.forEach(function(v){ max = Math.max(max, trabajosCelda({c:c.id, v:[v]}).length); }); });
  function boton(c, v, texto, extra){
    var cel = {c:c, v:v}, k = trabajosCelda(cel).length, st = "";
    if (c && v && v.length === 1){ var a = k / max * 0.92; st = ' style="background:rgba(48,73,88,' + a.toFixed(2) + ');color:' + (a > 0.45 ? C.papel : C.tinta) + '"'; }
    return '<button data-c="' + (c || "") + '" data-v="' + (v ? v.join("+") : "") + '"' + st + ' class="' + (mismaCelda(E.celda, cel) ? "sel" : "") + '" title="' + esc(nombreCelda(cel) + ", " + k) + '"' + (k ? "" : " disabled") + (extra || "") + '>' + (texto != null ? texto : (k || "")) + '</button>';
  }
  h += '<table class="matriz"><colgroup><col class="c0">' + D.veredictos.map(function(){ return "<col>"; }).join("") + '<col></colgroup><thead><tr><th rowspan="2"></th>';
  D.posturas.forEach(function(p){ if (p[2].length) h += '<th class="g ' + p[0].slice(0, 3) + '" colspan="' + p[2].length + '">' + boton(null, p[2], esc(p[1].replace(" a la tesis", "").replace(" la tesis", "").replace("La antecede", "Antecede"))) + '</th>'; });
  h += '<th rowspan="2">Total</th></tr><tr>';
  D.veredictos.forEach(function(v){ h += '<th>' + boton(null, [v], ABREV_V[v], ' aria-label="' + NOMBRE_V[v] + '"') + '</th>'; });
  h += '</tr></thead><tbody>';
  D.conceptos.forEach(function(c){
    h += '<tr><th>' + boton(c.id, null, esc(c.nombre)) + '</th>';
    D.veredictos.forEach(function(v){ h += '<td>' + boton(c.id, [v]) + '</td>'; });
    h += '<td class="tot">' + boton(c.id, null, trabajosCelda({c:c.id}).length) + '</td></tr>';
  });
  h += '</tbody><tfoot><tr><th>' + boton(null, null, "Total") + '</th>';
  D.veredictos.forEach(function(v){ h += '<td class="tot">' + boton(null, [v], trabajosCelda({v:[v]}).length) + '</td>'; });
  h += '<td class="tot">' + boton(null, null, conTesis.length) + '</td></tr></tfoot></table>';
  h += '<p class="chico">Columnas: aliado y converge aportan; compite, refuta y amenaza disputan; precede antecede. El tono de la celda crece con el conteo. La reunión en conceptos está pendiente de validación por el autor.</p>';
  if (E.celda){
    var ns = trabajosCelda(E.celda).sort(porValor);
    h += '<h2>' + esc(nombreCelda(E.celda)) + ' (' + ns.length + ')</h2>';
    h += '<div class="fila-botones" style="margin:0 0 6px 0"><button id="quitar-celda">Quitar la selección</button></div>';
    if (!E.celda.v || E.celda.v.length > 1) h += tira(ns);
    h += lista(ns, true);
  } else {
    h += '<h2>Todo el campo contrastado (' + conTesis.length + ')</h2>' + resumenPostura(conTesis);
  }
  return h;
}

// ---------- recorrido guiado: los textos salen de la hoja Resumen, de la Leyenda y de conteos sobre los datos ----------
function deNivel(ns){ var S = {}; D.nodos.forEach(function(n){ if ((n.clase === "trabajo" || n.clase === "autor") && ns.indexOf(n.nivel) >= 0) S[n.id] = 1; }); return S; }
(function(){
  var conPieza = function(niv){ return D.nodos.filter(function(n){ return n.pieza && niv.indexOf(n.nivel) >= 0; }); };
  var piezas = function(niv){ return '<ul class="lista">' + conPieza(niv).map(function(n){ return '<li data-id="' + n.id + '" tabindex="0"><span><b>' + esc(n.label) + '.</b> ' + esc(n.pieza) + '</span></li>'; }).join("") + '</ul>'; };
  PASOS.push({titulo:"El núcleo y los interlocutores", vista:"pregunta",
    conjunto:function(){ var S = deNivel(["nucleo", "interlocutores"]); S.PI = 1; return S; },
    html:function(){ return campo("Pregunta de investigación", esc(D.pregunta_general)) + campo("Núcleo", piezas(["nucleo"])) + campo("Interlocutores, una pieza de cada uno", piezas(["interlocutores"])); }});
  D.rutas.forEach(function(r){
    PASOS.push({titulo:r.id + " · " + r.nombre, vista:"pregunta",
      conjunto:function(){ return conjuntoCamino(r.id); },
      html:function(){
        var q = porId[r.id], ns = trabajos.filter(function(t){ return t.pregunta === r.id; });
        return '<div>' + esc(q.texto) + '</div>' +
          campo("Conceptos que la responden", (salientes[r.id] || []).filter(function(a){ return a.tipo === "responde"; }).map(function(a){ return esc(porId[a.target].label); }).join(" · ")) +
          campo("Síntesis de la Matriz Q", esc(q.sintesis)) +
          '<h2>Quién aporta y quién disputa (' + ns.filter(function(n){ return n.veredicto; }).length + ' trabajos)</h2>' + resumenPostura(ns);
      }});
  });
  PASOS.push({titulo:"Apoyos de conceptos propios y fuentes del criterio", vista:"tema",
    conjunto:function(){ var S = deNivel(["apoyos", "fuentes"]); Object.keys(S).forEach(function(k){ (salientes[k] || []).forEach(function(a){ if (a.tipo === "aporta") S[a.target] = 1; }); }); return S; },
    html:function(){
      var fu = D.nodos.filter(function(n){ return n.nivel === "fuentes"; });
      var destino = {};
      fu.forEach(function(n){ (salientes[n.id] || []).forEach(function(a){ if (a.tipo === "aporta") destino[porId[a.target].label] = 1; }); });
      return campo("Apoyos de conceptos propios", piezas(["apoyos"])) +
        campo("Fuentes del criterio (" + fu.length + "), que aportan a " + esc(Object.keys(destino).join(" y ")), lista(fu));
    }});
  PASOS.push({titulo:"La postura del campo frente a la tesis", vista:"postura",
    conjunto:function(){ return null; },
    html:function(){
      var h = '<div>De los ' + conTesis.length + ' trabajos contrastados, ' + D.posturas.filter(function(p){ return p[2].length; }).map(function(p){
        var k = conTesis.filter(function(n){ return p[2].indexOf(n.veredicto) >= 0; }).length;
        return k + " están en la banda \"" + esc(p[1].toLowerCase()) + "\"";
      }).join(", ") + '.</div>' + tira(conTesis);
      h += campo("Qué quiere decir cada veredicto, según la leyenda de la matriz de contraste", '<ul class="lista">' + D.veredictos.map(function(v){
        var k = conTesis.filter(function(n){ return n.veredicto === v; }).length;
        return '<li data-v="' + v + '" tabindex="0"><span><b>' + NOMBRE_V[v] + ' (' + k + ').</b> ' + esc((D.sig_veredicto[v] || {}).significado || "") + ' ' + esc((D.sig_veredicto[v] || {}).accion || "") + '</span></li>'; }).join("") + '</ul>');
      return h + '<p class="chico">La pestaña Matriz cruza estos veredictos con los temas.</p>';
    }});
  PASOS.push({titulo:"El respaldo y las brechas", vista:"nivel",
    conjunto:function(){ return deNivel(["respaldo"]); },
    html:function(){
      var c = D.cifras, re = trabajos.filter(function(n){ return n.nivel === "respaldo"; });
      return '<div>La versión 1 del documento cita ' + c.citadas + ' de las ' + c.matriz + ' filas de la Matriz Q. Las otras ' + c.respaldo + ' quedan como respaldo en la matriz, sin cita en el texto.</div>' +
        '<h2>Postura del respaldo</h2>' + resumenPostura(re) +
        campo("Brechas registradas en la Matriz Q", '<ul class="lista">' + D.nodos.filter(function(n){ return n.clase === "brecha"; }).map(function(b){
          return '<li data-id="' + b.id + '" tabindex="0"><span><b>' + b.id + '.</b> ' + esc(b.texto) + '</span></li>'; }).join("") + '</ul>');
    }});
})();
function fichaRecorrido(){
  var i = E.paso == null ? -1 : E.paso, h = '<h2>Recorrido por el argumento</h2>';
  if (i < 0){
    h += '<p style="margin:0 0 8px 0">Son ' + PASOS.length + ' pasos. Cada uno cambia la vista, resalta una parte del mapa y la comenta con el texto de la Matriz Q y con conteos sobre los datos.</p>';
    h += '<ol style="padding-left:20px;margin:0 0 10px 0">' + PASOS.map(function(p, k){ return '<li><a href="#" data-paso="' + k + '">' + esc(p.titulo) + '</a></li>'; }).join("") + '</ol>';
    h += '<div class="fila-botones"><button data-paso="0" class="activo">Empezar</button></div>';
    return h;
  }
  h += '<div class="puntos">' + PASOS.map(function(p, k){ return '<button data-paso="' + k + '" class="' + (k === i ? "activo" : "") + '" title="' + esc(p.titulo) + '" aria-label="Paso ' + (k + 1) + '"></button>'; }).join("") + '</div>';
  h += '<div class="pasos"><button data-paso="' + (i - 1) + '"' + (i === 0 ? " disabled" : "") + '>Anterior</button><span class="n">Paso ' + (i + 1) + ' de ' + PASOS.length + '</span><button data-paso="' + (i + 1) + '"' + (i === PASOS.length - 1 ? " disabled" : "") + ' class="activo">Siguiente</button></div>';
  h += '<h3>' + esc(PASOS[i].titulo) + '</h3>' + PASOS[i].html();
  h += '<div class="fila-botones" style="margin-top:12px"><button id="salir-recorrido">Salir del recorrido</button></div>';
  return h;
}

function render(){
  Array.prototype.forEach.call($("pestanas").children, function(b){ b.classList.toggle("activo", b.getAttribute("data-p") === E.pestana); b.setAttribute("aria-selected", b.getAttribute("data-p") === E.pestana); });
  var c = $("cuerpo");
  c.innerHTML = E.pestana === "matriz" ? fichaMatriz() : E.pestana === "recorrido" ? fichaRecorrido() : (E.elegido || E.camino ? fichaNodo(E.elegido || E.camino) : fichaInicio());
  c.scrollTop = 0;
  Array.prototype.forEach.call($("vistas").children, function(b){ b.classList.toggle("activo", b.getAttribute("data-vista") === E.vista); });
  Array.prototype.forEach.call($("rutas").children, function(b){ b.classList.toggle("activo", b.getAttribute("data-id") === E.camino); });
  $("camino").value = E.camino || "";
  $("b-matriz").classList.toggle("activo", E.pestana === "matriz");
  $("b-recorrido").classList.toggle("activo", E.pestana === "recorrido");
  escribirHash();
}
function escribirHash(){
  var p = [];
  if (E.vista !== "pregunta") p.push("vista=" + E.vista);
  if (E.paso != null) p.push("paso=" + (E.paso + 1));
  else if (E.celda) p.push("celda=" + (E.celda.c || "") + "." + (E.celda.v ? E.celda.v.join("+") : ""));
  else if (E.camino) p.push("camino=" + E.camino);
  if (E.elegido && E.elegido !== E.camino) p.push("nodo=" + E.elegido);
  if (E.pestana === "matriz" && !E.celda) p.push("panel=matriz");
  if (E.soloCitado) p.push("citado=1");
  if (E.verBrechas) p.push("brechas=1");
  try { history.replaceState(null, "", p.length ? "#" + p.join("&") : location.pathname + location.search); } catch (e) {}
}

// ---------- acciones ----------
function cambiarVista(v, animado){
  if (!D.vistas[v]) return;
  E.vista = v;
  reconstruir(animado !== false);
  render();
}
function elegir(id, centrar){
  var n = id ? porId[id] : null;
  if (n && n.clase === "pregunta"){ fijarCamino(id); return; }
  E.elegido = n ? id : null;
  if (n){ E.pestana = "ficha"; if (n.concepto && E.plegados[n.concepto]) delete E.plegados[n.concepto]; }
  pintar(); render();
  if (n){
    abrir("ficha", true);
    if (centrar){ var x = cy.getElementById(id); if (x.length && !x.hasClass("oculto")) cy.animate({center:{eles:x}, zoom:Math.max(cy.zoom(), 1.1)}, {duration:QUIETO ? 0 : 350}); }
  }
}
function fijarCamino(id){
  E.camino = id && porId[id] ? id : null;
  E.celda = null; E.paso = null; E.elegido = null;
  if (E.camino){ E.pestana = "ficha"; abrir("ficha", true); }
  pintar(); render(); encuadrar(true, true);
}
function fijarCelda(c){
  E.celda = c && !mismaCelda(E.celda, c) && trabajosCelda(c).length ? c : null;
  E.camino = null; E.paso = null; E.elegido = null; E.pestana = "matriz";
  if (E.celda){ D.conceptos.forEach(function(k){ if (!E.celda.c || E.celda.c === k.id) delete E.plegados[k.id]; }); abrir("ficha", true); }
  pintar(); render(); encuadrar(true, true);
}
function irPaso(i){
  if (i < 0 || i >= PASOS.length) return;
  E.paso = i; E.celda = null; E.camino = null; E.elegido = null; E.pestana = "recorrido"; E.plegados = {};
  abrir("ficha", true);
  if (PASOS[i].vista && PASOS[i].vista !== E.vista) cambiarVista(PASOS[i].vista, true);
  else { pintar(); render(); encuadrar(true, true); }
}
function quitarFoco(){
  E.camino = null; E.celda = null; E.paso = null; E.elegido = null;
  cy.nodes().removeClass("hallado");
  pintar(); render(); encuadrar(true, false);
}
function plegar(id, valor){
  var v = valor === undefined ? !E.plegados[id] : valor;
  if (v) E.plegados[id] = 1; else delete E.plegados[id];
}
function restablecer(){
  filtrosLlenos();
  E.soloCitado = false; E.verPregunta = true; E.verBrechas = false; E.verEtiquetas = true;
  E.camino = null; E.celda = null; E.paso = null; E.elegido = null; E.plegados = {}; E.pestana = "ficha";
  $("solo-citado").checked = false; $("ver-pregunta").checked = true; $("ver-brechas").checked = false; $("ver-etiquetas").checked = true;
  Array.prototype.forEach.call(document.querySelectorAll("#f-nivel input, #f-veredicto input, #f-pregunta input"), function(i){ i.checked = true; });
  $("buscar").value = ""; $("hallados").innerHTML = "";
  if (E.vista !== "pregunta") cambiarVista("pregunta", true);
  else { pintar(); render(); reacomodar(); }
}

// ---------- controles ----------
function casillas(caja, pares, mapa, cuenta){
  $(caja).innerHTML = pares.map(function(p){ return '<label><input type="checkbox" checked data-k="' + p[0] + '"> <span>' + esc(p[1]) + '</span><span class="n">' + cuenta(p[0]) + '</span></label>'; }).join("");
  $(caja).addEventListener("change", function(ev){ mapa[ev.target.getAttribute("data-k")] = ev.target.checked; pintar(); });
}
casillas("f-nivel", D.niveles, E.niveles, function(k){ return trabajos.filter(function(n){ return n.nivel === k; }).length; });
casillas("f-veredicto", D.veredictos.concat(["NINGUNO"]).map(function(v){ return [v, NOMBRE_V[v]]; }), E.veredictos, function(k){ return trabajos.filter(function(n){ return (n.veredicto || "NINGUNO") === k; }).length; });
casillas("f-pregunta", ["Q1","Q2","Q3","Q4","MARCO"].map(function(q){ return [q, titQ[q] ? q + " · " + titQ[q] : NOMBRE_P[q]]; }), E.preguntas, function(k){ return trabajos.filter(function(n){ return n.pregunta === k; }).length; });

$("vistas").innerHTML = ORDEN_VISTAS.map(function(v, i){ return '<button data-vista="' + v + '" title="' + esc(D.vistas[v].nombre) + ", tecla " + (i + 1) + '">' + esc(D.vistas[v].nombre.replace("Por ", "")).replace(/^./, function(c){ return c.toUpperCase(); }) + '</button>'; }).join("");
$("vistas").addEventListener("click", function(ev){ var b = ev.target.closest("button"); if (b && b.getAttribute("data-vista") !== E.vista) cambiarVista(b.getAttribute("data-vista"), true); });
$("franja").addEventListener("click", function(ev){ var b = ev.target.closest("button"); if (b) fijarCelda({c:null, v:[b.getAttribute("data-v")]}); });
$("rutas").innerHTML = D.rutas.map(function(r){ return '<button data-id="' + r.id + '" title="' + esc(r.texto) + '"><b>' + r.id + '</b> ' + esc(r.nombre) + '</button>'; }).join("");
$("rutas").addEventListener("click", function(ev){ var b = ev.target.closest("button"); if (b) fijarCamino(E.camino === b.getAttribute("data-id") ? null : b.getAttribute("data-id")); });
$("camino").innerHTML = '<option value="">Elegir una pregunta o un concepto</option><optgroup label="Preguntas">' +
  D.rutas.map(function(r){ return '<option value="' + r.id + '">' + r.id + " · " + esc(r.nombre) + '</option>'; }).join("") + '</optgroup><optgroup label="Conceptos">' +
  D.conceptos.map(function(n){ return '<option value="' + n.id + '">' + esc(n.nombre) + '</option>'; }).join("") + '</optgroup>';
$("camino").addEventListener("change", function(){ fijarCamino(this.value || null); });
$("limpiar").addEventListener("click", quitarFoco);
$("reordenar").addEventListener("click", reacomodar);
$("encuadrar").addEventListener("click", function(){ encuadrar(true, false); });
$("restablecer").addEventListener("click", restablecer);
$("plegar").addEventListener("click", function(){
  var todos = D.conceptos.every(function(c){ return E.plegados[c.id]; });
  D.conceptos.forEach(function(c){ plegar(c.id, !todos); });
  this.textContent = todos ? "Plegar los conceptos" : "Desplegar los conceptos";
  pintar(); render();
});
$("b-matriz").addEventListener("click", function(){ E.pestana = "matriz"; abrir("ficha", true); render(); });
$("b-recorrido").addEventListener("click", function(){ if (E.paso == null) irPaso(0); else { E.pestana = "recorrido"; abrir("ficha", true); render(); } });
$("pestanas").addEventListener("click", function(ev){ var b = ev.target.closest("button"); if (b){ E.pestana = b.getAttribute("data-p"); render(); } });
$("solo-citado").addEventListener("change", function(){ E.soloCitado = this.checked; pintar(); escribirHash(); });
$("ver-pregunta").addEventListener("change", function(){ E.verPregunta = this.checked; pintar(); });
$("ver-brechas").addEventListener("change", function(){ E.verBrechas = this.checked; pintar(); escribirHash(); });
$("ver-etiquetas").addEventListener("change", function(){ E.verEtiquetas = this.checked; pintar(); });
$("todo").addEventListener("click", function(){
  filtrosLlenos();
  E.soloCitado = false; $("solo-citado").checked = false;
  Array.prototype.forEach.call(document.querySelectorAll("#f-nivel input, #f-veredicto input, #f-pregunta input"), function(i){ i.checked = true; });
  pintar();
});
function acercar(f){ cy.zoom({level:cy.zoom() * f, renderedPosition:{x:cy.width() / 2, y:cy.height() / 2}}); }
$("z-mas").addEventListener("click", function(){ acercar(1.25); });
$("z-menos").addEventListener("click", function(){ acercar(0.8); });

// el panel: clics en listas, celdas y botones
$("cuerpo").addEventListener("click", function(ev){
  var t = ev.target, b = t.closest ? t.closest("button, a[data-paso]") : null;
  if (b){
    if (b.id === "volver"){ E.elegido = null; E.pestana = E.celda ? "matriz" : (E.paso != null ? "recorrido" : "ficha"); pintar(); render(); return; }
    if (b.id === "quitar-celda"){ fijarCelda(null); return; }
    if (b.id === "salir-recorrido"){ E.paso = null; pintar(); render(); encuadrar(true, false); return; }
    if (b.hasAttribute("data-paso")){ ev.preventDefault(); irPaso(parseInt(b.getAttribute("data-paso"), 10)); return; }
    if (b.hasAttribute("data-plegar")){ plegar(b.getAttribute("data-plegar")); pintar(); render(); return; }
    if (b.hasAttribute("data-camino")){ fijarCamino(b.getAttribute("data-camino")); return; }
    if (b.hasAttribute("data-c")){ fijarCelda({c:b.getAttribute("data-c") || null, v:b.getAttribute("data-v") ? b.getAttribute("data-v").split("+") : null}); return; }
  }
  var li = t.closest ? t.closest("li[data-id], li[data-v]") : null;
  if (li && li.hasAttribute("data-v")){ fijarCelda({c:null, v:[li.getAttribute("data-v")]}); return; }
  if (li){ var id = li.getAttribute("data-id"); if (porId[id] && porId[id].clase === "concepto") fijarCamino(id); else elegir(id, true); }
});
function teclaEnLista(ev){ if ((ev.key === "Enter" || ev.key === " ") && ev.target.tagName === "LI"){ ev.preventDefault(); ev.target.click(); } }
$("cuerpo").addEventListener("keydown", teclaEnLista);
$("hallados").addEventListener("keydown", teclaEnLista);

// buscador por autor
$("buscar").addEventListener("input", function(){
  var q = norm(this.value.trim()), caja = $("hallados");
  cy.nodes().removeClass("hallado");
  if (q.length < 2){ caja.innerHTML = ""; return; }
  var hs = D.nodos.filter(function(n){ return (n.clase === "trabajo" || n.clase === "autor") && norm((n.autor || "") + " " + n.label).indexOf(q) >= 0; });
  hs.forEach(function(n){ cy.getElementById(n.id).addClass("hallado"); });
  caja.innerHTML = hs.length ? hs.slice(0, 30).map(function(n){ return '<li data-id="' + n.id + '" tabindex="0">' + esc(n.label) + ' <span class="chico">' + esc(NIVEL[n.nivel] || "") + (visible(n) ? "" : ", oculto por los filtros") + '</span></li>'; }).join("")
    : '<li class="chico">Ningún autor del mapa coincide.</li>';
});
$("buscar").addEventListener("keydown", function(ev){ if (ev.key === "Enter"){ var li = $("hallados").querySelector("li[data-id]"); if (li) elegir(li.getAttribute("data-id"), true); } });
$("hallados").addEventListener("click", function(ev){ var li = ev.target.closest("li[data-id]"); if (li) elegir(li.getAttribute("data-id"), true); });

// paneles colapsables
function abrir(cual, si){
  var a = $(cual), b = $(cual === "ficha" ? "b-der" : "b-izq");
  var abierto = si === undefined ? a.classList.contains("cerrado") : si;
  if (abierto === !a.classList.contains("cerrado")) return;
  a.classList.toggle("cerrado", !abierto); b.classList.toggle("activo", abierto);
  setTimeout(function(){ cy.resize(); }, 30);
}
$("b-izq").addEventListener("click", function(){ abrir("controles"); });
$("b-der").addEventListener("click", function(){ abrir("ficha"); });
var ESTRECHO = window.innerWidth <= 980;
if (ESTRECHO){ abrir("controles", false); abrir("ficha", false); }

// teclado
document.addEventListener("keydown", function(ev){
  var en = ev.target.tagName;
  if (ev.key === "Escape"){ if (en === "INPUT") ev.target.blur(); quitarFoco(); return; }
  if (en === "INPUT" || en === "SELECT" || en === "TEXTAREA" || ev.ctrlKey || ev.metaKey || ev.altKey) return;
  if (ev.key >= "1" && ev.key <= "5"){ var v = ORDEN_VISTAS[parseInt(ev.key, 10) - 1]; if (v !== E.vista) cambiarVista(v, true); }
  else if (ev.key === "/"){ ev.preventDefault(); abrir("controles", true); $("buscar").focus(); }
  else if (ev.key === "+" || ev.key === "=") acercar(1.25);
  else if (ev.key === "-") acercar(0.8);
  else if (ev.key === "0") encuadrar(true, false);
  else if (ev.key === "ArrowRight" && E.pestana === "recorrido"){ ev.preventDefault(); irPaso(E.paso == null ? 0 : E.paso + 1); }
  else if (ev.key === "ArrowLeft" && E.pestana === "recorrido" && E.paso != null){ ev.preventDefault(); irPaso(E.paso - 1); }
});

// interacción con el grafo
cy.on("onetap", "node", function(ev){
  var id = ev.target.id(), n = porId[id];
  if (!n) return;
  if (n.clase === "concepto"){ plegar(id); E.elegido = id; E.pestana = "ficha"; pintar(); render(); abrir("ficha", true); }
  else elegir(id);
});
cy.on("dbltap", "node", function(ev){
  var id = ev.target.id(), n = porId[id];
  if (!n) return;
  if (n.clase === "concepto" && E.plegados[id]){ plegar(id, false); pintar(); render(); }
  var eles = (n.clase === "concepto" || n.clase === "pregunta" || n.clase === "autor") ? ev.target.closedNeighborhood().nodes().not(".oculto") : ev.target;
  cy.stop();
  if (eles.length > 1) cy.animate({fit:{eles:eles, padding:70}}, {duration:QUIETO ? 0 : 450});
  else cy.animate({center:{eles:ev.target}, zoom:Math.max(cy.zoom() * 1.6, 1.4)}, {duration:QUIETO ? 0 : 450});
});
cy.on("tap", function(ev){ if (ev.target === cy && E.elegido){ E.elegido = null; if (E.pestana === "ficha" && (E.celda || E.paso != null)) E.pestana = E.celda ? "matriz" : "recorrido"; pintar(); render(); } });
cy.on("mouseover", "node", function(ev){
  var n = porId[ev.target.id()], p = $("pista");
  if (!n) return;
  var vec = ev.target.closedNeighborhood();
  cy.batch(function(){
    cy.elements().not(vec).filter(function(x){ var cl = x.data("clase"); return cl !== "grupo" && cl !== "banda"; }).addClass("tenue");
    vec.addClass("realce");
  });
  if (n.clase === "trabajo") p.innerHTML = "<b>" + esc(n.label) + "</b>" + (n.veredicto ? " · " + NOMBRE_V[n.veredicto].toLowerCase() : " · " + esc(NIVEL[n.nivel].toLowerCase())) + "<br><i>" + esc(n.que_responde || n.pieza || n.titulo) + "</i>";
  else if (n.clase === "concepto") p.innerHTML = "<b>" + esc(n.label) + "</b><br><i>" + conTesis.filter(function(t){ return t.concepto === n.id; }).length + " trabajos lo tocan. Clic para plegar o desplegar, doble clic para acercar.</i>";
  else p.innerHTML = "<b>" + esc(n.clase === "pregunta" ? n.id + " · " + n.titulo : n.label) + "</b><br><i>" + esc(n.texto || n.pieza || "") + "</i>";
  var r = ev.target.renderedPosition();
  p.style.left = Math.max(4, Math.min(r.x + 14, cy.width() - 310)) + "px"; p.style.top = Math.min(r.y + 16, cy.height() - 70) + "px"; p.style.display = "block";
});
cy.on("mouseout", "node", function(){ $("pista").style.display = "none"; cy.elements().removeClass("tenue realce"); });
cy.on("pan zoom", function(){ $("pista").style.display = "none"; });

// ---------- arranque; la dirección admite vista=, camino=, celda=, paso=, nodo=, panel=matriz, citado=1 y brechas=1 ----------
var arg = {};
location.hash.replace(/^#/, "").split("&").forEach(function(p){ var kv = p.split("="); if (kv[0]) arg[kv[0]] = decodeURIComponent(kv.slice(1).join("=") || ""); });
var v0 = arg.vista || arg.grupo;
if (D.vistas[v0]) E.vista = v0;
if (arg.citado === "1"){ E.soloCitado = true; $("solo-citado").checked = true; }
if (arg.brechas === "1"){ E.verBrechas = true; $("ver-brechas").checked = true; }
var p0 = parseInt(arg.paso, 10);
if (p0 >= 1 && p0 <= PASOS.length){ E.paso = p0 - 1; E.pestana = "recorrido"; if (!arg.vista && PASOS[E.paso].vista) E.vista = PASOS[E.paso].vista; }
else if (arg.celda != null && arg.celda.indexOf(".") >= 0){
  var cc = arg.celda.split("."), vv = cc[1] ? (POSTURA[cc[1]] ? POSTURA[cc[1]].veredictos : cc[1].split("+").filter(function(x){ return D.veredictos.indexOf(x) >= 0; })) : null;
  var cel = {c:porId[cc[0]] ? cc[0] : null, v:vv && vv.length ? vv : null};
  if (trabajosCelda(cel).length && (cel.c || cel.v)){ E.celda = cel; E.pestana = "matriz"; }
}
else if (arg.camino && porId[arg.camino]) E.camino = arg.camino;
if (arg.panel === "matriz") E.pestana = "matriz";
if (arg.nodo && porId[arg.nodo]){ E.elegido = arg.nodo; E.pestana = "ficha"; }
if (ESTRECHO && (E.paso != null || E.celda)) { /* en pantalla estrecha el panel se abre con su botón */ }
reconstruir(false);
render();
if (document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ cy.style().update(); });
var tRe = null;
window.addEventListener("resize", function(){ cy.resize(); clearTimeout(tRe); tRe = setTimeout(function(){ ordenar(); encuadrar(false, true); }, 250); });
})();
</script>
</body>
</html>
"""

escribir(PLANTILLA)

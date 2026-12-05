"""Láminas de la versión de 20 minutos. Usa el motor de esquemas.py sin modificarlo."""
from pathlib import Path
import shutil
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esquemas
from esquemas import Diagram, ASSETS

MAPA = "https://izainea.github.io/agencia-sin-imputacion/mapa.html"
MARCA_NOTAS = "\n\nDesarrollo para la exposición"


def fila(d, y, h, cajas, x0=10, ancho=980, hueco=20, flechas=False, size=19, small=15, grupo=""):
    """Reparte cajas iguales en una fila; con flechas las encadena de izquierda a derecha."""
    n = len(cajas)
    w = (ancho - (n - 1) * hueco) / n
    for i, caja in enumerate(cajas):
        head, body, *skin = caja
        x = x0 + i * (w + hueco)
        d.box(grupo, x, y, w, h, head, body, skin[0] if skin else "ice", size, small)
        if flechas and i:
            d.edge(x - hueco, y + h / 2, x - 2, y + h / 2)


def make_diagrams_20():
    ds = {}

    # 2 · El problema, la pregunta y los objetivos
    d = Diagram("El problema y la pregunta")
    d.zone("problema", 0, 0, 1000, 126, "El problema")
    fila(d, 35, 82, [
        ("Configurar", "Los modelos ya producen discurso con forma de aserción justificada."),
        ("Validar", "Nadie dice cuándo vale. Se trata de validez epistémica, no lógica.", "paper"),
        ("Responder", "¿Quién sostiene lo afirmado ante una comunidad?")], flechas=True, hueco=30, grupo="problema")
    d.box("", 0, 140, 1000, 108,
          "¿Qué criterios permiten validar el conocimiento producido con un modelo de lenguaje?",
          "¿Cuáles puede cumplir el sistema y cuáles exigen a alguien que responda?", "navy", 21, 18)
    d.zone("objetivos", 0, 262, 1000, 148, "Los objetivos en tres etapas")
    fila(d, 297, 104, [
        ("Reconstruir", "Objetivos 1 a 3. La validación, la agencia sin imputación y el acto del modelo."),
        ("Construir y contrastar el criterio", "Objetivos 4 y 5. La tipología y el caso de prueba.", "paper"),
        ("Formular la prótesis", "Objetivo 6. Sus condiciones epistémicas, políticas y situadas.")], flechas=True, hueco=30, grupo="objetivos")
    ds["problema"] = d

    # 3 · Tres condiciones
    d = Diagram("Validar es una sola cosa con tres condiciones")
    d.stack("res", 0, 0, 310, 268, "1 · Comprobar el resultado", [
        ("Que el resultado sea correcto", "Lo mide la ingeniería con tasas de acierto."),
        ("En un RAG · exactitud", "Comparar con una respuesta de referencia.", "paper")])
    d.stack("proc", 345, 0, 310, 268, "2 · Establecer el proceso", [
        ("Que el proceso esté bien hecho", "Validar una interpretación no es verificarla (Ricœur)."),
        ("En un RAG · fidelidad", "Cada afirmación, respaldada por los pasajes.", "paper")])
    d.stack("autor", 690, 0, 310, 268, "3 · Responder por lo afirmado", [
        ("Que alguien responda", "Imputabilidad (Ricœur)."),
        ("En un RAG · nadie lo mide", "Responde quien firma lo que el sistema entregó.", "planned")])
    d.edge(310, 134, 343, 134); d.edge(655, 134, 688, 134)
    fila(d, 288, 118, [
        ("Un mismo concepto", "Las dos primeras condiciones no se sostienen sin la tercera.", "navy"),
        ("Un modelo solo no valida", "La unidad de análisis es el conjunto de modelo e investigador."),
        ("No falta un módulo, falta alguien", "En la tercera condición la ingeniería no puede avanzar.", "paper")], x0=0, ancho=1000)
    ds["tres-condiciones"] = d

    # 4 · Hipótesis y lo que la pondría en cuestión
    d = Diagram("La hipótesis y lo que la pondría en cuestión")
    d.box("", 0, 0, 1000, 104,
          "La tradición cualitativa da los criterios para evaluar cómo interpreta un modelo.",
          "El modelo los cumple con más estabilidad cuanto más se juzgan desde el registro, y con menos cuanto más piden juicio situado.",
          "navy", 20, 17)
    d.zone("auditor", 0, 118, 240, 160, "Antes del contraste")
    d.box("auditor", 10, 153, 220, 115, "Prueba del auditor", "Terceros ordenan los criterios.")
    d.edge(240, 198, 268, 198)
    d.zone("regiones", 270, 118, 730, 160, "Tres regiones del criterio y su estabilidad esperada")
    fila(d, 153, 115, [
        ("Registro", "Basta la traza.\nMayor estabilidad."),
        ("Relación", "Pide fuentes independientes.\nEstabilidad intermedia.", "paper"),
        ("Posición", "Pide juicio situado.\nMenor estabilidad.")], x0=280, ancho=710, hueco=12, grupo="regiones")
    d.box("", 0, 292, 490, 118, "La hipótesis se debilita si",
          "en una serie de casos, evaluadores independientes encuentran igual estabilidad en los dos extremos.", "planned", 19, 15.5)
    d.box("", 510, 292, 490, 118, "Dos capacidades distintas",
          "Producir una interpretación y responder por ella. La primera se contrasta. La segunda se argumenta.", "navy", 19, 15.5)
    ds["hipotesis"] = d

    # 5 · Matriz Q, tarea agéntica y jerarquía de autores
    d = Diagram("Cómo se leyó el campo y con quién dialoga la tesis")
    d.box("", 0, 0, 330, 88, "105 trabajos en la matriz", "94 con veredicto. 62 citados.", "navy", 24, 17)
    d.stack("tarea", 0, 98, 330, 232, "Una tarea agéntica", [
        ("El modelo configura", "Verifica y arma la matriz."),
        ("El autor valida y responde", "Fija preguntas y decide qué citar.", "paper"),
        ("La IA como prótesis", "La misma metodología de la tesis.")])
    d.box("", 124, 340, 206, 70, "Explorar el mapa del campo ↗", "", "bare", 16, 14)
    d.zone("jerarquia", 360, 0, 640, 410, "Jerarquía de autores")
    niveles = [
        (330, 46, "Núcleo · Ricœur", "", "navy"),
        (540, 78, "Interlocutores · Austin, Habermas, Floridi", "El infortunio, las pretensiones de validez y el agente sin estados mentales.", "ice"),
        (560, 60, "Apoyos de conceptos propios · Ihde y Fricker", "La prótesis y el infortunio de prefiguración.", "paper"),
        (580, 46, "Fuentes del criterio · tradición cualitativa", "", "ice"),
        (600, 46, "Campo en discusión · 50 trabajos, por pregunta", "", "paper"),
        (620, 46, "Trasfondo · 10 autores, citados en un punto", "", "ice")]
    y = 38
    for w, h, head, body, skin in niveles:
        d.box("jerarquia", 680 - w / 2, y, w, h, head, body, skin, 17, 15, True)
        y += h + 8
    ds["campo"] = d

    # 6 · Seis categorías en tres pares
    d = Diagram("El marco teórico en seis categorías")
    d.stack("falta", 0, 0, 310, 316, "Qué falta", [
        ("Validación epistémica", "Cuándo una afirmación cuenta como conocimiento."),
        ("Agencia sin imputación", "Configura y actúa, pero no puede ser tenido por autor.", "paper")])
    d.stack("acto", 345, 0, 310, 316, "Qué acto resulta", [
        ("Infortunio de autoridad epistémica", "Una aserción fundamentada que nadie puede sostener."),
        ("Infortunio de prefiguración", "Interpretar a una comunidad desde un fondo ajeno.", "paper")])
    d.stack("gobierno", 690, 0, 310, 316, "Cómo se gobierna", [
        ("Criterio de validación", "Dice cuándo un paso se hizo bien."),
        ("Prótesis hermenéutica", "Modelo, arnés e investigador. El investigador responde.", "paper")])
    d.edge(310, 158, 343, 158); d.edge(655, 158, 688, 158)
    d.note("Cuatro categorías son propias", "La agencia sin imputación, los dos infortunios y la prótesis hermenéutica.", 334, 72)
    ds["categorias"] = d

    # 7 · Agencia sin imputación y quién responde
    d = Diagram("Agencia sin imputación y quién responde")
    d.zone("arco", 0, 0, 1000, 122, "El modelo leído con la triple mímesis")
    fila(d, 35, 78, [
        ("Mímesis I · Prefiguración", "Le es ajena. Su corpus es de otros."),
        ("Mímesis II · Configuración", "El modelo la habita.", "navy"),
        ("Mímesis III · Refiguración", "Es del lector, que aquí es el investigador.")], flechas=True, hueco=30, grupo="arco")
    d.stack("puente", 0, 134, 310, 276, "El puente es la identidad narrativa", [
        ("Quién es imputable", "Quien recibe de vuelta lo que configuró."),
        ("Al modelo no le vuelve nada", "Cada respuesta es una configuración nueva.", "paper"),
        ("Rastreabilidad sí", "Imputabilidad no.", "navy")])
    d.stack("exige", 345, 134, 310, 276, "Responder exige", [
        ("Permanecer", "Sostener mañana lo dicho hoy."),
        ("Tener algo que perder", "Crédito, sanción, lugar.", "paper"),
        ("Ser reconocido", "Una comunidad le pide cuentas."),
        ("Tesis condicional", "Quien las cumpla sería imputable.", "planned")])
    d.stack("desplaza", 690, 134, 310, 276, "La imputación se desplaza", [
        ("El investigador", "Por lo que afirma con el modelo."),
        ("La institución", "Por adoptarlo y certificar.", "paper"),
        ("La empresa", "Por un producto que habla con autoridad.")])
    d.edge(310, 272, 343, 272); d.edge(655, 272, 688, 272)
    ds["agencia"] = d

    # 8 · Los dos infortunios
    d = Diagram("Los dos infortunios")
    d.zone("autoridad", 0, 0, 610, 410, "Infortunio de autoridad epistémica · dos ejes independientes")
    d.box("autoridad", 160, 34, 215, 34, "Contenido verdadero", "", "bare", 16, 14, True)
    d.box("autoridad", 385, 34, 215, 34, "Contenido falso", "", "bare", 16, 14, True)
    d.box("autoridad", 6, 70, 152, 118, "Acto afortunado", "Hay quien lo sostiene.", "bare", 16, 14)
    d.box("autoridad", 6, 196, 152, 118, "Acto infortunado", "Nadie lo sostiene.", "bare", 16, 14)
    d.box("autoridad", 160, 70, 215, 118, "Aserción lograda", "Alguien afirma, acierta y responde.", "ice", 18, 15)
    d.box("autoridad", 385, 70, 215, 118, "Error de quien responde", "Se equivoca y se le piden cuentas.", "paper", 18, 15)
    d.box("autoridad", 160, 196, 215, 118, "Acierto del modelo", "Correcto, pero nadie lo sostiene.", "navy", 18, 15)
    d.box("autoridad", 385, 196, 215, 118, "Lo que se llama alucinación", "El único caso que se nota.", "navy", 18, 15)
    d.box("autoridad", 6, 322, 598, 80, "Toda salida del modelo está en la fila de abajo",
          "El infortunio nombra la fila entera. La alucinación, un solo caso.", "bare", 17, 15)
    d.stack("prefiguracion", 640, 0, 360, 410, "Infortunio de prefiguración", [
        ("Qué es", "Interpretar el material de una comunidad desde un fondo ajeno."),
        ("Quién es la agraviada", "Esa comunidad, que conoce su propia experiencia.", "paper"),
        ("No es un sesgo", "No hay valor correcto fuera de cómo ella se entiende."),
        ("Cómo se mide", "Comparando con personas que conocen el contexto.", "planned")])
    ds["infortunios"] = d

    # 9 · Prótesis hermenéutica y atrofia del juicio
    d = Diagram("La prótesis hermenéutica y el cuidado del juicio")
    d.stack("antes", 0, 0, 300, 192, "Investigador · primer extremo del arco", [
        ("Precomprensión", "Conoce el contexto."),
        ("Marco", "Fija la pregunta y las categorías.", "paper")])
    d.stack("protesis", 340, 0, 320, 192, "Modelo con arnés · prótesis del investigador", [
        ("Configura", "Recorre un corpus inabarcable.", "navy"),
        ("Registra", "Deja escrito cada paso.", "paper")])
    d.stack("despues", 700, 0, 300, 192, "Investigador · segundo extremo del arco", [
        ("Valida", "Lee en vez de creer."),
        ("Responde", "Sostiene lo que presenta.", "paper")])
    d.edge(300, 96, 338, 96); d.edge(660, 96, 698, 96)
    d.zone("atrofia", 0, 204, 1000, 148, "Contra la atrofia del juicio")
    fila(d, 239, 104, [
        ("Codificar a ciegas", "Antes de ver la salida del modelo."),
        ("Justificar", "Cada aceptación o rechazo, por escrito.", "paper"),
        ("Buscar el caso negativo", "La imagen que la categoría no explica."),
        ("La atrofia se mide", "Si su codificación se va pareciendo a la del modelo.", "planned")], hueco=14, grupo="atrofia")
    d.note("Más que supervisión", "La supervisión llega al final. Aquí el investigador está antes y después.", 358, 52)
    ds["protesis"] = d

    # 10 · Enfoque y caso de prueba
    d = Diagram("El enfoque y el caso de prueba")
    d.zone("enfoque", 0, 0, 1000, 178, "Enfoque hermenéutico de explicar y comprender · cuatro momentos")
    fila(d, 40, 124, [
        ("1 · Reconstrucción", "Entrega las categorías."),
        ("2 · Tipología", "Entrega los criterios ordenados.", "paper"),
        ("3 · Caso", "Entrega la frontera observada."),
        ("4 · Diseño conceptual", "Formula la prótesis.", "navy")], flechas=True, hueco=30, size=20, small=16, grupo="enfoque")
    d.zone("caso", 0, 198, 1000, 212, "El caso de prueba · tres contrastes")
    d.box("caso", 10, 238, 230, 160, "1.830 imágenes", "Cultura visual del narcotráfico colombiano.", "navy", 22, 16)
    fila(d, 238, 160, [
        ("Modelo frente a lectores locales", "La comparación central.", "planned"),
        ("Con teoría y sin teoría", "Separa lo que aporta el marco.", "planned"),
        ("Español e inglés", "Exploratorio.", "planned")], x0=260, ancho=730, hueco=16, size=19, small=16, grupo="caso")
    ds["metodo"] = d

    # 11 · Arquitectura del prototipo
    d = Diagram("La arquitectura del prototipo")
    capas = [
        ("entradas", "Entradas · las fija el investigador", [
            ("Corpus y catálogo", "1.830 imágenes catalogadas.", "ice"),
            ("Teoría inyectada", "Teoría Fundamentada y análisis visual.", "ice")]),
        ("arnes", "Arnés · orquesta el análisis paso a paso", [
            ("Seis pasos", "Del microanálisis a la integración.", "ice"),
            ("Criterios por paso", "Previsto en la tesis.", "planned"),
            ("Modelo multimodal", "Servicio externo por API.", "paper")]),
        ("registro", "Registro · lo que queda escrito", [
            ("Traza de cada paso", "Descripción, códigos y memo.", "ice"),
            ("Historial y libro de códigos", "Iteraciones y saturación.", "ice")]),
        ("lectura", "Lectura · quién juzga y quién responde", [
            ("Auditor", "Juzga solo con el registro. Previsto.", "planned"),
            ("Investigador", "Lee, acepta o rechaza, y responde.", "navy")])]
    for i, (nombre, titulo, cajas) in enumerate(capas):
        y = i * 105
        d.zone(nombre, 0, y, 720, 95, titulo)
        fila(d, y + 34, 53, cajas, x0=10, ancho=700, hueco=24 if len(cajas) == 3 else 20,
             flechas=(nombre == "arnes"), size=16.5, small=14, grupo=nombre)
        if i:
            d.edge(360, y - 10, 360, y - 1)
    d.zone("vive", 740, 0, 260, 410, "Dónde vive cada condición")
    for i, (head, body, skin) in enumerate([
            ("Responder", "Fija entradas y teoría.", "navy"),
            ("Comprobar", "En ningún componente.", "paper"),
            ("Establecer", "En el registro.", "ice"),
            ("Responder", "Asume el resultado.", "navy")]):
        d.box("vive", 750, i * 105 + 34, 240, 53, head, body, skin, 16.5, 14)
    ds["arquitectura"] = d

    # 12 · Cronograma y capítulos
    d = Diagram("El cronograma y los seis capítulos")
    d.zone("crono", 0, 0, 1000, 168, "Dieciocho meses en tres semestres")
    fila(d, 34, 54, [
        ("Semestre 1", "Capítulos 1 a 3 y aval ético."),
        ("Semestre 2", "Tipología, capítulo 4 y contrastes."),
        ("Semestre 3", "Capítulos 5 y 6, revisión y entrega.")], flechas=True, hueco=30, size=17, small=14.5, grupo="crono")
    fila(d, 94, 66, [
        ("Hito 1 · mes 7", "Capítulos 1 a 3 escritos y artículo base sometido.", "paper"),
        ("Hito 2 · mes 13", "Tipología, capítulo 4 y contrastes terminados.", "paper"),
        ("Hito 3 · mes 18", "Entrega de la versión final revisada.", "navy")], hueco=30, size=17, small=14.5, grupo="crono")
    d.zone("capitulos", 0, 178, 1000, 232, "La tesis en seis capítulos · cada uno es condición del siguiente")
    caps = [("1 · Del bloqueo ontológico a la validación", "No comprender no impide valer.", "ice"),
            ("2 · Configurar sin refigurar", "Triple mímesis y agencia sin imputación.", "paper"),
            ("3 · Infortunios de autoridad epistémica", "El acto del modelo.", "ice"),
            ("4 · Criterios sin sujeto", "La tipología y la prueba del auditor.", "paper"),
            ("5 · El andamiaje a prueba", "Prototipo, corpus y tres contrastes.", "ice"),
            ("6 · La prótesis hermenéutica", "El concepto y sus condiciones.", "navy")]
    fila(d, 212, 88, caps[:3], flechas=True, hueco=30, size=17, small=14.5, grupo="capitulos")
    fila(d, 316, 88, caps[3:], flechas=True, hueco=30, size=17, small=14.5, grupo="capitulos")
    d.route((835, 300), (835, 308), (165, 308), (165, 314))
    ds["cierre-de-ruta"] = d
    return ds


DIAGRAMAS_20 = make_diagrams_20()
SLIDE_IDS_20 = ["portada", "problema", "tres-condiciones", "hipotesis", "campo", "categorias",
                "agencia", "infortunios", "protesis", "metodo", "arquitectura", "cierre-de-ruta", "cierre"]


def retoques(target):
    """Limpia las notas, pone la miniatura del mapa y declara el tipo de las imágenes .jpg."""
    from pptx import Presentation
    from pptx.util import Inches
    doc = Presentation(str(target))
    for slide, sid in zip(doc.slides, SLIDE_IDS_20):
        if sid not in DIAGRAMAS_20:
            continue
        notas = slide.notes_slide.notes_text_frame
        texto = notas.text
        if MARCA_NOTAS in texto:
            notas.text = texto.split(MARCA_NOTAS)[0].strip()
        if sid == "campo":
            escala = .0119
            foto = slide.shapes.add_picture(str(ASSETS / "campo.png"), Inches(.72), Inches(1.56 + 340 * escala),
                                            height=Inches(70 * escala))
            foto.name = "Mapa del campo"
            foto._element.nvPicPr.cNvPr.set("descr", "Detalle del grafo del campo del proyecto, con autores y conceptos conectados.")
            foto.click_action.hyperlink.address = MAPA
            for forma in slide.shapes:
                if forma.has_text_frame and forma.text.startswith("Explorar el mapa"):
                    forma.text_frame.paragraphs[0].runs[0].hyperlink.address = MAPA
    doc.save(str(target))
    declarar_jpg(target)


def declarar_jpg(target):
    target = Path(target)
    marca = '<Default Extension="jpg" ContentType="image/jpeg"/>'
    with zipfile.ZipFile(target) as z:
        tipos = z.read("[Content_Types].xml").decode("utf-8")
        hay_jpg = any(n.lower().endswith(".jpg") for n in z.namelist())
        if not hay_jpg or 'Extension="jpg"' in tipos:
            return
        tipos = tipos.replace("<Default ", marca + "<Default ", 1)
        temporal = target.with_suffix(".tmp")
        with zipfile.ZipFile(temporal, "w", zipfile.ZIP_DEFLATED) as salida:
            for item in z.infolist():
                datos = tipos.encode("utf-8") if item.filename == "[Content_Types].xml" else z.read(item.filename)
                salida.writestr(item, datos)
    shutil.move(str(temporal), str(target))


def construir(source, target):
    esquemas.DIAGRAMS = DIAGRAMAS_20
    esquemas.rewrite_pptx(Path(source), Path(target), SLIDE_IDS_20)
    retoques(target)


if __name__ == "__main__":
    construir(sys.argv[1], sys.argv[2])

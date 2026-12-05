"""Láminas de arquitectura del coloquio, compartidas entre PowerPoint y HTML."""
from html import escape
from pathlib import Path
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
NAVY, BLUE, PAPER = "233848", "446477", "FCFBF8"
LINE, MUTED, ICE = "A8B9BF", "435864", "E8EEF0"
SKINS = {
    "paper": ("FFFFFF", "CED9DC", NAVY),
    "ice": (ICE, ICE, NAVY),
    "navy": (NAVY, NAVY, "FFFFFF"),
    "planned": ("FBF7ED", "9D794A", NAVY),
    "bare": (None, None, NAVY),
}


class Diagram:
    def __init__(self, title):
        self.title = title
        self.items = []

    def zone(self, name, x, y, w, h, title):
        self.items.append(dict(kind="frame", name=name, x=x,y=y,w=w,h=h,head=title))
        return name

    def box(self, group, x,y,w,h, head, body="", skin="ice", size=19, small=15, center=False):
        self.items.append(dict(kind="box",group=group,x=x,y=y,w=w,h=h,head=head,body=body,
                               skin=skin,size=size,small=small,center=center))

    def edge(self, x,y,ex,ey, arrow=True):
        self.items.append(dict(kind="edge",x=x,y=y,end_x=ex,end_y=ey,arrow=arrow,color=BLUE))

    def route(self,*points):
        for i,(a,b) in enumerate(zip(points,points[1:])):
            self.edge(*a,*b,i==len(points)-2)

    def stack(self, name, x, y, w, h, title, rows):
        """A named domain encloses its operations and records as in the prototype diagram."""
        self.zone(name,x,y,w,h,title)
        gap=7
        inner=(h-45-(len(rows)-1)*gap)/len(rows)
        for i,row in enumerate(rows):
            head,body,*skin=row
            self.box(name,x+10,y+35+i*(inner+gap),w-20,inner,head,body,skin[0] if skin else "ice")

    def note(self, head, body, y=341, h=65):
        self.box("",0,y,1000,h,head,body,"bare",18,15)


def make_diagrams():
    ds = {}
    d=Diagram("El problema de la validación epistémica")
    d.stack("acto",0,12,303,252,"Lo que produce el modelo",[
        ("Una interpretación","Ordena el material y propone una lectura."),
        ("Una aserción con razones","El texto puede circular como resultado de investigación.","paper")])
    d.stack("validez",349,12,303,252,"Lo que exige la validación",[
        ("Examen del proceso","¿Qué justifica el paso de la evidencia a la afirmación?"),
        ("Criterios cualitativos","La tradición metodológica permite explicitar esas exigencias.","paper")])
    d.stack("imputacion",697,12,303,252,"Quién responde",[
        ("Juicio situado","Alguien sopesa lecturas rivales y asume una interpretación."),
        ("Comunidad crítica","Otros pueden pedir razones y exigir una revisión.","paper")])
    d.route((303,143),(347,143));d.route((652,143),(695,143))
    d.box("",0,294,1000,96,"Lo que busca determinar la tesis","Qué criterios pueden gobernar el razonamiento de un modelo y dónde comienza la exigencia de un sujeto imputable.","navy",21,18)
    ds["planteamiento"]=d
    d=Diagram("Validar es una sola cosa con tres condiciones")
    d.stack("res",0,10,315,268,"1 · Comprobar el resultado",[
        ("Objeto de juicio","El contenido de la afirmación."),
        ("Pregunta","¿Contra qué podría comprobarse?","paper")])
    d.stack("proc",342,10,315,268,"2 · Establecer el proceso",[
        ("Evidencia","Indicios, decisiones y razones que los vinculan."),
        ("Operación del auditor","Juzgar si el paso se justifica en la traza.","paper")])
    d.stack("autor",684,10,316,268,"3 · Responder por lo afirmado",[
        ("Posición","El investigador sostiene o revisa su lectura."),
        ("Instancia crítica","Una comunidad puede pedirle razones.","paper")])
    d.edge(315,144,340,144);d.edge(657,144,682,144)
    d.note("Tres condiciones de un mismo concepto","Las dos primeras no se sostienen sin la tercera. Un modelo solo no valida.",299,90)
    ds["tres-condiciones"]=d
    d=Diagram("Cómo se articulan los objetivos")
    d.stack("base",0,9,340,301,"Reconstrucción · objetivos 1 a 3",[
        ("1. Validación","Del debate sobre comprensión al valor epistémico."),
        ("2. Agencia","Caracterizar la configuración sin imputación.","paper"),
        ("3. Acto","Distinguir infortunio de autoridad y de prefiguración.")])
    d.stack("desarrollo",378,9,320,301,"Tipología y contraste",[
        ("4. Construir el criterio","Extraer exigencias de la metodología cualitativa."),
        ("5. Someterlo a prueba","Contrastar su cumplimiento en el archivo visual.","paper")])
    d.stack("sintesis",734,9,266,301,"Diseño conceptual",[
        ("6. Formular la prótesis","Explicitar sus condiciones epistémicas, políticas y situadas."),
        ("Resultado esperado","Delimitar lo delegable y lo que exige un sujeto imputable.","paper")])
    d.edge(340,158,375,158);d.edge(698,158,731,158)
    d.note("Qué pasa de una etapa a la siguiente","Las categorías filosóficas orientan la tipología. El caso permite discutir qué responsabilidades debe conservar el investigador.")
    ds["objetivos"]=d
    d=Diagram("La hipótesis en dos partes")
    d.box("",0,0,490,112,"1 · De dónde salen los criterios","La tradición cualitativa da criterios para evaluar el razonamiento de un modelo.","navy",19,16.5)
    d.box("",510,0,490,112,"2 · Qué ocurrirá al aplicarlos","Más estables si se juzgan desde el registro. Menos estables si piden juicio situado.","navy",19,16.5)
    d.stack("orden",0,128,300,275,"Antes · ordenar",[
        ("Prueba del auditor","¿Basta el registro para juzgar el paso?"),
        ("Lo hacen terceros","Antes de mirar los resultados.","paper")])
    d.stack("medir",350,128,300,275,"Durante · medir",[
        ("Serie de casos","Cada criterio se examina en varias interpretaciones.","planned"),
        ("Evaluadores independientes","No juzga solo el autor.","paper")])
    d.stack("esperado",700,128,300,275,"Lo que se espera",[
        ("Registro","Basta la traza. Más estable."),
        ("Relación","Pide contraste independiente.","paper"),
        ("Posición","Pide juicio situado. Menos estable.")])
    d.edge(300,265,348,265);d.edge(650,265,698,265)
    ds["hipotesis"]=d
    d=Diagram("Qué exige la imputabilidad")
    d.stack("salida",0,16,230,260,"Salida del modelo",[
        ("Primera aserción","Una respuesta presenta razones."),
        ("Nueva consulta","El sistema puede producir otra configuración.","paper")])
    d.stack("requisitos",272,16,411,260,"Condiciones para atribuir el acto",[
        ("Permanencia","Quien afirma puede sostener mañana su palabra."),
        ("Consecuencias","Su crédito o su posición están en juego.","paper"),
        ("Reconocimiento","Una comunidad sabe a quién pedir cuentas.")])
    d.stack("alcance",725,16,275,260,"Alcance de la tesis",[
        ("Diagnóstico actual","La traza permite reconstruir respuestas."),
        ("Tesis condicional","Reunir las tres condiciones permitiría hablar de imputabilidad.","paper")])
    d.edge(230,145,270,145);d.edge(683,145,723,145)
    d.note("Qué exige un argumento filosófico","La estabilidad de una salida puede medirse en el caso. Sostener que un agente responde por ella exige justificar su posición ante otros.",300,92)
    ds["por-que-no-responde"]=d
    d=Diagram("A quién se atribuye cada decisión")
    d.stack("diseno",0,12,300,270,"Diseño del sistema",[
        ("Empresa","Decide qué producto se despliega y cómo presenta sus salidas."),
        ("Ámbito de respuesta","El diseño de un sistema que habla con forma de autoridad.","paper")])
    d.stack("adopcion",350,12,300,270,"Adopción y certificación",[
        ("Institución","Adopta el sistema y fija el uso de sus resultados."),
        ("Ámbito de respuesta","Las decisiones de adopción y certificación.","paper")])
    d.stack("acto",700,12,300,270,"Interpretación concreta",[
        ("Investigador","Lee la traza, acepta o rechaza la categoría."),
        ("Ámbito de respuesta","La afirmación que finalmente sostiene.","paper")])
    d.edge(300,147,347,147);d.edge(650,147,697,147)
    d.note("Dos preguntas diferentes","La rastreabilidad permite seguir una acción hasta su fuente. La imputabilidad permite exigir razones a quien asume esa acción.",303,89)
    ds["quien-responde"]=d
    d=Diagram("Contraste de las categorías sobre una misma imagen")
    d.stack("subcorpus",0,68,220,192,"Evidencia común",[
        ("Subcorpus situado","Se conserva la procedencia de cada imagen y se compara el mismo material.")])
    d.stack("modelo",274,1,342,145,"Lectura del modelo",[
        ("Categorías y memo","El arnés registra qué rasgos sustentan cada categoría.")])
    d.stack("local",274,173,342,145,"Lectura local independiente",[
        ("Codificaciones locales","Personas que conocen el contexto interpretan el mismo material.","planned")])
    d.stack("exam",671,68,329,192,"Examen de la divergencia",[
        ("Entre lecturas","Comparar la distancia modelo–lectores con el desacuerdo de los lectores entre sí.","planned")])
    d.route((220,162),(245,162),(245,74),(272,74));d.route((245,162),(245,244),(272,244))
    d.route((616,74),(641,74),(641,162),(669,162));d.route((616,244),(641,244),(641,162))
    d.note("Hipótesis de exterioridad","Una categoría puede ser consistente y, aun así, imponer una lectura ajena. El desacuerdo debe interpretarse con el contexto de la comunidad.")
    ds["infortunio-prefiguracion"]=d
    d=Diagram("Arquitectura de la prótesis hermenéutica")
    d.stack("humano1",0,18,241,234,"Investigador · encuadre",[
        ("Precomprensión","Sitúa el corpus y formula la pregunta."),
        ("Marco de análisis","Selecciona qué categorías y fuentes emplear.","paper")])
    d.stack("arnes",278,18,414,234,"Mediación · modelo y arnés",[
        ("Configuración","Propone descripciones, códigos y memos sobre el material."),
        ("Registro auditable","Vincula cada salida con el paso, la instrucción y la imagen.","paper")])
    d.stack("humano2",730,18,270,234,"Investigador · juicio",[
        ("Contraste","Lee, corrige o rechaza la interpretación."),
        ("Imputación","Responde por lo que presenta como conocimiento.","paper")])
    d.edge(241,130,276,130);d.edge(692,130,728,130)
    d.route((862,252),(862,295),(121,295),(121,254))
    d.box("",280,278,410,35,"Revisión del encuadre y nueva lectura",skin="paper",size=15,center=True)
    d.note("Lugar de la responsabilidad","El sistema amplía la capacidad de configurar el archivo. El investigador fija el marco al comienzo y asume el juicio al final.")
    ds["protesis"]=d
    d=Diagram("Cómo detectar la atrofia del juicio")
    d.stack("prev",0,9,300,283,"Antes de ver el resultado",[
        ("Muestra a ciegas","El investigador codifica antes de consultar la lectura del modelo."),
        ("Registro","Se conserva la codificación independiente.","paper")])
    d.stack("contr",350,9,300,283,"Al contrastar las lecturas",[
        ("Aceptar o rechazar","Se justifica por escrito cada decisión."),
        ("Caso negativo","Se vuelve a la imagen que la categoría no explica.","paper")])
    d.stack("tiempo",700,9,300,283,"Con el uso continuado",[
        ("Comparación","Observar si las lecturas independientes se aproximan a las del modelo."),
        ("Pregunta de Vallor","¿Se conserva la capacidad de revisar y disentir?","planned")])
    d.edge(300,150,348,150);d.edge(650,150,698,150)
    d.note("Condición de diseño","El procedimiento reserva al investigador decisiones de interpretación que debe ejercer y documentar.")
    ds["atrofia-del-juicio"]=d
    d=Diagram("Diseño de los tres contrastes empíricos")
    d.stack("archivo",0,62,203,229,"Archivo y muestra",[
        ("Corpus","1.830 imágenes de cultura visual del narcotráfico colombiano."),
        ("Unidad de análisis","Una traza por paso del subcorpus.","paper")])
    d.stack("ensayos",253,0,376,327,"Comparaciones previstas",[
        ("Modelo ↔ lectores locales","Se interpreta el mismo material. El desacuerdo entre lectores sirve de referencia.","planned"),
        ("Con teoría ↔ sin teoría","Se ejecuta el protocolo con y sin el marco inyectado.","planned"),
        ("Español ↔ inglés","Se cambia el idioma de la instrucción.","planned")])
    d.stack("alcances",671,0,329,327,"Qué permite inferir cada contraste",[
        ("Exterioridad hermenéutica","¿Se imponen categorías ajenas al contexto?"),
        ("Aporte del marco","¿Se fuerzan más las categorías al retirar la teoría?","paper"),
        ("Sensibilidad al idioma","Contraste exploratorio. El desempeño lingüístico puede explicar la diferencia.")])
    d.edge(203,177,226,177,False);d.edge(226,84,226,273,False)
    for cy in (83,180,277):
        d.edge(226,cy,251,cy)
        d.edge(629,cy,669,cy)
    d.note("Qué debilitaría la hipótesis","El gradiente se debilita si los evaluadores encuentran estabilidad comparable en posición y registro. La coincidencia entre familias de modelos aporta evidencia débil.")
    ds["caso-de-prueba"]=d
    d=Diagram("El ciclo del dato pone a prueba la hipótesis")
    for i,(head,body,skin) in enumerate([
        ("Dato","Una imagen del corpus.","ice"),
        ("Configuración","El modelo describe, categoriza y deja un memo.","paper"),
        ("Registro","La traza guarda cada paso.","ice"),
        ("Auditoría","¿La categoría se justifica en la traza?","paper"),
        ("Juicio situado","¿Es un decomiso? Procedencia y contexto.","planned")]):
        d.box("",i*206,8,176,118,head,body,skin,19,15)
        if i: d.edge(i*206-30,67,i*206-2,67)
    d.route((912,126),(912,172),(88,172),(88,128))
    d.box("",300,150,400,44,"El investigador acepta, corrige o rechaza","","paper",16,14,True)
    d.box("",0,215,490,84,"Lo que se mide","La estabilidad de cada criterio en una serie de casos.","ice",19,15.5)
    d.box("",510,215,490,84,"La hipótesis se debilita si","evaluadores independientes hallan igual estabilidad en los dos extremos.","planned",19,15.5)
    d.edge(490,257,508,257)
    d.box("",0,318,1000,88,"Producir una interpretación y responder por ella son capacidades distintas.","La primera se contrasta en el experimento. La segunda pide un argumento sobre la imputabilidad.","navy",19,16.5)
    ds["que-la-pone-en-cuestion"]=d
    d=Diagram("La agencia sin imputación es un arco que no se cierra")
    d.stack("pre",0,8,300,190,"Mímesis I · Prefiguración",[
        ("Qué es","El mundo previo desde el que se narra."),
        ("En el modelo","Le es ajena. Su corpus es de otros.","paper")])
    d.stack("conf",350,8,300,190,"Mímesis II · Configuración",[
        ("Qué es","Ordenar, describir, tramar."),
        ("En el modelo","La habita con gran competencia.","paper")])
    d.stack("ref",700,8,300,190,"Mímesis III · Refiguración",[
        ("Qué es","El lector cruza lo configurado con su mundo."),
        ("Aquí","El lector existe. Es el investigador.","paper")])
    d.edge(300,103,348,103);d.edge(650,103,698,103)
    d.box("",700,222,300,74,"Lo leído vuelve","a quien configuró, para que responda.","paper",18,15)
    d.box("",350,222,300,74,"Imputable es","quien lo recibe y se reconoce en ello.","ice",18,15)
    d.box("",0,222,300,74,"Al modelo","no le vuelve nada.","planned",18,15)
    d.edge(850,198,850,220);d.edge(700,259,652,259);d.edge(350,259,302,259)
    d.box("",0,318,1000,88,"Agencia sin imputación","Un agente configura y actúa con consecuencias, pero no puede ser tenido por autor. El arco lo cierra el investigador.","navy",20,16.5)
    ds["agencia-sin-imputacion"]=d
    d=Diagram("La tesis en seis capítulos")
    caps=[("1 · Del bloqueo ontológico a la validación","No comprender no impide valer. Las tres condiciones.","ice"),
          ("2 · Configurar sin refigurar","Triple mímesis, imputabilidad y agencia sin imputación.","paper"),
          ("3 · Infortunios de autoridad epistémica","El acto del modelo, con Austin, Habermas y Floridi.","ice"),
          ("4 · Criterios sin sujeto","La tipología y la prueba del auditor.","paper"),
          ("5 · El andamiaje a prueba","Prototipo, corpus y tres contrastes.","ice"),
          ("6 · La prótesis hermenéutica","El concepto y sus condiciones.","navy")]
    for i,(head,body,skin) in enumerate(caps):
        d.box("",(i%3)*350,8+(i//3)*162,300,130,head,body,skin,18,15)
    d.edge(300,73,348,73);d.edge(650,73,698,73)
    d.route((850,138),(850,154),(150,154),(150,168))
    d.edge(300,235,348,235);d.edge(650,235,698,235)
    d.note("Una cadena","Cada capítulo resuelve una tensión que es condición del siguiente. Los tres primeros parten de un artículo ya escrito.",322,82)
    ds["capitulos"]=d
    d=Diagram("El ejemplo de un sistema RAG")
    for i,(head,body,skin) in enumerate([
        ("Pregunta","Alguien consulta al asistente.","ice"),
        ("Recuperación","El sistema busca pasajes en sus documentos.","paper"),
        ("Redacción","El modelo escribe apoyado en esos pasajes.","paper"),
        ("Respuesta","Llega con citas y forma de autoridad.","ice")]):
        d.box("",i*260,8,220,112,head,body,skin,19,15)
        if i: d.edge(i*260-40,64,i*260-2,64)
    d.box("",0,150,315,130,"Exactitud","Compara la respuesta con una respuesta de referencia. Es comprobar.","ice",19,15.5)
    d.box("",342,150,315,130,"Fidelidad","Revisa si cada afirmación está respaldada por los pasajes. Es establecer el proceso.","ice",19,15.5)
    d.box("",684,150,316,130,"¿Quién responde?","Ninguna medida lo dice, si el pasaje no aplicaba al caso.","planned",19,15.5)
    d.edge(315,215,340,215);d.edge(657,215,682,215)
    d.box("",0,305,1000,96,"La tercera condición no la cumple el sistema","La cumple quien firma lo que el asistente le entregó.","navy",20,17)
    ds["ejemplo-rag"]=d
    return ds


DIAGRAMS = make_diagrams()

def web_diagram(diagram):
    """One responsive diagram. Mobile uses the same labeled nodes in reading order."""
    pieces = []
    for el in diagram.items:
        if el["kind"] != "edge":
            continue
        x,y,ex,ey=[el[k] for k in ("x","y","end_x","end_y")]
        color="#"+el["color"]
        pieces.append(f'<line x1="{x}" y1="{y}" x2="{ex}" y2="{ey}" stroke="{color}" stroke-width="2.8"/>')
        if el["arrow"]:
            angle=math.atan2(ey-y,ex-x)
            ends=[(ex-10*math.cos(angle+t),ey-10*math.sin(angle+t)) for t in (-.52,.52)]
            points=" ".join(f"{a:.2f},{b:.2f}" for a,b in [ends[0],(ex,ey),ends[1]])
            pieces.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.8"/>')
    connections='<svg aria-hidden="true" class="vx-edges" viewBox="0 0 1000 410" preserveAspectRatio="none">'+''.join(pieces)+'</svg>'
    def tile(el):
        x,y,w,h=[el[k] for k in ("x","y","w","h")]
        css=f'left:{x/10:g}%;top:{y/4.1:g}%;width:{w/10:g}%;height:{h/4.1:g}%;'
        bg,border,color=SKINS[el["skin"]]
        css+=f'--bg:{("#"+bg) if bg else "transparent"};--stroke:{("#"+border) if border else "transparent"};--fg:#{color};--head:{el["size"]/10:g}cqw;--small:{el["small"]/10:g}cqw;'
        head=escape(el["head"])
        body=escape(el["body"]).replace("\n","<br>")
        label=f'<strong>{head}</strong>'+(f'<span>{body}</span>' if body else '')
        classes="vx-node"+(" vx-center" if el["center"] else "")+(" vx-wide" if w==1000 else "")
        if el["skin"]=="planned":
            classes+=" vx-propuesto"
        return f'<div class="{classes}" style="{css}">{label}</div>'
    groups=[]
    for fr in diagram.items:
        if fr.get("group") == "":
            groups.append(tile(fr))
            continue
        if fr["kind"] != "frame":
            continue
        members=[el for el in diagram.items if el.get("group")==fr["name"]]
        x,y,w,h=[fr[k] for k in ("x","y","w","h")]
        coords=f'left:{x/10:g}%;top:{y/4.1:g}%;width:{w/10:g}%;height:{h/4.1:g}%;'
        title=escape(fr["head"])
        frame=f'<h3 class="vx-zone-title" style="{coords}">{title}</h3>'
        groups.append('<div class="vx-group">'+frame+''.join(tile(el) for el in members)+'</div>')
    return '<div class="vx-frame"><div class="vx-stage tech-stage">' + connections + ''.join(groups) + '</div></div>'


def rewrite_pptx(source, target, ids):
    """Retain the complete argument in notes and build the projected layer with native shapes."""
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
    from pptx.dml.color import RGBColor
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Inches, Pt

    doc=Presentation(str(source))
    if len(doc.slides)!=len(ids):
        raise ValueError("La presentación y el índice web tienen distinto número de secciones")
    def rgb(value):
        return RGBColor.from_string(value)
    def style(par, text, size, face, color, bold, center):
        par.text=text
        par.alignment=PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        par.space_after=Pt(0)
        par.space_before=Pt(0)
        for run in par.runs:
            run.font.name=face
            run.font.size=Pt(size)
            run.font.color.rgb=rgb(color)
            run.font.bold=bold
    for index, (slide,sid) in enumerate(zip(doc.slides,ids),1):
        if sid not in DIAGRAMS:
            continue
        diagram=DIAGRAMS[sid]
        original=[]
        title_shape=None
        for sh in list(slide.shapes):
            if sh.has_text_frame and sh.text.strip() and not sh.text.strip().isdigit():
                original.append(sh.text.strip().replace("\v"," "))
            if sh.has_table:
                original.extend(" · ".join(c.text for c in row.cells) for row in sh.table.rows)
            if sid=="cierre" and sh.top < Inches(2.45):
                if sh.has_text_frame and sh.text.startswith("Aportes esperados"):
                    title_shape=sh
                continue
            if sid!="cierre" and sh.top < Inches(1.32):
                if sh.has_text_frame and sh.is_placeholder and sh.text.strip():
                    title_shape=sh
                continue
            sh._element.getparent().remove(sh._element)
        if title_shape is None:
            raise ValueError("No se encontró el título de la diapositiva "+str(index))
        tf=title_shape.text_frame
        runs=tf.paragraphs[0].runs
        if runs:
            runs[0].text=diagram.title
            for r in runs[1:]:
                r.text=""
        else:
            tf.paragraphs[0].text=diagram.title
        notes=slide.notes_slide.notes_text_frame
        notes.text=notes.text.strip()+"\n\nDesarrollo para la exposición\n"+"\n".join(original)
        scale=.0119
        top=2.52 if sid=="cierre" else 1.56
        ox=lambda n: Inches(.72+n*scale)
        oy=lambda n: Inches(top+n*scale)
        length=lambda n: Inches(n*scale)
        for el in sorted(diagram.items,key=lambda a:{"frame":0,"edge":1,"box":2}[a["kind"]]):
            x,y=el["x"],el["y"]
            if el["kind"]=="edge":
                line=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,ox(x),oy(y),ox(el["end_x"]),oy(el["end_y"]))
                line.line.color.rgb=rgb(el["color"])
                line.line.width=Pt(1.8)
                if el["arrow"]:
                    arrow=OxmlElement("a:tailEnd");arrow.set("type","triangle")
                    line._element.spPr.get_or_add_ln().append(arrow)
                continue
            w,h=el["w"],el["h"]
            if el["kind"]=="frame":
                frame=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,ox(x),oy(y),length(w),length(h))
                frame.name="Área · "+el["head"]
                frame.fill.solid(); frame.fill.fore_color.rgb=rgb("FFFFFF")
                frame.line.color.rgb=rgb(LINE);frame.line.width=Pt(.95)
                lab=slide.shapes.add_textbox(ox(x+10),oy(y+2),length(w-20),length(30))
                lab.text_frame.margin_left=lab.text_frame.margin_top=0
                lab.text_frame.margin_right=lab.text_frame.margin_bottom=0
                lab.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
                style(lab.text_frame.paragraphs[0],el["head"],11.7,"PT Sans",BLUE,True,False)
                continue
            bg,border,color=SKINS[el["skin"]]
            if bg:
                shape=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,ox(x),oy(y),length(w),length(h))
                shape.fill.solid();shape.fill.fore_color.rgb=rgb(bg)
                shape.line.color.rgb=rgb(border);shape.line.width=Pt(.85)
            else:
                shape=slide.shapes.add_textbox(ox(x),oy(y),length(w),length(h))
            if el["skin"]=="planned":
                from pptx.enum.dml import MSO_LINE_DASH_STYLE
                shape.line.dash_style=MSO_LINE_DASH_STYLE.DASH
            shape.name=el["head"]
            frame=shape.text_frame
            frame.clear();frame.word_wrap=True;frame.auto_size=MSO_AUTO_SIZE.NONE
            frame.vertical_anchor=MSO_ANCHOR.MIDDLE
            frame.margin_left=frame.margin_right=length(9)
            frame.margin_top=frame.margin_bottom=length(3)
            style(frame.paragraphs[0],el["head"],el["size"]*.84,"Helvetica Neue",color,True,el["center"])
            if el["body"]:
                para=frame.add_paragraph()
                style(para,el["body"].replace("\n","\v"),el["small"]*.84,"PT Sans",color,False,el["center"])
                para.space_before=Pt(2)
        number=slide.shapes.add_textbox(Inches(12.25),Inches(6.98),Inches(.45),Inches(.3))
        style(number.text_frame.paragraphs[0],str(index),10,"PT Sans",BLUE,False,True)
    doc.save(str(target))


SLIDE_IDS = ["portada","planteamiento","tres-condiciones","ejemplo-rag","justificacion","pregunta","objetivos",
             "hipotesis","que-la-pone-en-cuestion","matriz-q","dialogo-base","categorias","agencia-sin-imputacion",
             "por-que-no-responde","quien-responde","infortunio-autoridad","infortunio-prefiguracion","protesis",
             "atrofia-del-juicio","metodologia","arquitectura","caso-de-prueba","cronograma","capitulos","cierre"]


if __name__=="__main__":
    rewrite_pptx(Path(sys.argv[1]),Path(sys.argv[2]),SLIDE_IDS)

from esquemas import DIAGRAMS, SLIDE_IDS, web_diagram
import sys
out = sys.argv[1]
FIRMA = "Carlos Isaac Zainea Maya · X Coloquio de Posgrados · 5 de diciembre de 2026"
BLOQUES = {"apertura": "Apertura", "planteamiento": "Planteamiento", "justificacion": "Justificación, pregunta, objetivos e hipótesis", "marco": "Marco teórico", "metodologia": "Metodología", "cierre": "Cierre"}

def obs(t): return f"<!--OBS:{t}-->"
def resp(h, t, cls=""): return f'<p class="resp{" " + cls if cls else ""}"><strong>{h}</strong> {t}</p>'
def card(h, t, osc=False, cls=""):
    c = "tarjeta" + (" osc" if osc else "") + (" " + cls if cls else "")
    return f'<div class="{c}"><h3>{h}</h3><p>{t}</p></div>'
def lista(items, tag="p"):
    li = ""
    for i, (h, t) in enumerate(items, 1):
        if tag == "h3":
            li += f'<li><span class="nc" aria-hidden="true">{i}</span><div><h3>{h}</h3><p>{t}</p></div></li>\n'
        else:
            li += f'<li><span class="nc" aria-hidden="true">{i}</span><p><strong>{h}.</strong> {t}</p></li>\n'
    return f'<ol class="lista-n">\n{li}</ol>'
def tabla(heads, rows, label, cls="tb"):
    th = "".join(f'<th scope="col">{h}</th>' for h in heads)
    tr = ""
    for r in rows:
        tr += "<tr>" + f'<th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>\n"
    return f'<div class="tabla-wrap" role="region" aria-label="{label}" tabindex="0"><table class="{cls}"><thead><tr>{th}</tr></thead>\n<tbody>\n{tr}</tbody></table></div>'

S = []  # (id, bloque, titulo, cuerpo, nota)

# 1 Portada
S.append(("portada", "apertura", "Criterios de validación epistémica de las agencias para el razonamiento artificial desde la hermenéutica de Ricœur", """
<p class="problema-portada">¿Cuándo vale como conocimiento lo que producimos con un modelo de lenguaje y quién puede responder por ello?</p>
<div class="argumento-portada"><h2>De la configuración a la imputación</h2><ol><li><strong>Configurar</strong><span>El modelo formula una interpretación y ofrece razones.</span></li><li><strong>Validar</strong><span>¿Qué criterios permiten juzgar si esas razones sostienen la interpretación?</span></li><li><strong>Responder</strong><span>¿Quién puede sostener, revisar o retirar lo afirmado ante otros?</span></li></ol></div>
<div class="datos">
<p><strong>Carlos Isaac Zainea Maya</strong></p>
<p>Proyecto de tesis doctoral · Director: Juan Carlos Moreno Ortiz</p>
<p>Doctorado en Filosofía · Universidad Santo Tomás</p>
<p>5 de diciembre de 2026</p>
</div>
<a class="entrada" href="#planteamiento">Comenzar la presentación <span aria-hidden="true">↓</span></a>
""", "El esquema presenta el problema del proyecto doctoral: el modelo configura una interpretación, la metodología cualitativa aporta criterios para examinarla y el investigador responde por lo que afirma. Ilustración conceptual generada para la portada. Líneas regulares atraviesan dos planos transparentes y se convierten en una huella dactilar ocre. Las observaciones recibidas se responden en el lugar del argumento que tocan."))

# 2 Planteamiento
S.append(("planteamiento", "planteamiento", "Planteamiento del problema", f"""
<div class="g-64 gap-ancho">
<div class="pila centro">
<p class="lead">Los modelos de lenguaje ya producen conocimiento y nadie dice cuándo vale. Resumen literatura, proponen categorías, codifican corpus y redactan informes que circulan como resultados de investigación. Lo que ningún instrumento anterior hacía es producir discurso con la forma de una aserción justificada.</p>
<div class="pregunta">
<p class="q">El problema no es si serán usados, sino en qué condiciones el conocimiento producido por ellos, o con ellos, puede ser epistémicamente validado, y quién responde por lo que así se afirma.</p>
</div>
</div>
<div class="pila centro">
{card("Validez epistémica, no lógica", "No la corrección formal de una inferencia, sino las condiciones en que una afirmación cuenta como conocimiento ante una comunidad.")}
{card("La premisa que disputamos", "Que toda participación epistémica exige comprensión. Ni el telescopio ni el modelo estadístico comprenden, y nadie les niega su parte en el conocimiento.")}
{card("Tareas de interpretación", "Donde no hay una respuesta esperando a ser comprobada: decidir si una lectura es buena es otra lectura.", True)}
</div>
</div>
""", "Validez en sentido epistémico, no el de la lógica. La hipótesis se limita a tareas de interpretación, como sugirió una observación recibida: de ahí vienen los criterios y eso es lo que evalúa el caso."))

# J Justificación
just = [("Teórica", "Ya hay propuestas de diseño hermenéutico para modelos de lenguaje, pero ninguna toma sus criterios de la tradición cualitativa, los ordena por lo que puede juzgarse desde el registro y los pone a prueba en un arnés. La ingeniería del razonamiento sigue avanzando por heurísticas."),
 ("Metodológica", "La investigación cualitativa asistida por LLM se evalúa por acuerdo, y el acuerdo mide consistencia, no validez. Una tipología de criterios permite evaluar procesos en dominios abiertos."),
 ("Académica", "El campo se transformó entre 2024 y 2026. En el espacio iberoamericano no hay trabajos que apliquen a los LLM la pragmática de Austin, las pretensiones de validez de Habermas o la imputabilidad de Ricœur."),
 ("Social", "Los LLM entran a instituciones que certifican conocimiento antes de que haya criterios, y la metáfora de la alucinación exime a quienes los despliegan. Hablar de infortunio devuelve la pregunta a quién reclama esa autoridad."),
 ("Situada", "La hipótesis se contrasta sobre un archivo colombiano saturado de sentido local, religioso y de clase: un caso límite para la validación situada, pensado desde la tradición latinoamericana.")]
li = "".join(f'<li class="tarjeta{" osc" if i == 3 else ""}"><h3>{a}</h3><p>{b}</p></li>\n' for i, (a, b) in enumerate(just))
S.append(("justificacion", "justificacion", "Justificación", f"""
<ul class="g-just">
{li}</ul>
""", "Son las justificaciones del documento, resumidas. La teórica: la articulación entre Ricœur y Austin, mediada por Habermas y Floridi, no tiene precedente en la literatura rastreada, y la imputación ricœuriana, narrativa y ascriptiva, ofrece una alternativa a los marcos construidos sobre Brandom, el testimonio o la autoridad epistémica."))

# P Pregunta
subs = ["¿En qué condiciones puede validarse el conocimiento producido por, o con, un LLM, si esa validación no depende de que el sistema comprenda?",
 "¿Qué clase de acto realiza un agente sin imputación cuando produce algo con la forma de una aserción, y por qué la categoría austiniana de infortunio lo describe mejor que la metáfora de la alucinación?",
 "¿Qué tipos lógicos de criterio de validación pueden extraerse de las metodologías cualitativas, y cuáles de ellos satisfacen las técnicas actuales de razonamiento artificial?",
 "¿Cómo puede contrastarse empíricamente, sobre un archivo situado, que la prefiguración ajena del modelo produce imposición hermenéutica, y qué condiciones debe cumplir una prótesis hermenéutica para redistribuir la imputación?"]
li = "".join(f'<li class="tarjeta sub-q"><span class="nc nq">Q{i}</span><p>{q}</p></li>\n' for i, q in enumerate(subs, 1))
S.append(("pregunta", "justificacion", "Pregunta de investigación", f"""
<p class="resp q-gen"><strong>¿Qué criterios de validación epistémica, extraídos de la tradición metodológica de la investigación cualitativa y fundamentados en la hermenéutica de Paul Ricœur, en diálogo con Austin, Habermas y Floridi, pueden gobernar el razonamiento de un modelo de lenguaje de gran escala (LLM) —un agente que configura discurso con la forma de la aserción fundamentada sin poder ser tenido por autor de lo que configura—, y dónde se sitúa la frontera entre los criterios que un sistema artificial puede satisfacer y los que exigen un sujeto imputable?</strong></p>
<ol class="g2" aria-label="Subpreguntas">
{li}</ol>
""", "La pregunta general y las cuatro subordinadas, una por cada bloque de objetivos. Son las mismas cuatro preguntas con las que se ordenó la bibliografía en la Matriz Q. Una observación recibida pregunta por qué se asume que los LLM razonan: se llama razonamiento a la traza de pasos que el sistema produce, sin afirmar que razone. En la segunda subpregunta se dice acto y no fallo, porque el infortunio es un diagnóstico del acto."))

# 3 Objetivos
objs = [("Reconstruir el paso de la pregunta ontológica a la pregunta por la validación, mostrando por qué la ausencia de comprensión no implica ausencia de valor epistémico.", "Momento 1"),
 ("Caracterizar la condición del modelo de lenguaje como agencia sin imputación mediante la triple mímesis y la imputabilidad ricœurianas.", "Momento 1"),
 ("Caracterizar el acto del modelo como infortunio de autoridad epistémica y de prefiguración, en diálogo con Austin, Habermas y Floridi.", "Momento 1"),
 ("Construir una tipología de criterios de validación por tipo lógico a partir de metodologías cualitativas y contrastarla con las técnicas actuales de razonamiento artificial.", "Momento 2"),
 ("Contrastar empíricamente la tipología y la hipótesis de la exterioridad hermenéutica sobre un corpus visual del narcotráfico colombiano.", "Momento 3"),
 ("Formular el concepto de prótesis hermenéutica y sus condiciones epistémicas, políticas y situadas.", "Momento 4")]
li = "".join(f'<li class="tarjeta"><div class="tope"><span class="nc" aria-hidden="true">{i}</span><span class="rotulo">{m}</span></div><p class="menor">{t}</p></li>\n' for i, (t, m) in enumerate(objs, 1))
S.append(("objetivos", "linea-base", "Objetivos", f"""
{resp("General.", "Determinar qué criterios de validación epistémica, extraídos de la tradición metodológica cualitativa y fundamentados en la hermenéutica de Ricœur en diálogo con Austin, Habermas y Floridi, pueden gobernar el razonamiento de los modelos de lenguaje, delimitando la frontera entre los que un sistema artificial puede satisfacer y los que exigen un sujeto imputable.")}
<ol class="g3" aria-label="Objetivos específicos">
{li}</ol>
""", "Son los objetivos del documento. Cada uno corresponde a un capítulo y los seis se agrupan en cuatro momentos metodológicos. El objetivo 3 decía recategorizar el error; se precisa como caracterizar el acto, porque el infortunio es un diagnóstico del acto y no un nombre para el error. Se objetó que algunos objetivos asumen la conclusión: los tres primeros son reconstructivos y los que pueden fallar son el 4 y el 5."))

# 4 Tres condiciones
conds = [("Comprobar", "Que el resultado sea correcto", "Lo mide la ingeniería con tasas de acierto. Exige un verificador externo."),
 ("Establecer", "Que el proceso esté bien hecho", "Validar una interpretación no es verificarla (Ricœur). La metodología cualitativa lo especifica paso a paso."),
 ("Responder", "Que alguien responda", 'Redimir una pretensión de validez (Habermas); <em class="ext" lang="en">answerability</em> (Floridi); imputabilidad (Ricœur).')]
li = "".join(f'<li class="cond"><div class="tope"><span class="nc" aria-hidden="true">{i}</span><h3>{a}</h3></div><p class="sub">{b}</p><p>{c}</p></li>\n' for i, (a, b, c) in enumerate(conds, 1))
S.append(("tres-condiciones", "linea-base", "La validación epistémica es una sola cosa con tres condiciones", f"""
<ol class="g3 gap-ancho">
{li}</ol>
{obs("Falta precisar si comprobar, establecer y responder son tres sentidos distintos o tres condiciones que deben cumplirse juntas. Si son conjuntas, un LLM nunca validaría nada por sí solo.")}
{resp("Tres sentidos como hecho, tres condiciones como tesis.", "Como hecho son tres sentidos: los usan tres comunidades, y esa es la confusión que diagnosticamos. Como tesis son condiciones de un mismo concepto, ordenadas por dependencia: las dos primeras no se sostienen del todo sin la tercera. La consecuencia se asume: un LLM solo no valida, y por eso la unidad de análisis es el conjunto modelo + investigador. La ingeniería progresa en la primera, en la segunda solo en dominios cerrados, y en la tercera no puede: no falta un módulo, falta alguien.", "grande")}
""", "El documento ya dice que los otros dos sentidos tampoco se sostienen del todo sin el tercero. La respuesta solo lo hace explícito. Un sistema puede acertar el 95 % y ser epistémicamente ingobernable, porque aciertos y errores salen del mismo mecanismo."))

# Arquitectura del prototipo
FH = '<svg class="fh" viewBox="0 0 28 16" aria-hidden="true"><path d="M2 8h22M18 2l7 6-7 6" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FV = '<svg class="fv" viewBox="0 0 16 18" aria-hidden="true"><path d="M8 1v13M3 10l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FVV = '<svg class="fv" viewBox="0 0 16 22" aria-hidden="true"><path d="M8 3v16M3 7l5-5 5 5M3 15l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
mods = "".join(f"<li>{m}</li>" for m in ["Microanálisis", "Codificación abierta", "Codificación axial", "Codificación procesual", "Codificación selectiva", "Integración teórica"])
vive = [("Comprobar", "No vive en ningún componente. En la interpretación no hay respuesta previa contra la cual comparar.", False),
 ("Establecer", "Vive en el registro, juzgado por el auditor. No en lo que el modelo dice de su propio razonamiento.", False),
 ("Responder", "Vive en el investigador, en los dos extremos: fija entradas y teoría, y asume el resultado. No está en ningún registro.", True)]
lv = "".join(f'<li class="tarjeta vive{" osc" if o else ""}"><p><strong>{a}.</strong> {b}</p></li>\n' for a, b, o in vive)
S.append(("arquitectura", "linea-base", "El prototipo como caso de prueba", f"""
<div class="arq">
<section class="zona" aria-labelledby="z-ent">
<h3 id="z-ent">Entradas · las fija el investigador</h3>
<div class="comp"><b>Corpus y catálogo</b>1.830 imágenes con procedencia, derechos y sensibilidad</div>
<div class="comp"><b>Teoría inyectada</b>Teoría Fundamentada y capas de análisis visual; categoría central de partida</div>
</section>
<div class="enlace">{FH}</div>
<div class="arq-col">
<section class="zona" aria-labelledby="z-arn">
<h3 id="z-arn">Arnés · orquesta el análisis paso a paso</h3>
<ul class="mods">{mods}</ul>
<div class="arn-pie"><p class="rotulo">Cada paso es una instrucción con su esquema de respuesta</p><div class="comp plan"><b>Criterios por paso</b></div></div>
</section>
<p class="enlace doble">{FVV}<span class="rotulo">imagen e instrucción · respuesta estructurada</span></p>
<section class="zona zona-min" aria-labelledby="z-mod">
<h3 id="z-mod">Modelo multimodal · servicio externo por API, visión y texto</h3>
</section>
</div>
<div class="enlace">{FH}</div>
<div class="arq-col">
<section class="zona" aria-labelledby="z-reg">
<h3 id="z-reg">Registro · lo que queda escrito</h3>
<div class="comp"><b>Traza de cada paso</b>descripción, códigos, memo e imagen de origen</div>
<div class="comp"><b>Historial y libro de códigos</b>iteraciones, saturación, árbol y matriz comparativa</div>
</section>
<div class="enlace dos">{FV}{FV}</div>
<div class="actores">
<div class="comp plan"><b>Auditor</b>juzga cada paso solo con el registro</div>
<div class="comp osc"><b>Investigador</b>lee, acepta o rechaza, y responde</div>
</div>
</div>
</div>
<ul class="g3" aria-label="Dónde vive cada condición">
{lv}</ul>
<p class="texto menor"><strong>No se asume que el modelo razone:</strong> se llama razonamiento a la traza de pasos. Hoy lo gobierna el acierto del resultado; los criterios de proceso no están en el modelo, están en el arnés. Línea punteada: previsto en la tesis; lo demás ya existe en el prototipo.</p>
""", "Es la arquitectura del prototipo ya construido. El investigador fija las entradas: el corpus catalogado y la teoría que se inyecta en las instrucciones, incluida una categoría central de partida. El arnés orquesta el análisis en pasos; cada paso envía al modelo una imagen o los resultados previos con una instrucción y un esquema que obliga la forma de la respuesta. El modelo es un servicio externo. Todo lo que devuelve queda escrito en el registro: la traza de cada paso con su memo y su imagen de origen, el historial de iteraciones con la saturación, el libro y el árbol de códigos. Lo previsto en la tesis: asignar a cada paso los criterios de la tipología y un auditor que juzgue desde el registro. Se preguntó por qué se asume que los LLM razonan y qué gobierna hoy ese razonamiento: no se asume; se llama razonamiento a la traza, hoy lo gobierna el acierto final, y los criterios de proceso viven en el arnés. El razonamiento escrito del modelo puede no reflejar lo que hizo: por eso se audita la traza que guarda el arnés, y los criterios de registro son necesarios, no suficientes."))

# 6 Matriz Q
cif = [("7 bases", "Crossref, OpenAlex, arXiv, ACL Anthology, PhilPapers, Dialnet y SciELO, de 2019 a 2026"), ("105", "trabajos en la matriz: 94 recibieron veredicto de contraste y 11 aportan marco, caso o apertura"), ("4 Q", "subpreguntas que ordenan los 94 trabajos contrastados"), ("62", "se citan en el documento; 43 quedan en la matriz como respaldo")]
li = "".join(f"<li><b>{a}</b><span>{b}</span></li>\n" for a, b in cif)
jer = ["Núcleo · Ricœur", "Interlocutores · Austin, Habermas, Floridi", "Fuentes del criterio · 7 de la tradición cualitativa", "Campo en discusión · 50 trabajos, por pregunta", "Trasfondo · 10 autores, citados en un punto"]
lj = "".join(f"<li>{j}</li>\n" for j in jer)
S.append(("matriz-q", "linea-base", "El estado del arte se leyó como tarea agéntica con la Matriz Q", f"""
<div class="campo-panel">
<div><ul class="cifras">{li}</ul><p class="campo-verif"><strong>Verificación editorial</strong><br>99 completas · 5 parciales · 1 pendiente</p></div>
<div><a class="campo-grafo" href="mapa.html"><img src="assets/campo.png" width="890" height="557" alt="Detalle del mapa bibliográfico con autores y conceptos conectados."><span>Explorar el mapa del campo <b aria-hidden="true">↗</b></span></a></div>
</div>
<details class="campo-detalle"><summary>Jerarquía de autores y selección bibliográfica</summary>
<div class="g2"><ol class="piramide">{lj}</ol><p>Con asistencia de IA se construyeron la matriz de contraste y la Matriz Q. El autor fijó las preguntas, decidió qué citar y responde por la selección. <a href="jerarquia.html">Ver la jerarquía de autores</a></p></div></details>
""", "Responde a la impresión de que hay mucha bibliografía sin procesar y sin jerarquía. Las 94 filas de contraste tienen veredicto. Los otros 11 trabajos aportan marco, caso o apertura. El procesamiento se hizo con muchos prompts, registrados; el paso siguiente es montarlos como agentes con su arnés. Esto ilustra el reparto, no prueba la hipótesis: la prueba es el caso del corpus. Los puntajes de pertinencia y rigor están pendientes de validación fila por fila."))

# 7 Diálogo base
S.append(("dialogo-base", "propuesta", "El diálogo base de Ricœur con Austin, Habermas y Floridi", f"""
<div class="dialogo">
<svg class="lineas" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><g stroke="currentColor" stroke-width="2"><line x1="50" y1="50" x2="17" y2="25" vector-effect="non-scaling-stroke"/><line x1="50" y1="50" x2="17" y2="75" vector-effect="non-scaling-stroke"/><line x1="50" y1="50" x2="83" y2="50" vector-effect="non-scaling-stroke"/></g></svg>
<div class="nucleo"><h3>Ricœur</h3><p>Validación de las interpretaciones, triple mímesis e imputabilidad.</p></div>
{card("Austin", "El infortunio: un acto puede tener la forma correcta y fallar por quien lo realiza.", cls="a")}
{card("Habermas", "Toda aserción levanta pretensiones de validez que el hablante debe poder redimir ante otros.", cls="h")}
{card("Floridi", "Un agente sin estados mentales: interactivo, autónomo, adaptable. Y la posición de responder por lo afirmado.", cls="f")}
</div>
<p class="caja"><strong>Por qué Austin, y no Searle ni solo Habermas.</strong> El debate es sobre un fallo, y la teoría del fallo de un acto de habla es de Austin: el infortunio. Las condiciones de sinceridad de Searle remiten a estados mentales; Austin, leído con Sbisà, es convencionalista y se aplica a un hablante sin intenciones. De Habermas, que recoge a ambos, tomamos las pretensiones de validez y la comunidad ante la cual se responde.</p>
""", "Jerarquía: Ricœur es el núcleo; de cada interlocutor se toma una pieza y no se desarrolla su sistema. Responde a una observación recibida sobre el equilibrio entre autores. Brandom se nombra sin desarrollarse: entra por el campo, vía Sparrow y Flenady; la tesis necesita la práctica de pedir cuentas, no su semántica inferencial."))

# 8 Categorías
S.append(("categorias", "propuesta", "Marco teórico en seis categorías", f"""
{tabla(["Categoría", "Qué nombra", "Con quién se piensa"], [
 ["Validación epistémica", "Las condiciones en que una afirmación cuenta como conocimiento: comprobar, establecer y responder", "Ricœur, Habermas"],
 ["Agencia sin imputación", "La condición de un agente que configura y actúa con consecuencias reales sin poder ser tenido por autor de lo configurado", "Ricœur, Floridi"],
 ["Infortunio de autoridad epistémica", "El acto con la forma de la aserción fundamentada que nadie puede sostener", "Austin, Habermas"],
 ["Infortunio de prefiguración", "Interpretar el material de una comunidad desde un fondo de precomprensiones ajeno", "Ricœur · prefiguración"],
 ["Criterio de validación", "El enunciado que dice cuándo un paso se hizo bien; se clasifica con la prueba del auditor en registro, relación y posición", "Tradición metodológica cualitativa"],
 ["Prótesis hermenéutica", "El sistema que forman el modelo, el arnés y el investigador, donde este pone los extremos del arco y responde", "Desarrollo del proyecto"]], "Tabla de categorías")}
<p class="fuerte">Las dos primeras dicen qué falta, las dos siguientes qué acto resulta de esa falta, y las dos últimas cómo se gobierna. Cada una se presenta a continuación.</p>
""", "Son las categorías del marco teórico. Cuatro son propias: agencia sin imputación, los dos infortunios y prótesis hermenéutica. La validación epistémica y el criterio de validación se toman de la tradición y se reordenan."))

# 9 Agencia sin imputación
mim = [("Mímesis I", "Prefiguración", "Le es ajena. Su corpus sedimenta precomprensiones de otros sin que pertenezca a ninguna."),
 ("Mímesis II", "Configuración", "La habita con una competencia extraordinaria: ordena, describe, trama."),
 ("Mímesis III", "Refiguración", "Es del lector: lo configurado se cruza con su mundo. Ese lector existe, es el investigador.")]
li = "".join(f"<li><h3><b>{a}</b>{b}</h3><p>{c}</p></li>\n" for a, b, c in mim)
S.append(("agencia-sin-imputacion", "propuesta", "La agencia sin imputación del LLM leído con la triple mímesis", f"""
<div>
<svg class="arco-svg" viewBox="0 0 1000 40" aria-hidden="true"><defs><marker id="punta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs><path d="M166 36 Q500 -22 830 34" fill="none" stroke="currentColor" stroke-width="2.5" marker-end="url(#punta)"/><circle cx="166" cy="36" r="4" fill="currentColor"/><circle cx="500" cy="7.5" r="4" fill="currentColor"/></svg>
<ol class="mimesis">
{li}</ol>
</div>
{obs("La refiguración aparece unas veces como momento del lector y otras como imputación del autor. Si corresponde al lector, que el modelo no la realice no es un defecto, pues ningún autor refigura su propio texto; y sí existe un lector que refigura, que es el investigador.")}
{resp("La refiguración es del lector, y el puente con la imputación es la identidad narrativa.", "Con ella Ricœur cierra <cite>Tiempo y narración III</cite> y abre <cite>Sí mismo como otro</cite>: el sujeto es lector y escritor de su propia vida, e imputable es quien puede recibir de vuelta lo que configuró y reconocerse en ello. El arco es un círculo: lo refigurado vuelve a quien configuró. Al modelo no le vuelve nada. Que quien refigura sea el investigador no es una objeción: es la tesis de la prótesis, el arco solo lo cierra alguien que responde.", "grande")}
""", "El documento ya advierte que la articulación entre <cite>Tiempo y narración</cite> y <cite>Sí mismo como otro</cite> es una lectura propia. La precisión es nombrar el puente: identidad narrativa. Agente en el sentido de Floridi y Sanders: interactivo, autónomo, adaptable, actúa con consecuencias reales."))

# 10 Por qué no puede responder
S.append(("por-que-no-responde", "propuesta", "Por qué el modelo no puede responder", f"""
{obs("La neutralidad ontológica no se sostendría, porque la tesis depende de lo que el modelo es. Tampoco se distingue si el modelo no responde por su diseño actual o porque ninguna máquina podría hacerlo, que son dos tesis distintas.")}
<div class="g-46 gap-ancho">
{card("Dónde somos neutrales y dónde no", "Sobre la semántica, si comprende o no, no tomamos partido: la validación no depende de esa respuesta. Sobre su estatuto en la práctica de dar y pedir razones sí afirmamos algo, y lo argumentamos.")}
{lista([("Permanece", "Mañana se le puede preguntar por lo que dijo hoy. Es la ipseidad de Ricœur: mantenerse en la palabra dada."), ("Tiene algo que perder", "Lo afirmado puede costarle: crédito, sanción, lugar."), ("Una comunidad lo reconoce", "Como alguien a quien se le piden cuentas.")])}
</div>
{resp("Una tesis condicional.", 'Ni "hoy, por ingeniería" ni "nunca, por ser máquina": quien cumpla las tres condiciones sería imputable, y ninguna se cumple añadiendo capacidad. El modelo da razones cuando se le piden, pero cada respuesta es una configuración nueva, no el sostenimiento de la anterior: puede contradecirse sin costo. Como en la persona jurídica, se puede imputar por convención, pero detrás siempre hay quien responde, y eso es lo que falta detrás del modelo.')}
""", "La imputación es ascriptiva: la confiere una comunidad. Por eso es una tesis sobre nuestras prácticas y no sobre el sustrato. Esto prepara la respuesta a la tautología: que el modelo no responde deja de ser un punto de partida y pasa a ser una tesis argumentada."))

# 11 Quién responde
S.append(("quien-responde", "propuesta", "Entonces, quién responde", f"""
{obs('La expresión agencia sin imputación puede leerse como si nadie fuera responsable. Además, <em class="ext" lang="en">accountability</em> suele significar rendir cuentas, que es lo que el proyecto llama <em class="ext" lang="en">responsibility</em>.')}
<div class="g2 gap-ancho">
<div class="pila centro">
{card("Rastreabilidad", "Sus acciones pueden seguirse hasta su fuente. El modelo la tiene.")}
{card("Imputabilidad", "Se le pueden pedir cuentas y asume las consecuencias. El modelo no la tiene.", True)}
</div>
{lista([("El investigador", "Por lo que afirma con el modelo. Es lo que la tesis desarrolla."), ("La institución", "Por adoptarlo y por certificar lo que así se produce."), ("La empresa", "Por diseñar un producto que habla con la forma de la autoridad.")], "h3")}
</div>
<p class="fuerte">La agencia sin imputación describe al agente, no la situación. La imputación no desaparece: se desplaza. Por eso nombrar el fallo como infortunio devuelve la pregunta a quién reclama esa autoridad y con qué título.</p>
""", "El documento usa los términos en inglés al modo de Floridi y Sanders (2004), inverso al uso corriente en gobernanza. Para evitar el equívoco se dicen en español: rastreabilidad e imputabilidad. La responsabilidad de empresas e instituciones se nombra y queda fuera del alcance de la tesis."))

# 12 Infortunio de autoridad
S.append(("infortunio-autoridad", "propuesta", "El infortunio de autoridad epistémica tiene dos dimensiones independientes", f"""
<div class="g2 gap-ancho">
<div>
<table class="inf">
<caption class="vh">Cuadrícula de dos ejes: contenido (verdadero o falso) y acto (afortunado o infortunado)</caption>
<colgroup><col class="c0"><col><col></colgroup>
<thead>
<tr><td></td><th colspan="2" scope="colgroup" class="eje">Contenido</th></tr>
<tr><th scope="col" class="eje eje-y">Acto</th><th scope="col">Verdadero</th><th scope="col">Falso</th></tr>
</thead>
<tbody>
<tr tabindex="0"><th scope="row">Afortunado<small>hay quien lo sostiene</small></th><td><b>Aserción lograda</b>Alguien afirma, acierta y responde.</td><td><b>Error de quien responde</b>Se equivoca, y se le pueden pedir cuentas.</td></tr>
<tr tabindex="0" class="abajo"><th scope="row">Infortunado<small>nadie lo sostiene</small></th><td><b>Acierto del modelo</b>Correcto, pero nadie lo sostiene.</td><td><b>Lo que se llama alucinación</b>El único caso que se nota.</td></tr>
</tbody>
</table>
<p class="rotulo inf-nota">Toda salida del modelo está en la fila de abajo</p>
</div>
<div class="pila centro">
{obs("Si el infortunio es estructural, alcanza también a las respuestas correctas, y entonces no sirve como nombre para el error.")}
{resp("Son dos ejes, como una base.", "Verdad e infortunio son independientes: ninguna coordenada fija la otra. La alucinación nombra un cuadrante y lo proyecta sobre el eje de la verdad. El infortunio nombra la fila entera, y debe cubrir también los aciertos, porque desde dentro no se distinguen: llegan con la misma forma de autoridad. La ingeniería mueve las salidas sobre el eje del contenido. Solo quien asume lo afirmado las mueve sobre el eje del acto: eso hace la prótesis.", "grande")}
</div>
</div>
""", 'La premisa ya está en el documento: una emisión es verdadera o falsa, pero también afortunada o infortunada, y la segunda dimensión no se reduce a la primera. El infortunio es un diagnóstico del acto; lo que se llama alucinación es el infortunio que además resultó falso. Diferencia con Austin, reconocida: en él el infortunio es un accidente de la ocasión; aquí es estructural, porque sus dos ramas presuponen un hablante que responde. Frente al <em class="ext" lang="en">bullshit</em>: no atribuye ninguna actitud al emisor.'))

# 13 Infortunio de prefiguración
S.append(("infortunio-prefiguracion", "propuesta", "El infortunio de prefiguración es interpretar desde un fondo ajeno", f"""
<div class="g2 gap-ancho">
<div class="pila centro">
<p class="lead grande">En la primera mímesis, una acción ya tiene sentido en el mundo en que ocurre. La pregunta es qué se pierde cuando el modelo interpreta la escena desde otro contexto. El modelo no habita ninguna prefiguración y trae sedimentadas otras: cuando interpreta el material de una comunidad lo hace desde un fondo ajeno. El resultado no es un error factual, es una imposición hermenéutica, y puede ser perfectamente consistente.</p>
{obs("No se precisa quién sufre la injusticia; si no hay alguien agraviado, el fenómeno se parece más a un sesgo. Además, una etiqueta genérica no es necesariamente ajena: celebración, por ejemplo, es vaga, pero no extranjera.")}
</div>
<div class="pila centro">
{card("Quién la sufre", "La comunidad cuyo material se interpreta, como conocedora de su propia experiencia. Sus prácticas quedan descritas con categorías que no son suyas, y esa descripción circula como conocimiento sobre ella.")}
{card("Por qué no es un sesgo", "Un sesgo se desvía de un valor correcto y se calibra. Aquí no hay valor correcto por fuera de cómo esa comunidad se entiende.")}
{card("Cómo se mide", "Acogemos la sugerencia: el contraste central compara las categorías del modelo con las de personas que conocen el contexto. Lo genérico deja de ser el indicador.", True)}
</div>
</div>
""", "Ninguna validación del primer sentido detecta este infortunio, porque el código impuesto puede ser consistente. El contraste con lectores locales permite examinar si la categoría deja fuera un sentido reconocible para la comunidad."))

# Hipótesis y regiones ordenadas mediante la prueba del auditor
regiones = [
    ("Registro", "La traza permite auditar el paso.", "Mayor"),
    ("Relación", "El contraste requiere fuentes independientes.", "Intermedia"),
    ("Posición", "La interpretación exige juicio situado.", "Menor"),
]
filas_regiones = "".join(f'<tr><th scope="row">{region}</th><td>{criterio}</td><td>{estabilidad}</td></tr>' for region, criterio, estabilidad in regiones)
S.append(("hipotesis", "ruta", "Del registro al juicio situado", f"""
<div class="hip-editorial">
<div class="hip-origen"><h3>Hipótesis</h3><p>La tradición metodológica cualitativa ofrece criterios para evaluar cómo interpreta un modelo de lenguaje.</p>
<p class="auditora">La prueba del auditor ordena los criterios antes del contraste.</p></div>
<div class="hip-pred"><p class="prediccion">Esperamos mayor estabilidad cuando basta la traza del análisis, y menor estabilidad cuando el juicio exige conocer el contexto.</p>
<table class="regiones"><thead><tr><th scope="col">Región</th><th scope="col">Qué permite juzgarla</th><th scope="col">Estabilidad esperada</th></tr></thead><tbody>{filas_regiones}</tbody></table></div>
</div>
""", "El modelo podrá satisfacer los criterios con mayor estabilidad cuanto más pueda juzgarse su cumplimiento a partir del registro del análisis, y con menor estabilidad cuanto más dependan del juicio situado de alguien capaz de responder por la interpretación. El registro comprende trazabilidad, suficiencia, adecuación de nivel, admisibilidad abductiva y fuerza probatoria. La relación comprende contraste externo y resistencia a la refutación. La posición comprende reflexividad, recepción y exclusión. Las fuentes son Glaser y Strauss, Denzin, Lincoln y Guba, Panofsky, Peirce y Van Evera. La tipología distingue regla de generación, criterio de validez, condición de terminación y condición de imputación."))

# 15 Qué pone en cuestión la hipótesis
S.append(("que-la-pone-en-cuestion", "ruta", "¿Qué pondría en cuestión la hipótesis?", f"""
{obs("La segunda parte de la hipótesis se acerca a una tautología: tal como están definidos los términos, se sabe de antemano que el modelo no cumplirá los criterios de posición. Además, ante un fallo se prevé reclasificar el criterio.")}
<div class="lectura-doble"><figure><img src="assets/corpus-0215.jpg" alt="Varias personas se inclinan sobre bultos abiertos en el suelo." width="976" height="549" loading="lazy"><figcaption>Corpus 0215 · Bonanza marimbera · <a href="https://c.files.bbci.co.uk/17EC0/production/_130148979_gettyimages-96345500-1.jpg">Getty Images / BBC</a>.</figcaption></figure>
<div class="lecturas"><div><h3>Lo que muestra la traza</h3><p>El auditor puede comprobar si el modelo señaló los bultos abiertos y las personas inclinadas sobre ellos al justificar su categoría.</p></div>
<div><h3>Lo que exige el contexto</h3><p>¿Qué permite interpretar la escena como un decomiso? La categoría exige contrastar lo visible con la procedencia de la foto y el contexto histórico.</p></div>
<p class="criterio-contraste">La predicción se debilita si, en una serie de casos, evaluadores independientes encuentran igual estabilidad en ambos extremos.</p></div></div>
<p class="alcance">El experimento evalúa interpretaciones. La imputabilidad requiere un argumento filosófico.</p>
""", 'Así se limpia la tautología. La predicción ya no es que el modelo no cumple lo que por definición no puede cumplir, sino que su estabilidad baja a medida que el criterio depende más del juicio situado, y eso puede salir de otra manera. El orden de los criterios lo fijan terceros con la prueba del auditor, antes del contraste. Se retiran del documento dos frases: "en razón de su tipo", que decidía antes de mirar, y "reclasificar el criterio", que impedía que la hipótesis cayera. Que el modelo no sea imputable se argumenta aparte, con las tres condiciones de la imputación.'))

# 16 Caso de prueba
S.append(("caso-de-prueba", "ruta", "El caso de prueba tiene tres contrastes con expectativa declarada", f"""
<div class="g-37 gap-ancho">
<div class="pila centro">
<p class="dato">1.830</p>
<p>imágenes de la cultura visual del narcotráfico colombiano: prensa, fotografías institucionales, retratos, escenas militares y materiales digitales. La unidad de análisis es la traza que el prototipo registra en cada paso.</p>
</div>
<div class="pila centro">
{lista([("Triangulación", "Entre el modelo y personas que conocen el contexto, y entre familias de modelos. La segunda es evidencia débil: los modelos no son independientes entre sí."), ("Con y sin la teoría inyectada", "Separa lo que aporta el marco de lo que aporta el modelo. Se espera mayor forzamiento de categorías sin el marco."), ("Español frente a inglés", "Queda como exploratorio: el modelo es el mismo y las diferencias pueden deberse a su desempeño en cada idioma.")], "h3")}
<p class="caja"><em>Corroborada si la estabilidad baja a medida que el criterio depende más del juicio situado. En cuestión si, en una serie de casos y ante evaluadores independientes, los criterios más dependientes del contexto se satisfacen con tanta estabilidad como los de registro.</em></p>
</div>
</div>
""", "Los tres contrastes son los del documento; cambia el peso de cada uno, por las observaciones recibidas sobre el idioma y sobre la independencia de los modelos. Faltaban datos básicos: el corpus tiene 1.830 imágenes catalogadas con procedencia, derechos y sensibilidad. El perfil de los codificadores y el cumplimiento de la Ley 1581 se precisan en el diseño."))

# 17 Prótesis
S.append(("protesis", "ruta", "La prótesis hermenéutica es la forma de la respuesta", f"""
{obs("No queda claro quién es prótesis de quién, pues el proyecto dice que el investigador le presta al modelo lo que le falta. También se pregunta qué añade la propuesta a la supervisión humana que ya exigen los marcos regulatorios.")}
<div class="par">
<div class="lado"><h3>Modelo + arnés</h3><p>Prótesis del investigador. Extiende su capacidad de configurar un corpus que no alcanzaría a recorrer.</p></div>
<svg viewBox="0 0 48 22" aria-hidden="true"><path d="M3 11h42M10 4l-7 7 7 7M38 4l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div class="lado b"><h3>Investigador</h3><p>Pone los dos extremos del arco: la precomprensión del contexto y la posición de quien responde.</p></div>
</div>
<div class="g3">
{card("Dirección enderezada", "Lo que el investigador pone no se lo presta al modelo: se lo pone al resultado. La imputación no se redistribuye, se reconcentra en él por diseño.")}
{card("Volver a la imagen", "El investigador vuelve a la imagen y al memo para contrastar la categoría propuesta. Si el marco inicial deja fuera un detalle decisivo, lo revisa y vuelve a leer.")}
{card("Más que supervisión", "La supervisión llega al final y pide que alguien vigile. Aquí el investigador está antes y después, y la tipología dice qué se verifica en cada paso.", True)}
</div>
""", "El documento decía que el lector humano le presta al modelo los dos extremos del arco; la dirección se endereza. El investigador fija la pregunta, revisa el registro y responde por la lectura que finalmente presenta."))

# 18 Atrofia
S.append(("atrofia-del-juicio", "ruta", "La objeción más seria es la atrofia del juicio", f"""
{obs("Si delegar debilita el juicio que la prótesis necesita, la propuesta pierde fundamento. El proyecto toma la atrofia como condición de diseño, pero no explica cómo la evitaría.")}
<div class="g2 gap-ancho">
<p class="fuerte grande">La atrofia viene de delegar el juicio. La tipología dice qué pasos son juicio, los criterios de posición, y esos no se delegan por diseño.</p>
{lista([("Antes de ver", "El investigador codifica una muestra a ciegas, antes de conocer la salida del modelo."), ("Con razones", "Cada categoría del modelo que acepta o rechaza queda justificada por escrito."), ("Contra sí mismo", "Busca el caso negativo: la imagen que la categoría no explica.")])}
</div>
{resp("Una apuesta que se puede comprobar.", "Si la codificación independiente del investigador se va pareciendo a la del modelo con el uso, hay atrofia. La prótesis bien diseñada obliga a ejercer el juicio en lugar de reemplazarlo, y eso se puede medir en el mismo caso de prueba.")}
""", "Vallor (2024): delegar el trabajo de interpretar y juzgar puede hacernos perder la capacidad de hacerlo. Las condiciones salen de la práctica con el prototipo: el lugar exacto donde el acuerdo deja de decir algo y hay que volver a mirar las imágenes. Otro uso de la misma idea: el mapa del campo construido con la Matriz Q sirve para decidir qué leer, no para dejar de leer."))

# Metodología: ciclo de cuatro momentos
FD = '<svg class="fl" viewBox="0 0 48 16" aria-hidden="true"><path d="M2 8h42M37 2l7 6-7 6" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
moms = [("1", "Reconstrucción argumentativa", "Objetivos 1 a 3", "El argumento", "Reconstruir los debates y explicitar sus premisas ocultas; la triple mímesis como diagnóstico", "Las categorías responden a cada objeción registrada", False),
 ("2", "Construcción de la tipología", "Objetivo 4", "El enunciado normativo", "Extraer los enunciados de las metodologías, codificarlos en cuatro tipos y aplicar la prueba del auditor", "La partición en registro, relación y posición es exhaustiva", False),
 ("3", "Caso de prueba", "Objetivo 5", "La traza de razonamiento", "El prototipo sobre el corpus visual, con tres contrastes y expectativa declarada", "La hipótesis se corrobora o queda en cuestión", False),
 ("4", "Diseño conceptual", "Objetivo 6", "El concepto", "Formular la prótesis hermenéutica y examinar sus condiciones de acoplamiento y la objeción de Vallor", "El concepto resuelve quién responde", True)]
pasos = ["categorías", "criterios ordenados", "frontera observada"]
ciclo = ""
for i, (n, h, o, u, op, c, dk) in enumerate(moms):
    ciclo += f'<div class="tarjeta momento m{n}{" osc" if dk else ""}"><div class="tope"><span class="nc" aria-hidden="true">{n}</span><h3>{h}</h3><span class="rotulo">{o}</span></div><p><strong>Unidad.</strong> {u}.</p><p><strong>Operación.</strong> {op}.</p><p><strong>Se cumple cuando.</strong> {c}.</p></div>\n'
    if i < 3: ciclo += f'<p class="paso p{i + 1}"><span class="vh">Entrega al momento siguiente: </span><span>{pasos[i]}</span>{FD}</p>\n'
S.append(("metodologia", "metodologia", "Enfoque hermenéutico de explicar y comprender", f"""
<p class="texto menor"><strong>El enfoque.</strong> La dialéctica entre explicar y comprender (Ricœur) como regla de procedimiento: se explica con operaciones que un tercero puede repetir, y se comprende lo que esa reconstrucción revela sobre la frontera entre configurar y validar.</p>
<div class="ciclo">
{ciclo}</div>
<div class="reglas"><p><strong>Reglas de control.</strong></p>
<ol>
<li>El orden de los criterios lo fijan terceros, antes del contraste.</li>
<li>El caso no generaliza: pone a prueba la hipótesis.</li>
<li>Un criterio solo se importa si puede especificarse sin referencia a los estados de un sujeto.</li>
<li>Producir una interpretación y responder por ella no se confunden.</li>
</ol></div>
""", "Se objetó que, fuera de la postura desde Ricœur, no quedaba claro el enfoque metodológico y que la sección hablaba de pasos. El enfoque es la razón de los pasos: explicar más para comprender mejor. Cada momento entrega algo al siguiente: las categorías pasan a la tipología, los criterios ordenados pasan al caso, la frontera observada pasa al concepto. Además, la filosofía se asume como diseño conceptual (Floridi) y el caso sigue la lógica de replicación de Yin. Ni el análisis conceptual ni el estudio empírico bastan solos: el primero diagnostica la brecha sin decir dónde cae la frontera en una práctica; el segundo mide acuerdo sin decir qué cuenta como validez."))

# Cronograma: una barra por fila
FILAS = [("Estado del arte y artículo base", 1, 4), ("Cap. 1 · Del bloqueo ontológico a la validación", 2, 3), ("Cap. 2 · Configurar sin refigurar", 3, 5), ("Cap. 3 · Infortunios de autoridad epistémica", 5, 7),
 ("Aval ético, corpus y ajuste del prototipo", 5, 7), ("Tipología y Cap. 4 · Criterios sin sujeto", 7, 12), ("Contrastes y Cap. 5 · El andamiaje a prueba", 10, 15), ("Cap. 6 · La prótesis hermenéutica", 15, 16),
 ("Introducción, conclusiones y revisión integral", 16, 17), ("Retroalimentación y entrega final", 17, 18)]
def corte(m): return " corte" if m in (7, 13) else ""
meses = "".join(f'<th scope="col" class="{corte(m).strip()}"><span class="vh">Mes </span>{m}</th>' for m in range(1, 19))
filas = ""
for r, (nombre, ini, fin) in enumerate(FILAS):
    tono = " b-fin" if r == 9 else (" b-osc" if r in (5, 6) else "")
    celdas = "".join(f'<td class="{corte(m).strip()}"></td>' for m in range(1, ini))
    celdas += f'<td colspan="{fin - ini + 1}" class="gbar{tono}{corte(ini)}"><span>{fin - ini + 1} meses<span class="vh">, del mes {ini} al {fin}</span></span></td>'
    celdas += "".join(f'<td class="{corte(m).strip()}"></td>' for m in range(fin + 1, 19))
    filas += f'<tr><th scope="row">{nombre}</th>{celdas}</tr>\n'
hitos = [("Hito 1 · mes 7", "Capítulos 1 a 3 escritos y artículo base sometido"), ("Hito 2 · mes 13", "Tipología, capítulo 4 y contrastes empíricos terminados"), ("Hito 3 · mes 18", "Entrega de la versión final revisada")]
lh = "".join(f'<li class="hito{" fin" if i == 2 else ""}"><strong>{a}.</strong> {b}</li>\n' for i, (a, b) in enumerate(hitos))
S.append(("cronograma", "metodologia", "Cronograma de investigación en dieciocho meses", f"""
<div class="tabla-wrap" role="region" aria-label="Cronograma por capítulo o actividad" tabindex="0">
<table class="gantt">
<colgroup><col class="act"><col span="18"></colgroup>
<thead>
<tr class="sems"><th rowspan="2" scope="col" class="act">Capítulo o actividad</th><th colspan="6" scope="colgroup"><span class="s1">Semestre 1</span></th><th colspan="6" scope="colgroup" class="corte"><span class="s2">Semestre 2</span></th><th colspan="6" scope="colgroup" class="corte"><span class="s3">Semestre 3</span></th></tr>
<tr class="meses">{meses}</tr>
</thead>
<tbody>
{filas}</tbody>
</table>
</div>
<ul class="g3 hitos">
{lh}</ul>
""", "El cronograma del documento, agrupado por capítulo. Acompañan todo el periodo las asesorías de tesis; la optativa doctoral va de los meses 7 a 12 y las ponencias y artículos derivados en los meses 6, 12 y 16. Se objetó que seis capítulos y tres artículos es mucho para dieciocho meses: los tres primeros capítulos parten de un artículo ya redactado, los artículos derivados son capítulos y no trabajo adicional, y el prototipo del caso de prueba ya existe."))

# Cierre: aportes, límite y horizonte
FB = '<svg class="fb" viewBox="0 0 16 18" aria-hidden="true"><path d="M8 1v13M3 10l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
aportes = [("Una tipología de criterios de validación", "Clasifica por tipo lógico lo que la tradición cualitativa exige a una interpretación. El campo mide acuerdo y no tiene este instrumento."),
 ("Una frontera mostrada, no postulada", "Entre lo que puede delegarse en la máquina y lo que exige a alguien que responda, como gradiente de estabilidad sobre un caso."),
 ("El concepto de prótesis hermenéutica", "Con sus dos diagnósticos, el infortunio de autoridad y el de prefiguración, dice cómo trabajan juntos el modelo y el investigador.")]
la = "".join(f'<li class="tarjeta"><div class="tope"><span class="nc" aria-hidden="true">{i}</span><h3>{a}</h3></div><p class="menor">{b}</p></li>\n' for i, (a, b) in enumerate(aportes, 1))
S.append(("cierre", "cierre", "Aportes esperados, límites y horizonte", f"""
<div class="aportes">
<p class="rotulo-f">Tres aportes teórico-metodológicos</p>
<ol class="g3">
{la}</ol>
<div class="flechas tres">{FB}{FB}{FB}</div>
<p class="punteado"><strong>Límite y apertura crítica.</strong> La hipótesis se revisa si, en una serie de casos y ante evaluadores independientes, el modelo satisface los criterios más dependientes del contexto con tanta estabilidad como los de registro. Su alcance es acotado: vale para tareas de interpretación, el caso no generaliza, y la tesis sobre la imputación es condicional, no una afirmación sobre lo que ninguna máquina podrá hacer.</p>
<div class="flechas">{FB}</div>
<p class="resp"><strong>Horizonte final.</strong> Decir en qué condiciones el conocimiento producido con estos sistemas puede ser certificado por una institución, y quién responde por él. La originalidad no está en afirmar que existe una brecha, sino en construir la teoría del criterio que permite gobernarla.</p>
</div>
""", "Ilustración conceptual generada para el cierre. Dos lápices señalan marcas sobre láminas transparentes superpuestas a una huella ocre. Tres aportes, un límite declarado y un horizonte. Agradecer la lectura: las observaciones precisaron las categorías sin cambiar la pregunta, la hipótesis ni la ruta. Gracias."))

ORDEN = [("apertura", ["portada"]),
 ("planteamiento", ["planteamiento", "tres-condiciones"]),
 ("justificacion", ["justificacion", "pregunta", "objetivos", "hipotesis", "que-la-pone-en-cuestion"]),
 ("marco", ["matriz-q", "dialogo-base", "categorias", "agencia-sin-imputacion", "por-que-no-responde", "quien-responde", "infortunio-autoridad", "infortunio-prefiguracion", "protesis", "atrofia-del-juicio"]),
 ("metodologia", ["metodologia", "arquitectura", "caso-de-prueba", "cronograma"]),
 ("cierre", ["cierre"])]
porid = {s[0]: s for s in S}
assert len(porid) == len(S)
S = [(i, b) + porid[i][2:] for b, ids in ORDEN for i in ids]
N = len(S)
assert N == 23 and N == len(porid), N
assert [item[0] for item in S] == SLIDE_IDS
S = [(sid, blo, DIAGRAMS[sid].title if sid in DIAGRAMS else title, body, note)
     for sid, blo, title, body, note in S]

secs = ""
for i, (sid, blo, tit, cuerpo, nota) in enumerate(S, 1):
    osc = sid == "portada"
    cls = "slide" + (" oscura" if osc else "")
    if sid == "portada":
        cab = f'<div class="cab"><p class="bloque">X Coloquio de Posgrados</p><h1 id="t{i:02d}">Criterios de validación epistémica <em>de las agencias para el razonamiento artificial desde la hermenéutica de Ricœur</em></h1></div>'
    else:
        cab = f'<div class="cab"><p class="bloque">{BLOQUES[blo]}</p><h2 id="t{i:02d}">{tit}</h2></div>'
    oculto = "" if i == N else ' aria-hidden="true"'
    ini = cuerpo.find("<!--OBS:")
    if ini >= 0:
        fin = cuerpo.index("-->", ini)
        observacion = cuerpo[ini + 8:fin]
        cuerpo = cuerpo[:ini] + cuerpo[fin + 3:]
        notas = f"<p><strong>Observación recibida.</strong> {observacion}</p><p><strong>Respuesta.</strong> {nota}</p>"
    else:
        notas = f"<p>{nota}</p>"
    assert "<!--OBS:" not in cuerpo
    if sid in DIAGRAMS:
        detalle = cuerpo
        notas = '<div class="vx-desarrollo">' + detalle + '</div>' + notas
        cuerpo = web_diagram(DIAGRAMS[sid])

    secs += f"""
<section class="{cls}" id="{sid}" data-bloque="{blo}" aria-labelledby="t{i:02d}">
<div class="lienzo">
{cab}
<div class="cuerpo">{cuerpo}</div>
<div class="pie">
<details class="amp"><summary>Ampliación</summary>{notas}</details>
<p class="firma"{oculto}>{FIRMA}</p>
<p class="num"><span class="vh">Sección </span>{i} / {N}</p>
</div>
</div>
</section>
"""

ind = ""
ult = None
for i, (sid, blo, tit, _, _) in enumerate(S, 1):
    if blo != ult:
        if ult is not None: ind += "</ol>\n"
        ind += f'<p class="ind-b">{BLOQUES[blo]}</p>\n<ol>\n'
        ult = blo
    t = "Portada" if sid == "portada" else tit
    ind += f'<li><a href="#{sid}"><span>{i}</span>{t}</a></li>\n'
ind += "</ol>"

primero = {}
for sid, blo, *_ in S: primero.setdefault(blo, sid)
nav_b = "".join(f'<a href="#{primero[b]}" data-bloque="{b}">{BLOQUES[b]}</a>' for b in ("planteamiento", "justificacion", "marco", "metodologia", "cierre"))

doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Criterios de validación epistémica de las agencias para el razonamiento artificial desde la hermenéutica de Ricœur</title>
<meta name="description" content="Presentación del proyecto de tesis doctoral de Carlos Isaac Zainea Maya en el X Coloquio de Posgrados, 5 de diciembre de 2026.">
<meta name="author" content="Carlos Isaac Zainea Maya">
<meta name="theme-color" content="#416174">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=PT+Sans:ital,wght@0,400;0,700;1,400;1,700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/estilos.css">
<script>document.documentElement.className += " js";</script>
</head>
<body>
<a class="salto" href="#presentacion">Saltar a la presentación</a>
<header class="barra">
<nav class="sitio" aria-label="Sitio"><a href="index.html" aria-current="page">Presentación</a><a href="mapa.html">Mapa del campo</a><a href="jerarquia.html">Jerarquía de autores</a></nav>
<nav class="bloques" aria-label="Bloques de la presentación">{nav_b}</nav>
<div class="util">
<details class="indice" id="indice"><summary>Índice</summary>
<div class="panel">
{ind}
</div>
</details>
<p class="contador"><span class="vh">Sección </span><span id="cont-n">1</span> / {N}</p>
</div>
<div class="progreso" id="progreso" role="progressbar" aria-label="Avance de la presentación" aria-valuemin="1" aria-valuemax="{N}" aria-valuenow="1"><span id="progreso-barra"></span></div>
</header>
<main id="presentacion">
{secs}
</main>
<script src="assets/presentacion.js"></script>
</body>
</html>
"""
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(doc)
print("escrito", len(doc))

const pptxgen = require("pptxgenjs");
// Ruta a apply_theme.js de la herramienta de presentaciones; se pasa por variable de entorno.
const { applyTheme } = require(process.env.APPLY_THEME_JS);

const path = require("path");
const assets = path.join(__dirname, "../docs/assets");
const THEME = {
  name: "Coloquio · Archivo y arquitectura",
  headFontFace: "Helvetica Neue", bodyFontFace: "PT Sans",
  colors: { dk1: "233848", lt1: "FCFBF8", dk2: "416174", lt2: "E8EEF0",
    accent1: "416174", accent2: "547080", accent3: "B8C8CE", accent4: "DFE8EA", accent5: "304958", accent6: "4C606B",
    hlink: "416174", folHlink: "547080" },
};
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Carlos Isaac Zainea Maya"; pres.title = "Coloquio doctoral, versión de 20 minutos";
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "cover", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 2.0, fontSize: 36, bold: true, color: C.background1, valign: "bottom", margin: 0 } } },
            { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.35, w: 11.7, h: 1.6, fontSize: 18, color: C.accent4, valign: "top", margin: 0 } } }] });
pres.defineSlideMaster({ title: "content", background: { color: C.background1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.7, y: 0.38, w: 12.0, h: 0.91, fontSize: 26, bold: false, align: "left", color: C.text2, valign: "middle", margin: 0 } } },
            { text: { text: "Carlos Isaac Zainea Maya · X Coloquio de Posgrados · 5 de diciembre de 2026", options: { x: 0.7, y: 7.0, w: 10, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } }],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent3 } });
pres.defineSlideMaster({ title: "divider", background: { color: C.text2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.6, fontSize: 40, bold: true, color: C.background1, valign: "middle", margin: 0 } } },
            { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.3, w: 11.7, h: 1.8, fontSize: 18, color: C.accent4, margin: 0 } } }] });

const T = () => ({ placeholder: "title", align: "left", fontFace: "Helvetica Neue", bold: false, fontSize: 26, margin: 0 });
function label(slide, text, x, y, w, h, size, opts = {}) {
  slide.addText(text, { x, y, w, h, fontFace: "PT Sans", fontSize: size, color: C.text1, margin: 0, valign: "mid", breakLine: false, ...opts });
}
function rule(slide, x, y, w, color = "96A9B0") {
  slide.addShape(pres.ShapeType.line, { x, y, w, h: 0, line: { color, width: 0.9 } });
}
const HILO = ["¿Cuál es el problema?", "¿Qué significa validar?", "¿Qué esperamos encontrar?", "¿Qué dice el campo?", "¿Con qué categorías?",
  "¿Qué le falta al modelo?", "¿Qué acto resulta?", "¿Cómo se gobierna?", "¿Cómo se pone a prueba?", "¿Con qué instrumento?", "¿Cómo se escribe y en cuánto tiempo?", "¿Qué queda?"];
let hiloN = 0;
function contentSlide(section) {
  const slide = pres.addSlide({ masterName: "content", sectionTitle: section });
  const pregunta = HILO[hiloN++] || "";
  if (pregunta) slide.addText(pregunta, { x: 7.6, y: .08, w: 5.0, h: .30, fontFace: "PT Sans", fontSize: 12, italic: true, bold: true, color: "A78450", align: "right", margin: 0, valign: "mid" });
  const short = section.startsWith("Justificación,") ? "Pregunta e hipótesis" : section;
  label(slide, short.toLocaleUpperCase("es"), .72, .10, 11.3, .25, 9.5, { bold: true, charSpacing: 1.5, color: C.accent6 });
  rule(slide, .72, 1.28, 11.87, "C9D4D7");
  rule(slide, .72, 1.28, .86, "A78450");
  return slide;
}
function imagePanel(slide, file, x, y, w, h, altText) {
  slide.addImage({ path: file, sizing: { type: "crop", w, h }, x, y, w, h, altText });
}
function card(slide, x, y, w, h, head, body, opts = {}) {
  slide.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: opts.dark ? C.text2 : C.background2 }, line: { color: opts.dark ? C.text2 : C.background2 }, rectRadius: 0.12, objectName: "card " + head });
  slide.addText(head, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: 0.45, fontSize: opts.hs || 16, bold: true, color: opts.dark ? C.background1 : C.text2, margin: 0, isTextBox: true, objectName: "card head " + head });
  slide.addText(body, { x: x + 0.25, y: y + 0.65, w: w - 0.5, h: h - 0.8, fontSize: opts.fs || 13.5, color: opts.dark ? C.accent4 : C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "card body " + head });
}
function num(slide, x, y, n, size = 0.55) {
  slide.addShape(pres.ShapeType.ellipse, { x, y, w: size, h: size, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: "num " + n });
  slide.addText(String(n), { x, y, w: size, h: size, fontSize: size > 0.5 ? 18 : 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "num text " + n });
}
function obs(slide, x, y, w, h, texto) {
  slide.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: C.background1 }, line: { color: C.accent1, width: 1.25, dashType: "dash" }, rectRadius: 0.1, objectName: "obs box" });
  slide.addText([{ text: "Observación del lector. ", options: { bold: true, color: C.text2 } }, { text: texto, options: { italic: true, color: C.text1 } }],
    { x: x + 0.2, y, w: w - 0.4, h, fontSize: 12.5, margin: 0, valign: "middle", isTextBox: true, objectName: "obs text" });
}
function resp(slide, x, y, w, h, head, texto, fs) {
  slide.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: C.text2 }, line: { color: C.text2 }, rectRadius: 0.1, objectName: "resp box " + head });
  slide.addText([{ text: head + " ", options: { bold: true, color: C.background1 } }, { text: texto, options: { color: C.accent4 } }],
    { x: x + 0.25, y, w: w - 0.5, h, fontSize: fs || 13, margin: 0, valign: "middle", isTextBox: true, objectName: "resp text " + head });
}
const hdr = (t) => ({ text: t, options: { bold: true, color: "FCFBF8", fill: { color: "416174" } } });
const TB = { color: C.text1, border: { type: "solid", color: "DFE8EA", pt: 0.75 }, fill: { color: "FCFBF8" }, valign: "middle", margin: 0.07 };
let s;

pres.addSection({ title: "Apertura" });
// 1 Portada
s = pres.addSlide({ masterName: "cover", sectionTitle: "Apertura" });
s.addImage({path:path.join(assets,"fondo-validacion.jpg"),x:0,y:0,w:13.333,h:7.5,altText:"Líneas regulares atraviesan dos planos transparentes y se convierten en una huella dactilar ocre."});
s.addShape(pres.ShapeType.rect,{x:0,y:5.6,w:7.05,h:1.90,line:{transparency:100},fill:{color:"142D3B",transparency:15}});
label(s, "X COLOQUIO DE POSGRADOS", 0.73, 0.53, 6.6, 0.28, 11, { color: "E4D0AD", bold: true, charSpacing: 2 });
rule(s, 0.73, 1.06, 6.05, "8EA1AA");
rule(s, 0.73, 1.06, 1.16, "CFBA97");
label(s, "Criterios de validación epistémica", 0.7, 1.36, 6.53, 1.82, 39, { fontFace: "Helvetica Neue", color: "FCFBF8", valign: "bottom" });
label(s, "de las agencias para el razonamiento\nartificial desde la hermenéutica de Ricœur", 0.75, 3.36, 6.3, 1.48, 21, { fontFace: "Helvetica Neue", italic: true, color: "E4D0AD", valign: "top" });
label(s, "¿Cuándo vale como conocimiento lo que producimos con un modelo de lenguaje y quién puede responder por ello?", 0.75, 4.53, 6.42, .90, 15.5, { color: "FCFBF8", valign: "middle" });
label(s, "De la configuración a la imputación", 7.69, .64, 5.15, .62, 22, { fontFace: "Helvetica Neue", color: "FCFBF8" });
s.addShape(pres.ShapeType.line, { x: 7.85, y: 1.67, w: 0, h: 2.54, line: { color: "B89D72", width: 1.6 } });
const argumento = [["Configurar", "El modelo formula una interpretación y ofrece razones."], ["Validar", "¿Qué criterios permiten juzgar si esas razones sostienen la interpretación?"], ["Responder", "¿Quién puede sostener, revisar o retirar lo afirmado ante otros?"]];
argumento.forEach(([nombre, detalle], i) => {
  const y = 1.42 + 1.27 * i;
  s.addShape(pres.ShapeType.ellipse, { x: 7.76, y: y + .16, w: .18, h: .18, fill: { color: "E4D0AD" }, line: { color: "E4D0AD" } });
  label(s, nombre, 8.13, y, 4.47, .45, 21, { color: "FCFBF8", bold: true });
  label(s, detalle, 8.14, y + .50, 4.44, .78, 14, { color: "E0E9EB", valign: "top" });
});
rule(s, 0.73, 5.58, 6.05);
label(s, "Carlos Isaac Zainea Maya", 0.74, 5.78, 6.25, 0.43, 20, { color: "FCFBF8", bold: true });
label(s, "Proyecto de tesis doctoral · Director: Juan Carlos Moreno Ortiz\nDoctorado en Filosofía · Universidad Santo Tomás\n5 de diciembre de 2026", 0.74, 6.27, 6.56, 0.87, 12.5, { color: "DFE8EA" });
s.addNotes("Ilustración conceptual generada para la portada. Líneas regulares atraviesan dos planos transparentes y se convierten en una huella dactilar ocre. Abrir con el problema de la tesis: un modelo puede producir discurso con la forma de una aserción justificada. Distinguir la configuración de ese discurso, la validación de sus razones y la imputación de la afirmación. Introducir la tradición metodológica cualitativa como fuente de criterios.");

// Versión de 20 minutos: once diapositivas de contenido. Aquí solo van el título y las notas;
// la capa proyectada la dibuja esquemas_20min.py con el motor de esquemas.py.
function diapositiva(seccion, titulo, notas) {
  const slide = contentSlide(seccion);
  slide.addText(titulo, T());
  slide.addNotes(notas.trim());
  return slide;
}

pres.addSection({ title: "Planteamiento" });
// 2 Problema, pregunta y objetivos
diapositiva("Planteamiento", "El problema y la pregunta", `
El problema. Los modelos de lenguaje ya producen conocimiento y nadie dice cuándo vale. Resumen literatura, proponen categorías, codifican corpus y redactan informes. Lo nuevo es que producen discurso con la forma de una aserción justificada. El problema no es si serán usados. Es en qué condiciones lo producido con ellos puede validarse y quién responde por ello.

Validez en sentido epistémico, no lógico: las condiciones en que una afirmación cuenta como conocimiento ante una comunidad. Se disputa una premisa: que toda participación epistémica exige comprensión. Ni el telescopio ni el modelo estadístico comprenden, y nadie les niega su parte en el conocimiento. El alcance son las tareas de interpretación: de ahí vienen los criterios y eso evalúa el caso.

La pregunta completa. Qué criterios, extraídos de la tradición cualitativa y fundamentados en Ricœur, en diálogo con Austin, Habermas y Floridi, pueden gobernar el razonamiento de un modelo de lenguaje. Y dónde está la frontera entre los que un sistema puede satisfacer y los que exigen un sujeto imputable. Se llama razonamiento a la traza de pasos que el sistema produce, sin afirmar que razone.

Los objetivos. Reconstruir: el paso de la pregunta ontológica a la validación (1), la agencia sin imputación (2) y el acto del modelo como infortunio (3). Construir la tipología de criterios (4) y contrastarla sobre el corpus visual (5). Formular la prótesis hermenéutica (6). Los tres primeros son reconstructivos. Los que pueden fallar son el 4 y el 5.

Justificación, si se pregunta. Ya hay propuestas de diseño hermenéutico, pero ninguna toma sus criterios de la tradición cualitativa, los ordena por lo que puede juzgarse desde el registro y los pone a prueba en un arnés. La investigación cualitativa asistida se evalúa por acuerdo, y el acuerdo mide consistencia, no validez. Los modelos entran a instituciones que certifican conocimiento antes de que haya criterios. El contraste se hace sobre un archivo colombiano saturado de sentido local.
`);

// 3 Tres condiciones
diapositiva("Planteamiento", "Validar es una sola cosa con tres condiciones", `
Comprobar que el resultado sea correcto. Lo mide la ingeniería con tasas de acierto y exige un verificador externo.

Establecer que el proceso esté bien hecho. Validar una interpretación no es verificarla (Ricœur). La metodología cualitativa lo especifica paso a paso.

Responder por lo afirmado. Redimir una pretensión de validez (Habermas), answerability (Floridi), imputabilidad (Ricœur).

Como hecho son tres sentidos: los usan tres comunidades, y esa es la confusión que se diagnostica. Como tesis son condiciones de un mismo concepto, ordenadas por dependencia. Las dos primeras no se sostienen del todo sin la tercera.

La consecuencia se asume. Un modelo solo no valida. Por eso la unidad de análisis es el conjunto de modelo e investigador. La ingeniería progresa en la primera condición. En la segunda, solo en dominios cerrados. En la tercera no puede: no falta un módulo, falta alguien.

Un sistema puede acertar el 95 % y ser epistémicamente ingobernable, porque aciertos y errores salen del mismo mecanismo.
`);

pres.addSection({ title: "Hipótesis" });
// 4 Hipótesis y lo que la pondría en cuestión
diapositiva("Hipótesis", "La hipótesis y lo que la pondría en cuestión", `
Una sola hipótesis en dos partes. Primera: la tradición metodológica cualitativa ofrece criterios para evaluar el razonamiento del modelo en tareas de interpretación. Segunda: el modelo los cumple con más estabilidad cuanto más puede juzgarse su cumplimiento desde el registro del análisis, y con menos cuanto más dependen del juicio situado de alguien capaz de responder.

El orden es una predicción. Lo fijan terceros con la prueba del auditor, antes del contraste.

Registro: trazabilidad, suficiencia, adecuación de nivel, admisibilidad abductiva y fuerza probatoria. Relación: contraste externo y resistencia a la refutación. Posición: reflexividad, recepción y exclusión. Las fuentes son Glaser y Strauss, Denzin, Lincoln y Guba, Panofsky, Peirce y Van Evera.

Un ejemplo del corpus. Una fotografía de prensa muestra a varias personas inclinadas sobre bultos abiertos. El auditor puede comprobar en la traza si el modelo señaló los bultos y las personas al justificar su categoría. Interpretar la escena como un decomiso exige la procedencia de la foto y el contexto histórico.

Qué la pondría en cuestión. La predicción se debilita si, en una serie de casos, evaluadores independientes encuentran igual estabilidad en los dos extremos. Se objetó que la segunda parte se acercaba a una tautología. La predicción ya no es que el modelo incumple lo que por definición no puede cumplir. Es que su estabilidad baja a medida que el criterio depende más del juicio situado, y eso puede salir de otra manera.

Producir una interpretación que resista el examen y responder por ella son capacidades distintas. La primera admite contraste empírico. La segunda exige un argumento sobre la imputabilidad. El experimento no decide por sí solo quién responde.
`);

pres.addSection({ title: "Marco teórico" });
// 5 Matriz Q, jerarquía y diálogo base
diapositiva("Marco teórico", "Cómo se leyó el campo y con quién dialoga la tesis", `
La Matriz Q. 105 trabajos en la matriz. 94 recibieron un veredicto de contraste; otros 11 aportan marco, caso o apertura. 62 están citados en la versión 1. Se consultaron siete bases: Crossref, OpenAlex, arXiv, ACL Anthology, PhilPapers, Dialnet y SciELO. Las cuatro subpreguntas ordenan la bibliografía.

Fue una tarea agéntica. El modelo verifica y arma la matriz. El autor fija las preguntas, decide qué citar y responde por la selección. Es la misma metodología que la tesis propone: la IA como prótesis. Esto ilustra el reparto, no prueba la hipótesis. La prueba es el caso del corpus. Los puntajes de pertinencia y rigor están pendientes de validación fila por fila.

La jerarquía dice cuánto se lee a cada autor. Núcleo: Ricœur, con la validación de las interpretaciones, la triple mímesis y la imputabilidad. Interlocutores, una pieza de cada uno. De Austin, el infortunio: un acto puede tener forma de aserción y fallar por la posición de quien lo realiza. De Habermas, las pretensiones de validez y la comunidad ante la cual se responde. De Floridi, el agente sin estados mentales. Apoyos de conceptos propios: Ihde para la prótesis y Fricker para el infortunio de prefiguración. Después, siete fuentes del criterio, cincuenta trabajos del campo y diez autores de trasfondo.

Por qué Austin y no Searle. El debate es sobre un fallo, y la teoría del fallo de un acto de habla es de Austin. Las condiciones de sinceridad de Searle remiten a estados mentales. Austin, leído con Sbisà, es convencionalista y se aplica a un hablante sin intenciones. Brandom se nombra sin desarrollarse.

El mapa del campo está en izainea.github.io/agencia-sin-imputacion/mapa.html.
`);

// 6 Categorías
diapositiva("Marco teórico", "El marco teórico en seis categorías", `
Seis categorías en tres pares. Las dos primeras dicen qué falta. Las dos siguientes, qué acto resulta de esa falta. Las dos últimas, cómo se gobierna.

Validación epistémica: las condiciones en que una afirmación cuenta como conocimiento. Comprobar, establecer y responder. Se piensa con Ricœur y Habermas.

Agencia sin imputación: un agente que configura y actúa con consecuencias reales sin poder ser tenido por autor de lo configurado. Con Ricœur y Floridi.

Infortunio de autoridad epistémica: el acto con la forma de la aserción fundamentada que nadie puede sostener. Con Austin y Habermas.

Infortunio de prefiguración: interpretar el material de una comunidad desde un fondo de precomprensiones ajeno.

Criterio de validación: el enunciado que dice cuándo un paso se hizo bien. Se clasifica con la prueba del auditor en registro, relación y posición. Viene de la tradición metodológica cualitativa.

Prótesis hermenéutica: el sistema que forman el modelo, el arnés y el investigador, donde este pone los extremos del arco y responde.

Cuatro categorías son propias: la agencia sin imputación, los dos infortunios y la prótesis. La validación epistémica y el criterio de validación se toman de la tradición y se reordenan.
`);

// 7 Agencia sin imputación y quién responde
diapositiva("Marco teórico", "Agencia sin imputación y quién responde", `
El modelo leído con la triple mímesis. La prefiguración le es ajena: su corpus sedimenta precomprensiones de otros sin pertenecer a ninguna. La configuración la habita con una competencia extraordinaria: ordena, describe, trama. La refiguración es del lector, y ese lector existe: es el investigador.

El puente con la imputación es la identidad narrativa. Con ella Ricœur cierra Tiempo y narración III y abre Sí mismo como otro. Imputable es quien puede recibir de vuelta lo que configuró y reconocerse en ello. El arco es un círculo. Al modelo no le vuelve nada. Esta articulación es una lectura propia, y así se declara.

Por qué el modelo no responde. Sobre la semántica, si comprende o no, no se toma partido. Sobre su lugar en la práctica de dar y pedir razones sí se afirma algo. Responder exige tres cosas. Permanecer: mañana se le puede preguntar por lo que dijo hoy. Tener algo que perder: crédito, sanción, lugar. Ser reconocido por una comunidad como alguien a quien se le piden cuentas.

Es una tesis condicional. Ni "hoy, por ingeniería" ni "nunca, por ser máquina". Quien cumpla las tres condiciones sería imputable, y ninguna se cumple añadiendo capacidad. El modelo da razones cuando se le piden, pero cada respuesta es una configuración nueva: puede contradecirse sin costo. La imputación es ascriptiva: la confiere una comunidad.

Quién responde entonces. El modelo tiene rastreabilidad: sus acciones pueden seguirse hasta su fuente. No tiene imputabilidad. La imputación no desaparece, se desplaza. Al investigador, por lo que afirma con el modelo: es lo que la tesis desarrolla. A la institución, por adoptarlo y certificar lo que así se produce. A la empresa, por diseñar un producto que habla con la forma de la autoridad. La responsabilidad de empresas e instituciones se nombra y queda fuera del alcance de la tesis.
`);

// 8 Los dos infortunios
diapositiva("Marco teórico", "Los dos infortunios", `
Infortunio de autoridad epistémica. Dos ejes independientes, como una base. El contenido es verdadero o falso. El acto es afortunado si hay quien lo sostiene, e infortunado si nadie lo sostiene. Ninguna coordenada fija la otra.

Cuatro casos. Aserción lograda: alguien afirma, acierta y responde. Error de quien responde: se equivoca y se le pueden pedir cuentas. Acierto del modelo: correcto, pero nadie lo sostiene. Lo que se llama alucinación: el único caso que se nota.

Toda salida del modelo está en la fila de abajo. La alucinación nombra un cuadrante. El infortunio nombra la fila entera y cubre también los aciertos, porque llegan con la misma forma de autoridad. La ingeniería mueve las salidas sobre el eje del contenido. Solo quien asume lo afirmado las mueve sobre el eje del acto: eso hace la prótesis.

Diferencia con Austin, reconocida. En él el infortunio es un accidente de la ocasión. Aquí es estructural. Frente al bullshit: no atribuye ninguna actitud al emisor.

Infortunio de prefiguración. El modelo no habita ninguna prefiguración y trae sedimentadas otras. Cuando interpreta el material de una comunidad lo hace desde un fondo ajeno. El resultado no es un error factual. Es una imposición hermenéutica, y puede ser perfectamente consistente.

La agraviada es esa comunidad, como conocedora de su propia experiencia. Sus prácticas quedan descritas con categorías que no son suyas. No es un sesgo: un sesgo se desvía de un valor correcto y se calibra. Aquí no hay valor correcto por fuera de cómo esa comunidad se entiende. Se mide comparando las categorías del modelo con las de personas que conocen el contexto. Ninguna comprobación del resultado lo detecta.
`);

// 9 Prótesis y atrofia
diapositiva("Marco teórico", "La prótesis hermenéutica y el cuidado del juicio", `
La prótesis. El modelo con su arnés es prótesis del investigador: extiende su capacidad de configurar un corpus que no alcanzaría a recorrer. El investigador pone los dos extremos del arco: la precomprensión del contexto y la posición de quien responde. No se los presta al modelo: se los pone al resultado. La imputación se reconcentra en él por diseño.

Leer en vez de creer. El investigador vuelve a la imagen y al memo para contrastar la categoría propuesta. Si el marco inicial deja fuera un detalle decisivo, lo revisa y vuelve a leer.

Es más que supervisión. La supervisión llega al final y pide que alguien vigile. Aquí el investigador está antes y después, y la tipología dice qué se verifica en cada paso.

La objeción más seria es la atrofia del juicio (Vallor, 2024): delegar el trabajo de interpretar y juzgar puede hacernos perder la capacidad de hacerlo. La tipología dice qué pasos son juicio, los criterios de posición, y esos no se delegan por diseño.

Tres condiciones. Codificar una muestra a ciegas, antes de ver la salida del modelo. Justificar por escrito cada aceptación o rechazo. Buscar el caso negativo: la imagen que la categoría no explica.

Es una apuesta que se puede comprobar. Si la codificación independiente del investigador se va pareciendo a la del modelo con el uso, hay atrofia. Se mide en el mismo caso de prueba.
`);

pres.addSection({ title: "Metodología" });
// 10 Enfoque y caso de prueba
diapositiva("Metodología", "El enfoque y el caso de prueba", `
El enfoque es la dialéctica entre explicar y comprender (Ricœur), como regla de procedimiento. Se explica con operaciones que un tercero puede repetir. Se comprende lo que esa reconstrucción revela sobre la frontera entre configurar y validar.

Cuatro momentos. Reconstrucción argumentativa (objetivos 1 a 3). Construcción de la tipología (objetivo 4). Caso de prueba (objetivo 5). Diseño conceptual (objetivo 6). Cada momento entrega algo al siguiente: las categorías pasan a la tipología, los criterios ordenados pasan al caso y la frontera observada pasa al concepto.

Reglas de control. El orden de los criterios lo fijan terceros, antes del contraste. El caso no generaliza: pone a prueba la hipótesis. Un criterio solo se importa si puede especificarse sin referencia a los estados de un sujeto. Producir una interpretación y responder por ella no se confunden.

El caso. El corpus tiene 1.830 imágenes de la cultura visual del narcotráfico colombiano: prensa, fotografías institucionales, retratos, escenas militares y materiales digitales. Están catalogadas con procedencia, derechos y sensibilidad. La unidad de análisis es la traza de cada paso.

Tres contrastes. Primero, el modelo frente a personas que conocen el contexto. La comparación entre familias de modelos es evidencia débil: los modelos no son independientes entre sí. Segundo, con y sin la teoría inyectada: separa lo que aporta el marco de lo que aporta el modelo. Se espera mayor forzamiento de categorías sin el marco. Tercero, español frente a inglés. Queda como exploratorio: el modelo es el mismo y las diferencias pueden deberse a su desempeño en cada idioma.

La hipótesis se corrobora si la estabilidad baja a medida que el criterio depende más del juicio situado.
`);

// 11 Arquitectura del prototipo
diapositiva("Metodología", "La arquitectura del prototipo", `
El prototipo ya existe. El investigador fija las entradas: el corpus catalogado y la teoría que se inyecta en las instrucciones. El arnés orquesta el análisis en seis pasos, del microanálisis a la integración teórica. Cada paso es una instrucción con su esquema de respuesta. El modelo es un servicio externo. Todo lo que devuelve queda en el registro: la traza de cada paso, el historial y el libro de códigos. Lo previsto en la tesis, en línea punteada: asignar criterios a cada paso y un auditor que juzgue solo con el registro.

Dónde vive cada condición. Comprobar no vive en ningún componente: en la interpretación no hay respuesta previa contra la cual comparar. Establecer vive en el registro, juzgado por el auditor, no en lo que el modelo dice de su propio razonamiento. Responder vive en el investigador, en los dos extremos. No se asume que el modelo razone: se llama razonamiento a la traza de pasos.
`);

// 12 Cronograma y capítulos
diapositiva("Metodología", "El cronograma y los seis capítulos", `
El cronograma. Dieciocho meses en tres semestres. Hito 1, mes 7: capítulos 1 a 3 escritos y artículo base sometido. Hito 2, mes 13: tipología, capítulo 4 y contrastes empíricos terminados. Hito 3, mes 18: entrega de la versión final revisada.

Se objetó que es mucho para dieciocho meses. Los tres primeros capítulos parten de un artículo ya redactado. Los artículos derivados son capítulos y no trabajo adicional. El prototipo del caso de prueba ya existe.

La tesis se organiza en una introducción, seis capítulos, uno por objetivo específico, y unas conclusiones. Es una cadena: cada capítulo resuelve una tensión que es condición del siguiente. Capítulo 1, del bloqueo ontológico a la pregunta por la validación. Capítulo 2, configurar sin refigurar. Capítulo 3, infortunios de autoridad epistémica. Capítulo 4, criterios sin sujeto. Capítulo 5, el andamiaje a prueba. Capítulo 6, la prótesis hermenéutica.
`);

pres.addSection({ title: "Cierre" });
// 19 Cierre
s = contentSlide("Cierre");
imagePanel(s,path.join(assets,"fondo-cierre.jpg"),0,0,13.33,2.45,"Dos lápices señalan marcas sobre láminas transparentes superpuestas a una huella ocre.");
label(s, HILO[HILO.length - 1], 7.6, .08, 5.0, .30, 12, { italic: true, bold: true, color: "E4D0AD", align: "right" });
label(s,"CIERRE",.73,.38,5,.35,11,{color:"E4D0AD",bold:true,charSpacing:1.6});
label(s,"Aportes esperados, límites y horizonte",.72,.75,5.55,1.36,30,{fontFace:"Helvetica Neue",color:"FCFBF8"});
const aportes = [
 ["Una tipología de criterios","Clasifica por tipo lógico lo que la tradición cualitativa exige a una interpretación."],
 ["Una frontera que se contrasta","La hipótesis predice mayor estabilidad en los criterios auditables y menor en los que exigen juicio situado."],
 ["La prótesis hermenéutica","Los infortunios de autoridad y de prefiguración precisan la relación entre el modelo y el investigador."]
];
aportes.forEach(([titulo,detalle],i)=>{
 const x=.72+4.06*i;
 rule(s,x,2.77,3.71);
 label(s,titulo,x,2.91,3.67,.66,18,{fontFace:"Helvetica Neue",color:C.text2});
 label(s,detalle,x,3.69,3.62,1.0,14,{valign:"top"});
});
label(s,"Alcance del caso",.72,4.98,2.72,.40,16,{bold:true,color:C.text2});
label(s,"La predicción se revisa si los criterios de posición alcanzan la estabilidad de los de registro. Su alcance se limita a tareas interpretativas y la imputabilidad requiere argumentación propia.",3.62,4.87,8.87,.8,14);
s.addShape(pres.ShapeType.rect,{x:.70,y:5.92,w:11.9,h:.88,line:{color:"304958"},fill:{color:"304958"}});
label(s,"¿En qué condiciones puede una institución certificar lo producido con estos sistemas y quién responde por ello?",.91,6.03,11.42,.64,18,{fontFace:"Helvetica Neue",color:"FCFBF8"});
s.addNotes("Ilustración conceptual generada para el cierre. Dos lápices señalan marcas sobre láminas transparentes superpuestas a una huella ocre. Cierre. Tres aportes, un límite declarado y un horizonte. Agradecer la lectura: las observaciones precisaron las categorías sin cambiar la pregunta, la hipótesis ni la ruta. Gracias.");

(async () => {
  const out = process.argv[2];
  const fs = require("node:fs");
  const os = require("node:os");
  const { execFileSync } = require("node:child_process");
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "coloquio20-"));
  const original = path.join(folder, "base.pptx");
  try {
    await pres.writeFile({ fileName: original });
    await applyTheme(original, THEME);
    execFileSync(process.env.PYTHON || "python", ["-B", path.join(__dirname, "esquemas_20min.py"), original, out], { stdio: "inherit" });
  } finally {
    if (fs.existsSync(original)) fs.unlinkSync(original);
    fs.rmdirSync(folder);
  }
  console.log("escrito", out);
})();

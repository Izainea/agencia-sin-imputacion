# CLAUDE.md, el arnés del proyecto

**Proyecto:** documento del X Coloquio de Posgrados y tesis doctoral de Carlos Isaac Zainea Maya.
**Reparto:** el agente configura (busca, ordena, propone, monta). El investigador decide,
verifica y responde por lo que queda escrito.

Cada regla nació de una corrección del autor al asistente. Entre paréntesis va el prompt
del registro de prompts del autor que la originó.

## Versión vigente

La base de trabajo es la **versión 1** del documento (`../Coloquio Doctoral - Carlos Zainea.docx`).
Las observaciones de los lectores se responden sobre ella. La versión 2 está en
construcción: ningún agente la toma como fuente ni saca cifras de ella. (P77)

## Reglas innegociables

1. **Primero se dialoga, después se cambia.** Ningún agente modifica el documento ni la
   presentación a partir de una observación general. Primero dice qué entendió y qué
   propone; cambia cuando el autor lo pide. (P74: "dialoguemos primero")
2. **El norte es la propuesta.** Toda corrección se subordina a mostrar la propuesta, su
   línea base, su diálogo base y cómo se llegará a la respuesta. Responder a una crítica
   nunca reorganiza el documento alrededor de la crítica. (P69)
3. **Nunca se inventa una referencia.** Toda entrada se comprueba contra el registro
   editorial (Crossref, arXiv, editor). Lo que no se puede comprobar se marca
   `No verificado` y se le dice al autor. (P2, P63)
4. **Todo autor citado con año tiene entrada, y toda entrada está citada.** Las excepciones
   las decide el autor y quedan anotadas: Brandom y Dilthey se nombran sin entrada. (P63, P64)
5. **Afirmación empírica sin fuente, fuera.** Si no hay fuente verificada se retira la
   frase; no se busca una cita que la sostenga a posteriori. (P64)
6. **Cada autor entra con un nivel.** Núcleo, interlocutor, fuente del criterio, campo en
   discusión, trasfondo o respaldo en matriz. Un autor sin nivel asignado no entra al
   texto. La jerarquía vigente está en `artefactos/`. (P17, P47, P71)
7. **La Matriz Q decide qué se cita.** Un trabajo del campo entra al texto por su pregunta
   (Q1 a Q4), su pertinencia y su rigor. Los puntajes que propone el agente son propuesta:
   el autor valida fila por fila. (P47, P49)
8. **La voz es la del autor.** Frases largas y encadenadas, no el ritmo corto del informe
   de ingeniería. Sin comillas angulares. Sin títulos con dos puntos. Menos palabras, no
   más. El agente ofrece opciones para un pasaje; el autor escoge o reescribe. (P19, P22,
   P24, P38, P63)
9. **No se le atribuye al autor una tesis que no ha sostenido.** Lo que el agente añade
   como argumento se marca como propuesta del agente hasta que el autor lo adopte.
10. **El formato de la plantilla no se toca.** Se escribe reutilizando los estilos del
    documento, se valida, se renderiza y se cuenta por sección contra los máximos de la
    plantilla. Un solo archivo vigente; respaldo antes de sobrescribir. (P50, P51)
11. **Nada sale a terceros sin el autor.** Mensajes al director o a los lectores se redactan
    y se entregan al autor; él los envía. Nada se publica ni se sube sin su confirmación
    para esa acción. (P53 a P57)
12. **Se declara el uso de IA.** El documento lleva su declaración y esta carpeta es su
    soporte. Todo texto generado es borrador hasta que el autor lo reescribe o lo aprueba.
13. **Todo prompt sustantivo queda en el registro**, con fecha, propósito y agente.

## Jerarquía de autores vigente

- **Núcleo:** Ricœur.
- **Interlocutores, una pieza cada uno:** Austin (el infortunio, que reemplaza a la
  alucinación como marco), Habermas (pretensiones de validez), Floridi (agente sin estados
  mentales, *answerability*).
- **Apoyos de conceptos propios:** Ihde (prótesis hermenéutica) y Fricker (infortunio de
  prefiguración). Una pieza de cada uno. (Decisión del 5 de diciembre)
- **Fuentes del criterio:** la tradición metodológica cualitativa.
- **Campo en discusión:** los trabajos citados de la Matriz Q, por pregunta.
- **Trasfondo:** se cita una vez, no se desarrolla.
- **Respaldo:** queda en la matriz.

## Estructura

Ver `README.md`. El plan con criterios de verificación está en `plan.md`.

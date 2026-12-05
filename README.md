# Agencia sin imputación

Proyecto de tesis doctoral "Criterios de validación epistémica para el conocimiento producido
con modelos de lenguaje desde la hermenéutica de Ricœur".
Investigador responsable: Carlos Isaac Zainea Maya. Director: Juan Carlos Moreno Ortiz.

## Qué es esta carpeta

El documento del coloquio se trabajó con asistencia de un modelo de lenguaje entre el 30 de
octubre y el 5 de diciembre de 2026, en una sola conversación larga y con muchos prompts.
No hubo agentes separados: hubo un asistente al que el autor le fue pidiendo tareas.

Este repositorio reconstruye, por ingeniería inversa del registro de esa conversación, los
agentes que estaban implícitos en el trabajo. Cada agente corresponde a una clase de tarea que de hecho se pidió,
con las reglas que el autor fue imponiendo al corregir al asistente. El registro completo de prompts lo conserva el autor y no se publica.

Lo que se afirma y lo que no:

- Se afirma que estas tareas se hicieron, en estas fechas, con estos prompts.
- No se afirma que estos agentes existieran entonces. Son el diseño que se desprende del
  registro, listo para ejecutarse en la siguiente iteración.
- El estado del arte construido así ilustra el reparto que la tesis propone (el modelo
  configura, el investigador responde). No es evidencia de la hipótesis: la prueba de la
  hipótesis es el caso del corpus de imágenes.

## El flujo

```
            pregunta y subpreguntas Q1 a Q4 (las fija el autor)
                              |
   rastreador  ->  verificador-de-referencias  ->  contraste-de-tesis  ->  matriz-q
   (busca)         (comprueba que existe)          (veredicto)             (pregunta, puntaje, cuota)
                              |
                  jerarquía de autores (artefactos/)
                              |
   lector-critico  ->  editor-de-voz  ->  montador-docx  ->  documento del coloquio
   (qué falta)         (propone texto)    (escribe y valida)
                              ^
                 integrador-de-observaciones
          (comentarios de Rubén, audios del director, formato del evaluador)
```

En cada flecha hay una decisión del autor. Ningún agente pasa su salida al siguiente sin
esa decisión; así quedó en el registro y así lo exige `CLAUDE.md`.

## Contenido

| Ruta | Qué hay |
|---|---|
| `CLAUDE.md` | El arnés: reglas que todos los agentes obedecen, cada una con el prompt que la originó |
| `plan.md` | Etapas, entregable y criterio de verificación de cada una, con las fechas reales |
| `.claude/agents/` | Los ocho agentes, en el formato de subagentes de Claude Code |
| `bibliografia/` | Matriz de contraste y Matriz Q (copias), con nota sobre su estado |
| `documento/` | Nota sobre la versión vigente (la v1) y el borrador en construcción de la v2 |
| `herramientas/` | Scripts que se usaron: montaje del docx, transcripción de audios, cruce de citas |
| `docs/` | El sitio: presentación, mapa del campo y jerarquía de autores |
| `artefactos/` | Jerarquía de autores y mapa de conocimiento interactivo (HTML, PNG), con los scripts que los generan |

## Cómo usarlo

Abrir esta carpeta con Claude Code. Los agentes de `.claude/agents/` quedan disponibles por
nombre, por ejemplo: "usa el agente matriz-q para calificar estos seis trabajos nuevos".
El arnés se carga solo al iniciar la sesión.

## El sitio

La carpeta `docs/` es un sitio estático: la presentación del proyecto (`index.html`), el mapa
interactivo del campo bibliográfico (`mapa.html`) y la jerarquía de autores (`jerarquia.html`).

## Licencia

MIT. Ver `LICENSE`.

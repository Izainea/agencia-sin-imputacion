# Plan del proyecto, con lo que ya ocurrió

Cada etapa tiene agente, entregable y criterio de verificación. Las fechas son las reales
del registro (hora de Colombia).

| # | Etapa | Agente | Entregable | Criterio de verificación | Estado |
|---|---|---|---|---|---|
| 1 | Lectura crítica del borrador contra la plantilla | `lector-critico` | Lista de vacíos por sección | Cada vacío cita la sección y el requisito de la plantilla | Hecho, 30 oct |
| 2 | Rastreo del campo 2019 a 2026 | `rastreador` | Registros con DOI o URL por frente | Ecuación, base y fecha anotadas | Hecho, segundo barrido 30 oct |
| 3 | Verificación editorial | `verificador-de-referencias` | Entradas APA comprobadas | Coincidencia con Crossref, arXiv o editor | Hecho: matriz 30 oct (99 de 105 completas); bibliografía del documento 5 nov |
| 4 | Contraste con las tesis | `contraste-de-tesis` | `matriz_de_contraste.xlsx` | Cada fila con veredicto y la afirmación que toca | Hecho, 30 oct |
| 5 | Matriz Q | `matriz-q` | `matriz_q.xlsx`, síntesis y brechas | Puntajes validados por el autor fila por fila | Propuesta 31 oct; validación del autor pendiente |
| 6 | Redacción en la voz del autor | `editor-de-voz` | Opciones de redacción por pasaje | El autor escoge o reescribe | Hecho por pasajes, 31 oct |
| 7 | Observaciones de lectores y director | `integrador-de-observaciones` | Tabla observación, lugar, propuesta | Ninguna propuesta se aplica sin decisión del autor | Hecho: 30 oct, 5 nov, 2 dic, 5 dic |
| 8 | Montaje del documento | `montador-docx` | `.docx` validado | Validación, render, conteo por sección, cruce citas y entradas | Versión 1 vigente (5 nov); versión 2 en construcción |
| 8b | Respuesta a los lectores sobre la versión 1 | `integrador-de-observaciones` y autor | Tabla de observaciones con decisión del autor | Cada observación tiene decisión antes de tocar el texto | Por hacer |
| 9 | Jerarquía de autores | `matriz-q` y autor | `artefactos/jerarquia_autores` | Cada autor citado tiene un nivel | Hecho, 5 dic |

## Pendientes

- Validar fila por fila los puntajes de la Matriz Q (los puso el agente como propuesta).
- Actualizar la columna Estado de la matriz: quedó con el tope de 25 citas del 31 de
  octubre; la versión 1 cita 62 trabajos de la matriz. Ver `bibliografia/README.md`.
- Volver los ocho agentes un flujo que corra de punta a punta sobre un tema nuevo, con
  registro de búsquedas por base (hoy la traza de las ecuaciones no está completa).

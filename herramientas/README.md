# Herramientas

Scripts que se usaron en el trabajo del documento. Se ejecutan con Python 3.

| Script | Qué hace | Uso |
|---|---|---|
| `montar_docx.py` | Monta el `.docx` a partir del contenido etiquetado, reutilizando los estilos de la plantilla; cuenta palabras por sección y cruza citas con entradas | `python montar_docx.py <carpeta con el contenido etiquetado> <docx base> <docx salida>` (se usó para el borrador de la v2) |
| `cruce_citas_matriz.py` | Cruza las referencias del `.docx` con la Matriz Q y dice cuáles están en la matriz, con su pregunta y veredicto | `python cruce_citas_matriz.py <docx> <matriz_q.xlsx>` |
| `transcribir_audios.py` | Transcribe notas de voz (ogg) en español con faster-whisper, en local | `python transcribir_audios.py audio1.ogg audio2.ogg` |

Los audios se transcriben en la máquina del autor; no se envían a ningún servicio.

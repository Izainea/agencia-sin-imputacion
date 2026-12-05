"""Transcribe notas de voz en español, en local, con faster-whisper.
Uso: python transcribir_audios.py audio1.ogg [audio2.ogg ...]"""
import sys
import av, numpy as np
from faster_whisper import WhisperModel

def cargar(ruta):
    c = av.open(ruta); pista = c.streams.audio[0]
    rs = av.AudioResampler(format='s16', layout='mono', rate=16000)
    trozos = []
    for cuadro in c.decode(pista):
        for o in rs.resample(cuadro): trozos.append(o.to_ndarray())
    for o in rs.resample(None): trozos.append(o.to_ndarray())
    return np.concatenate(trozos, axis=1).flatten().astype(np.float32) / 32768.0

modelo = WhisperModel('small', device='cpu', compute_type='int8')
for ruta in sys.argv[1:]:
    audio = cargar(ruta)
    segmentos, _ = modelo.transcribe(audio, language='es', vad_filter=True)
    print('=== %s (%d s)' % (ruta, round(len(audio) / 16000)))
    print(' '.join(s.text.strip() for s in segmentos)); print()

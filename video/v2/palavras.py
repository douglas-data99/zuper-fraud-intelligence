# -*- coding: utf-8 -*-
"""Tempo de cada palavra da narração (faster-whisper), para cada elemento do vídeo entrar na palavra.

    python3.11 _projeto/campanha/engenharia/palavras.py      (na pasta zuperdata_site; depois do voz.py)

Grava _originais/campanha/engenharia/audio/palavras.json: {"e1": [["Engenheiro", 0.06, 0.62], ...], ...}
(tempos relativos ao começo de cada fala cortada). O initial_prompt com o roteiro ajuda o modelo a escrever as
palavras do jeito do roteiro (o video.html procura as palavras pelo começo, sem acento).
"""
import difflib
import json
import os
import sys
import unicodedata

from faster_whisper import WhisperModel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from falas import FALAS  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(AQUI, '_build', 'audio')
m = WhisperModel('small', device='cpu', compute_type='int8')


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum() or c == ' ')


def transcrever(arq, prompt):
    segs, _ = m.transcribe(arq, language='pt', word_timestamps=True, initial_prompt=prompt)
    return [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]


saida = {}
for k, texto in FALAS:
    arq = os.path.join(A, '%s_cortado.wav' % k)
    # às vezes o modelo "alucina" com o roteiro como dica (09/11/2026, fala e11): se o texto não bater, refaz sem a dica
    melhor, nota = None, -1
    for prompt in (texto, None):
        pal = transcrever(arq, prompt)
        r = difflib.SequenceMatcher(None, norm(' '.join(w[0] for w in pal)), norm(texto)).ratio()
        if r > nota:
            melhor, nota = pal, r
        if r > .8:
            break
    saida[k] = melhor
    print(k, '%.2f' % nota, ' '.join(w[0] for w in saida[k]))
json.dump(saida, open(os.path.join(A, 'palavras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('ok')

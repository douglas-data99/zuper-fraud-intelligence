# -*- coding: utf-8 -*-
"""Legenda queimada: alinha as palavras do roteiro (grafia certa) aos tempos da transcrição e troca alguns trechos
falados pela forma escrita (XG Boost → XGBoost, noventa e nove por cento → 99%...).

    python legendas.py   (depois do palavras.py)  →  _build/audio/legendas.json {"f01": [["Como", 0.0, 0.2], ...]}
"""
import difflib
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from falas import FALAS  # noqa: E402

A = os.path.join(AQUI, '_build', 'audio')
pal = json.load(open(os.path.join(A, 'palavras.json'), encoding='utf-8'))
dur = json.load(open(os.path.join(A, 'duracoes.json'), encoding='utf-8'))

# trechos falados → forma escrita na legenda (comparação sem acento e sem pontuação)
ESCRITA = [
    ('xg boost', 'XGBoost'), ('fast api', 'FastAPI'), ('ml flow', 'MLflow'),
    ('noventa e nove por cento', '99%'), ('um milhao de dolares', 'US$ 1 milhão'),
    ('doze vezes', '12×'), ('um milhao e oitocentas mil', '1,8 milhão de'), ('duas da manha', '2h da manhã'),
]


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())


saida = {}
for k, texto in FALAS:
    rot = texto.replace('...', '… ').split()
    ouv = [w for w in pal[k] if w[2] > w[1] or norm(w[0])]
    a, b = [norm(w) for w in rot], [norm(w[0]) for w in ouv]
    tempos = [None] * len(rot)
    for bl in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(bl.size):
            w = ouv[bl.b + j]
            tempos[bl.a + j] = [w[1], max(w[2], w[1] + .08)]
    # palavras sem par: interpola entre os vizinhos
    for i in range(len(rot)):
        if tempos[i] is None:
            ant = next((tempos[j][1] for j in range(i - 1, -1, -1) if tempos[j]), 0.0)
            pos = next((tempos[j][0] for j in range(i + 1, len(rot)) if tempos[j]), dur[k])
            nfalt = next((j for j in range(i + 1, len(rot)) if tempos[j]), len(rot)) - i
            passo = (pos - ant) / (nfalt + 1)
            tempos[i] = [ant + passo * .5, ant + passo]
    palavras = [[w, round(t[0], 3), round(t[1], 3)] for w, t in zip(rot, tempos)]
    # troca de trechos pela forma escrita (mantém a pontuação final do último)
    i, out = 0, []
    while i < len(palavras):
        feito = False
        for fal, esc in ESCRITA:
            n = len(fal.split())
            trecho = palavras[i:i + n]
            if len(trecho) == n and ' '.join(norm(w[0]) for w in trecho) == ' '.join(norm(x) for x in fal.split()):
                fim = re.search(r'[.,:;?!…]+$', trecho[-1][0])
                out.append([esc + (fim.group(0) if fim else ''), trecho[0][1], trecho[-1][2]])
                i += n; feito = True; break
        if not feito:
            out.append(palavras[i]); i += 1
    saida[k] = out
    print(k, ' '.join(w[0] for w in out)[:110])
json.dump(saida, open(os.path.join(A, 'legendas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

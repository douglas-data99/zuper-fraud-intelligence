# -*- coding: utf-8 -*-
"""Monta o vídeo do LinkedIn: quadros (render.mjs) + voz (voz.py) + efeitos (eventos do video.html) + trilha (musica.py).

    python montar.py   →  _build/zuper-fraud-intelligence-linkedin-1080x1350.mp4

Cada efeito é alinhado pelo pico, pelo início ou pelo fim e nivelado por categoria, bem abaixo da voz.
A trilha abaixa sozinha quando a voz fala (ducking). Mix final em -14 LUFS (volume que as redes esperam).
"""
import glob
import json
import os
import subprocess

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(AQUI, '_build')
FPS = 30
ALVO = {'whoosh': -31, 'impacto_leve': -29, 'impacto': -26, 'pop': -31, 'clique': -31, 'ding': -30, 'glitch': -31,
        'riser': -31, 'brilho': -33, 'digitacao': -37, 'carimbo': -27, 'erro': -32, 'contador': -35}
MUSICA_DB = -11


def categoria(som):
    for c in sorted(ALVO, key=len, reverse=True):
        if som.startswith(c):
            return c
    return 'pop'


def medir(arq):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                       capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.int16).astype(np.float32) / 32768
    n = 480
    q = len(a) // n
    e = np.sqrt((a[:q * n].reshape(q, n) ** 2).mean(1)) + 1e-9
    return {'dur': len(a) / 48000, 'pico': int(np.argmax(e)) * n / 48000, 'rms': float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9))}


rot = json.load(open(os.path.join(B, 'roteiro.json'), encoding='utf-8'))
eventos = json.load(open(os.path.join(B, 'eventos.json'), encoding='utf-8'))
quadros = sorted(glob.glob(os.path.join(B, 'quadros', '*.jpg')))
total = len(quadros) / FPS
med = {}

cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(B, 'quadros', '%05d.jpg')]
f, n, voz = [], 1, []
for k, ini in rot['falas'].items():
    cmd += ['-i', os.path.join(B, 'audio', '%s_cortado.wav' % k)]
    f.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,adelay=%d[v%d]' % (n, int(round(ini * 1000)), n))
    voz.append('[v%d]' % n); n += 1
f.append('%samix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.3f,asplit=2[voz][vozsc]' % (''.join(voz), len(voz), total))

cmd += ['-i', os.path.join(B, 'musica.mp3')]
f.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.3f,volume=%ddB,afade=t=in:d=0.3,afade=t=out:st=%.3f:d=2.5,apad,atrim=0:%.3f[m0]'
         % (n, total, MUSICA_DB, total - 2.6, total))
f.append('[m0][vozsc]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=450:makeup=1[mus]')
n += 1

fx = []
for e in eventos:
    arq = os.path.join(B, 'sfx', e['som'] + '.mp3')
    s = med.setdefault(e['som'], medir(arq))
    desl = s['pico'] if e['alinhar'] == 'pico' else s['dur'] if e['alinhar'] == 'fim' else 0
    ini = max(0.0, e['t'] - desl)
    ganho = ALVO[categoria(e['som'])] - s['rms'] + e.get('db', 0)
    cmd += ['-i', arq]
    f.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%.1fdB,afade=t=in:d=0.005,adelay=%d|%d[s%d]'
             % (n, ganho, int(round(ini * 1000)), int(round(ini * 1000)), n))
    fx.append('[s%d]' % n); n += 1
f.append('%samix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.3f[fx]' % (''.join(fx), len(fx), total))
f.append('[voz]aformat=channel_layouts=stereo[voz2]')
f.append('[voz2][mus][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,'
         'loudnorm=I=-14:TP=-1.5:LRA=11,aformat=channel_layouts=stereo[a]')

saida = os.path.join(B, 'zuper-fraud-intelligence-linkedin-1080x1350.mp4')
cmd += ['-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[a]',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS),
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % total, '-movflags', '+faststart', saida]
subprocess.run(cmd, check=True)
print('ok', saida, '%.1f s' % total, '%d KB' % (os.path.getsize(saida) // 1024), '%d efeitos' % len(fx))

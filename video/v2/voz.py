# -*- coding: utf-8 -*-
"""Narração do vídeo do LinkedIn (Zuper Fraud Intelligence v2): gera uma fala por arquivo, faz o corte seco e grava as durações.

    python _projeto/campanha/engenharia/voz.py provisoria   (voz grátis do Windows, só para ensaiar o tempo)
    python _projeto/campanha/engenharia/voz.py eleven       (voz final "Douglas profissional", ElevenLabs)

(rode na pasta zuperdata_site). Pedido do Douglas (09/11/2026): montar e revisar o vídeo com a voz provisória e só
no fim pôr a voz dele. Os tempos do vídeo vêm das palavras da voz, então trocar a voz ajusta tudo sozinho.

Saída em _originais/campanha/engenharia/audio/: <id>_<modo>.(wav|mp3) (cache), <id>_cortado.wav (corte seco) e
duracoes.json. Depois: python3.11 palavras.py. ELEVENLABS_API_KEY vem do .env da pasta SITES (o valor nunca vai
para arquivo do repositório). Corte seco igual ao do vídeo da Black Friday: pausa de mais de 0,16 s vira 0,08 s.
"""
import json
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from falas import FALAS  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..', '.env'))   # SITES/.env
A = os.path.join(AQUI, '_build', 'audio')
VOZ, MODELO = '1JIKv6Cy3mQq5VVjeAUk', 'eleven_v4'   # Douglas profissional
SR, JAN, LIMIAR = 44100, 0.02, -42
PAUSA_MAX, PAUSA_FICA = 0.16, 0.08
BORDA_INI, BORDA_FIM = 0.06, 0.05


def chave():
    with open(ENV, encoding='utf-8') as f:
        for ln in f:
            if ln.startswith('ELEVENLABS_API_KEY='):
                return ln.split('=', 1)[1].strip().strip('"\'')
    raise SystemExit('ELEVENLABS_API_KEY ausente no .env')


def eleven(texto, destino):
    corpo = json.dumps({'text': texto, 'model_id': MODELO}).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128' % VOZ,
                                 data=corpo, headers={'xi-api-key': chave(), 'Content-Type': 'application/json',
                                                      'Accept': 'audio/mpeg'})
    with urllib.request.urlopen(req, timeout=180) as r:
        open(destino, 'wb').write(r.read())


def provisoria(texto, destino):
    txt = destino + '.txt'   # o texto vai por arquivo UTF-8 (pela entrada padrão o PowerShell estraga os acentos)
    open(txt, 'w', encoding='utf-8').write(texto)
    ps = ('Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
          '$v = $s.GetInstalledVoices() | %% { $_.VoiceInfo } | ? { $_.Culture.Name -eq "pt-BR" } | Select -First 1; '
          'if ($v) { $s.SelectVoice($v.Name) }; $s.Rate = 2; $s.SetOutputToWaveFile("%s"); '
          '$s.Speak((Get-Content -Raw -Encoding UTF8 "%s")); $s.Dispose()' % (destino.replace('\\', '/'), txt.replace('\\', '/')))
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
    os.remove(txt)


def ler(arq):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def aparar(a):
    n = int(SR * JAN)
    q = len(a) // n
    e = 20 * np.log10(np.sqrt((a[:q * n].reshape(q, n) ** 2).mean(1)) + 1e-9)
    som = e > (e.max() + LIMIAR)
    if not som.any():
        return a
    ini = max(0, int(np.argmax(som)) * n - int(BORDA_INI * SR))
    fim = min(len(a), (q - int(np.argmax(som[::-1]))) * n + int(BORDA_FIM * SR))
    partes, i, fade, j = [], ini, int(.005 * SR), ini // n
    a = a.copy()
    while j < fim // n:
        if not som[j]:
            k = j
            while k < fim // n and not som[k]:
                k += 1
            if (k - j) * JAN > PAUSA_MAX:
                meio = int(min(PAUSA_FICA, (k - j) * JAN) / 2 * SR)
                trecho = a[i:j * n + meio].copy()
                trecho[-fade:] *= np.linspace(1, 0, fade)
                partes.append(trecho)
                i = k * n - meio
                a[i:i + fade] *= np.linspace(0, 1, len(a[i:i + fade]))
            j = k
        else:
            j += 1
    partes.append(a[i:fim])
    return np.concatenate(partes)


def gravar(a, arq):
    with wave.open(arq, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    modo = sys.argv[1] if len(sys.argv) > 1 else 'provisoria'
    os.makedirs(A, exist_ok=True)
    dur = {}
    for k, texto in FALAS:
        bruto = os.path.join(A, '%s_%s.%s' % (k, modo, 'mp3' if modo == 'eleven' else 'wav'))
        if not os.path.exists(bruto):
            (eleven if modo == 'eleven' else provisoria)(texto, bruto)
        b = aparar(ler(bruto))
        gravar(b, os.path.join(A, '%s_cortado.wav' % k))
        dur[k] = round(len(b) / SR, 3)
        print('%-4s %5.2f s  %s' % (k, dur[k], texto))
    json.dump(dur, open(os.path.join(A, 'duracoes.json'), 'w', encoding='utf-8'), indent=1)
    json.dump({'modo': modo}, open(os.path.join(A, 'modo.json'), 'w', encoding='utf-8'))
    print('total %.2f s (%s)' % (sum(dur.values()), modo))

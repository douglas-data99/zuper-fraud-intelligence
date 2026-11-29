"""Trilha própria do vídeo (ElevenLabs Music, instrumental). Cache: apague _build/musica.mp3 para gerar de novo."""
import json, os, urllib.request, urllib.error
AQUI = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..', '.env'))
k = next(l.split('=', 1)[1].strip().strip('"\'') for l in open(ENV, encoding='utf-8') if l.startswith('ELEVENLABS_API_KEY='))
dest = os.path.join(AQUI, '_build', 'musica.mp3')
PROMPT = ('Modern confident fintech product launch music for a fast-paced LinkedIn video about an AI fraud detection system. '
          'Punchy electronic drums at 118 BPM, deep pulsing bass, crisp hi-hats, bright synth plucks, subtle tension in the first '
          'bars that resolves into an optimistic driving groove, energetic but clean so a voice over stays clear, no drops, '
          'no vocals, instrumental only, clean ending.')
if not os.path.exists(dest):
    req = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128',
        data=json.dumps({'prompt': PROMPT, 'music_length_ms': 135000, 'force_instrumental': True}).encode(),
        headers={'xi-api-key': k, 'Content-Type': 'application/json'})
    try:
        open(dest, 'wb').write(urllib.request.urlopen(req, timeout=600).read())
    except urllib.error.HTTPError as e:
        raise SystemExit('erro %s: %s' % (e.code, e.read()[:300]))
print('ok', os.path.getsize(dest))

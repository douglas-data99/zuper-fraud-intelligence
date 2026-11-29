"""Converte cada gravação (quadros em tempos irregulares do screencast) em 30 quadros por segundo: _build/clips/<nome>/q/00000.jpg."""
import json, os, shutil, bisect
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_build', 'clips')
info = {}
for nome in sorted(x for x in os.listdir(B) if os.path.isdir(os.path.join(B, x))):
    d = os.path.join(B, nome); j = json.load(open(os.path.join(d, 'quadros.json')))
    q = j['quadros']; ts = [x[0] for x in q]
    out = os.path.join(d, 'q'); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    n = int(j['dur'] * 30)
    for k in range(n):
        i = max(0, bisect.bisect_right(ts, k / 30) - 1)
        shutil.copyfile(os.path.join(d, 'bruto', q[i][1]), os.path.join(out, '%05d.jpg' % k))
    info[nome] = {'n': n, 'marcas': j['marcas']}
    print(nome, n, 'quadros')
json.dump(info, open(os.path.join(B, 'clips.json'), 'w'), indent=1)

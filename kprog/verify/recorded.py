#!/usr/bin/env python3
"""Describe the B objects recorded by the runs themselves, in the layout of gen.py's output (control for the runner).

usage: recorded.py REQUESTS.tsv OUT_DIR
Per request OUT_DIR/<run>-<post>/ gets gen.json (status generated) and artifacts.json whose simulator_object is the
recorded trusted_x86.bpf.o in the run's kprog-verdicts directory (read in place).
"""
import json, sys
from pathlib import Path
req, out = sys.argv[1:3]
n = 0
for l in Path(req).read_text().splitlines():
    run, app, post, entry, native, meta = l.split('\t')[:6]
    if not entry: continue
    g = Path(native).parent
    if not (g / 'trusted_x86.bpf.o').is_file(): continue
    art = json.loads((g / 'artifacts.json').read_text())
    d = Path(out) / f'{run}-{post}'; d.mkdir(parents=True, exist_ok=True)
    (d / 'artifacts.json').write_text(json.dumps(art))
    (d / 'gen.json').write_text(json.dumps(dict(run=run, app=app, post=post, entry=entry, status='generated', source='recorded')))
    n += 1
print(n, 'recorded B objects')

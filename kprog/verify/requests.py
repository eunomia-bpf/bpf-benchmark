#!/usr/bin/env python3
"""Collect verification requests from recorded x86 corpus runs.

usage: requests.py OUT.tsv APP=RUN_ID [APP=RUN_ID ...]
One row per kprog-verdicts/post-* directory with a request.native.o:
run app post entry native metadata run_verdict
run_verdict is the b_stock_passed of the run's own kprog-verdict line for that directory (1/0, '' when absent);
expected_attach and attach_btf_id come from the BPF_PROG_LOAD line of the run's baseline log with the same program name and type
(tracing and LSM programs only; '' otherwise).
"""
import json, re, sys
from pathlib import Path
ROOT = Path('/workspaces/repository/corpus/results')
rows = []
for spec in sys.argv[2:]:
    app, run = spec.split('=')
    logs = ROOT / run / 'details/shim-logs'
    seen = {}
    loads = {}
    for log in logs.glob('*.baseline.log*'):
        for m in re.finditer(r'BPF_PROG_LOAD type=(\d+) \S+ name=(\S*) .*? expected_attach=(\d+) attach_btf_id=(\d+)', log.read_text(errors='replace')):
            loads.setdefault((int(m[1]), m[2]), (m[3], m[4]))
    for log in logs.glob('*.post_rejit.log*'):
        for line in log.read_text(errors='replace').splitlines():
            if line.startswith('kprog-verdict '):
                v = json.loads(line[len('kprog-verdict '):])
                seen[Path(v['evidence']).name] = '1' if v['b_stock_passed'] else '0'
    for d in sorted((logs / 'kprog-verdicts').glob('post-*')):
        native = d / 'generated/request.native.o'
        art = d / 'generated/artifacts.json'
        if not native.is_file() or not art.is_file():
            rows.append((run, app, d.name, '', '', str(d / 'metadata.json'), seen.get(d.name, ''), '', ''))
            continue
        entry = json.loads(art.read_text())['symbol']
        ptype = json.loads((d / 'metadata.json').read_text())['prog_type']
        att = loads.get((ptype, entry[:15]), ('', '')) if ptype in (26, 27, 29) else ('', '')
        rows.append((run, app, d.name, entry, str(native), str(d / 'metadata.json'), seen.get(d.name, ''), *att))
Path(sys.argv[1]).write_text(''.join('\t'.join(r) + '\n' for r in rows))
print(len(rows), 'requests;', sum(1 for r in rows if not r[3]), 'without request.native.o')

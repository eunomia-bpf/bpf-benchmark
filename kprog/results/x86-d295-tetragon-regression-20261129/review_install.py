"""Check final installed bytes against captured hot-entry relocation plans."""
from pathlib import Path
import datetime
import json
import os
import re
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
os.sched_setaffinity(0, {16, 18})
review = json.loads((HERE/'hot-code-review.json').read_text())
records = []
for label, row, directory, program_id in [
    ('518', review['before'], ROOT/'kprog/results/x86-run28-29-regressions-20261129/live-tracepoint-518/progs', '706'),
    ('d295', review['after'], HERE/'late-d295-hot/capture/progs', re.search(r'\bid=(\d+)', review['controller']['native'])[1]),
]:
    installed = directory/('prog-'+program_id+'-generic_tracepo.jited.bin')
    raw = Path(row['blob']).read_bytes()
    code = installed.read_bytes()
    functions = installed.with_name(installed.name.replace('.jited.bin', '.funcs.txt')).read_text().splitlines()
    assert len(functions) == 1
    address, size = functions[0].split()
    address = int(address, 16)
    assert int(size) == len(code)
    offset = code.find(raw[:14])
    assert offset >= 0 and code.find(raw[:14], offset+1) == -1
    expected = bytearray(raw)
    calls = []
    for relocation in row['relocations']:
        assert relocation['kind'] == 1
        site = relocation['offset']
        assert raw[site] == 0xe8 and code[offset+site] == 0xe8
        actual = address+offset+site+5+struct.unpack_from('<i', code, offset+site+1)[0]
        calls.append(dict(offset=site, symbol=relocation['symbol'], target=relocation['target'], actual=actual))
        struct.pack_into('<i', expected, site+1, relocation['target']-(address+offset+site+5))
    maps = {}
    for patch in row['patches']:
        name, position = patch.split('\t')
        position = int(position)
        pointer = struct.unpack_from('<Q', code, offset+position)[0]
        maps.setdefault(name, []).append(dict(offset=position, pointer=pointer))
        expected[position:position+8] = code[offset+position:offset+position+8]
    records.append(dict(label=label, installed=str(installed), address=address, installed_bytes=len(code),
        body_offset=offset, body_bytes=len(raw), wrapper_bytes=len(code)-len(raw), calls=calls,
        all_planned_call_targets_equal=all(c['target']==c['actual'] for c in calls), maps=maps,
        same_named_map_has_one_pointer=all(len({x['pointer'] for x in patches})==1 for patches in maps.values()),
        all_other_installed_body_bytes_equal=expected==code[offset:offset+len(raw)]))
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),records=records,
    scope='Final installed native bodies in retained518 and exactd295 functional captures. Resolve every call displacement against actual JIT address and plan; expose all map pointer patch operands. No assertion that runtime map state, tail-target state or wrapper execution cost was equal in the timed cases.')
with (HERE/'installed-review.json').open('x') as out:
    out.write(json.dumps(result,indent=2)+'\n')
print(json.dumps([{k:r[k] for k in ['label','body_offset','wrapper_bytes','all_planned_call_targets_equal','same_named_map_has_one_pointer','all_other_installed_body_bytes_equal']} for r in records]))

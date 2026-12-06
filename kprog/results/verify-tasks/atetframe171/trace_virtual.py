"""Relate the selected allocated frame cells to pre-rewrite virtual values."""
from pathlib import Path
import json, re, subprocess
raw=Path('/workspaces/kprog-raw/atetframe171')
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
source=Path('/var/tmp/kprog-tmp/atetframe171/generate')/key/'generated/trusted_arm64.bpf.c'
mir=source.with_suffix('.greedy.mir')
command=['clang-18','-w','-g','-O2','-mcpu=v4','-target','bpf',
         '-mllvm','-bpf-stack-size=4096','-c',str(source.with_suffix('.bounds.bc')),
         '-mllvm','-stop-after=greedy','-o',str(mir)]
with (raw/'virtual-allocation.log').open('w') as log:
    subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
frame=json.loads((raw/'frame-object-evidence.json').read_text())
slots={x['original']['id'] for x in frame['objects']}
text=mir.read_text(); head, body=text.split('body:             |',1)
definitions={}; uses={s:[] for s in slots}; labels={}; block=None
for line in body.splitlines():
    if re.match(r'  bb\.\d+',line):block=line.strip()
    if '=' in line:
        for v in re.findall(r'%(\d+)(?![\w.])',line.split('=',1)[0]):
            definitions.setdefault(v,[]).append(dict(block=block,instruction=line.strip()))
    for slot in set(map(int,re.findall(r'%stack\.(\d+)',line))) & slots:
        uses[slot].append(dict(block=block,instruction=line.strip()))
records={}
for slot, references in uses.items():
    pending={v for x in references for v in re.findall(r'%(\d+)(?![\w.])',x['instruction'])}
    retained={}
    for depth in range(4):
        following=set()
        for value in pending:
            if value in retained:continue
            retained[value]=definitions.get(value,[])
            for definition in retained[value]:
                following.update(re.findall(r'%(\d+)(?![\w.])',definition['instruction']))
        pending=following-set(retained)
    records[slot]=dict(references=references,virtual_definitions=retained,
                       unresolved_values=sorted(pending))
(raw/'virtual-value-evidence.json').write_text(json.dumps(dict(command=command,slots=records),indent=2)+'\n')
print(json.dumps({s:dict(references=len(r['references']),values=len(r['virtual_definitions'])) for s,r in records.items()}))

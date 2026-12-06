"""Retain frame allocation and exact spill references for one named object."""
from pathlib import Path
import hashlib, json, re, subprocess, sys

RAW = Path('/workspaces/kprog-raw/atetframe171')
SCRATCH = Path('/var/tmp/kprog-tmp/atetframe171/generate')
KEY = 'arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
source = SCRATCH / KEY / 'generated/trusted_arm64.bpf.c'
ordered = source.with_suffix('.ordered.mir')
frame = source.with_suffix('.frame.mir')
command = ['llc-18', '-O2', '-march=bpf', '-mcpu=v4',
           '-bpf-stack-size=4096', '-basic-block-sections=labels',
           '-non-global-value-max-name-size=4294967295',
           '-start-before=prologepilog', '-stop-after=prologepilog',
           str(ordered), '-o', str(frame)]
with (RAW / 'frame-allocation.log').open('w') as log:
    subprocess.run(command, stdin=subprocess.DEVNULL, stdout=log,
                   stderr=subprocess.STDOUT, check=True)

def documents(path):
    for document in path.read_text().split('\n---\n'):
        if 'body:             |' in document:
            yield document.split('body:             |', 1)

def objects(head):
    section = re.search(r'^stack:\s*\n(.*?)(?=^[A-Za-z]|\Z)', head, re.M|re.S)
    if section is None:
        return []
    return [dict(id=int(m[1]), declaration=m[0],
                 offset=int(re.search(r'offset: (-?\d+)', m[0])[1]),
                 size=int(re.search(r'size: (\d+)', m[0])[1]))
            for m in re.finditer(r'  - \{ id: (\d+),.*?\}', section[1], re.S)]

records = []
for (oldhead, oldbody), (head, body) in zip(documents(ordered), documents(frame)):
    oldobjects, finalobjects = objects(oldhead), objects(head)
    assert len(oldobjects) == len(finalobjects), (len(oldobjects), len(finalobjects))
    oldlines = oldbody.splitlines()
    metadata = {m[1]:m[0] for m in re.finditer(r'^  !(\d+) = .*$', oldhead, re.M)}
    for original, final in zip(oldobjects, finalobjects):
        if final['offset'] not in {-520, -816}:
            continue
        operand = re.compile(r'%stack\.' + str(original['id']) + r'(?!\d)')
        uses, block = [], None
        for index, line in enumerate(oldlines):
            if re.match(r'  bb\.\d+', line):
                block = line.strip()
            if not operand.search(line):
                continue
            debug = re.search(r'debug-location !(\d+)', line)
            uses.append(dict(block=block, machine_line=index+1, instruction=line.strip(),
                             preceding=oldlines[max(0,index-5):index],
                             debug_location=metadata.get(debug[1]) if debug else None))
        refs = sorted({m[1] for use in uses for m in re.finditer(r'!(\d+)', use['instruction'])})
        records.append(dict(function=re.search(r'^name: +(.*)$',head,re.M)[1],
                            frame_bytes=int(re.search(r'^  stackSize: +(\d+)$',head,re.M)[1]),
                            original=original, allocated=final, uses=uses,
                            referenced_debug_metadata={r:metadata.get(r) for r in refs}))
obj=RAW/'gen'/KEY/'trusted_arm64.bpf.o'
out=dict(request='post-BZEDvA', object=str(obj),
         sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
         command=command, objects=records)
(RAW/'frame-object-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for record in records:
    print(json.dumps(dict(offset=record['allocated']['offset'],
                          slot=record['original']['id'],
                          size=record['original']['size'],
                          uses=len(record['uses']),frame=record['frame_bytes'])))

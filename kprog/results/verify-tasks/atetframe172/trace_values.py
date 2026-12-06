"""Trace the two measured frame cells across register rewriting and coloring."""
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re

RAW = Path('/workspaces/kprog-raw/atetframe172')
PREVIOUS = Path('/workspaces/kprog-raw/atetframe171')
GEN = Path('/var/tmp/kprog-tmp/atetframe171/generate/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated')

def read(stage):
    text = (GEN / f'trusted_arm64.bpf.{stage}.mir').read_text()
    head, body = text.split('body:             |', 1)
    blocks = {}
    block = None
    for line in body.splitlines():
        match = re.match(r'  bb\.(\d+)', line)
        if match:
            block = int(match[1])
            blocks[block] = dict(label=line.strip(), lines=[], successors=[])
        elif block is not None:
            blocks[block]['lines'].append(line)
            if line.strip().startswith('successors:'):
                blocks[block]['successors'] = list(map(int, re.findall(r'%bb\.(\d+)', line)))
    return head, blocks

head, greedy = read('greedy')
_, before = read('before')
metadata = {m[1]: m[0].strip() for m in re.finditer(r'^\s*!(\d+) = .*$', head, re.M)}
definitions = {}
for block, data in greedy.items():
    for line in data['lines']:
        match = re.match(r'\s*%(\d+):\w+ = ', line)
        if match:
            definitions.setdefault(match[1], []).append(dict(block=block, instruction=line.strip()))

def references(blocks, slot):
    return [dict(block=b, index=i, instruction=l.strip())
            for b, data in blocks.items() for i, l in enumerate(data['lines'])
            if re.search(r'%stack\.'+str(slot)+r'(?!\d)', l)]

def lifetime(slot, root):
    refs = references(before, slot)
    stores = {(r['block'], r['index']) for r in refs if r['instruction'].startswith('ST')}
    loads = {(r['block'], r['index']) for r in refs if not r['instruction'].startswith('ST')}
    # 0: before the measured definition; 1: root retained; 2: root changed.
    queue = deque([(next(iter(before)), 0)])
    seen = set()
    observed = {p: set() for p in loads}
    region = set()
    witness = []
    while queue:
        block, state = queue.popleft()
        if (block, state) in seen:
            continue
        seen.add((block, state))
        for i, line in enumerate(before[block]['lines']):
            if (block, i) in stores:
                state = 1
            elif state and line.lstrip().startswith('ST') and re.search(r'%stack\.'+str(root)+r'(?!\d)', line):
                state = 2
                if len(witness) < 4:
                    witness.append(dict(block=block, instruction=line.strip()))
            if state:
                region.add(block)
            if (block, i) in observed:
                observed[block, i].add(state)
        queue.extend((target, state) for target in before[block]['successors'])
    return dict(references=refs, reachable_states_at_loads=[dict(block=b, index=i, states=sorted(v))
                for (b,i),v in sorted(observed.items())], root_writes_reachable_after_store=witness,
                blocks_reachable_after_store=len(region),
                unchanged_root_at_every_load=all(v == {1} for v in observed.values()))

records = []
for offset, colored, original, store_block, value, ir_value, ir_byte in [
        (-520, 495, 1663, 4594, '514901', '%21529', '%21526'),
        (-816, 532, 888, 10823, '388489', '%35466', '%35465')]:
    # Match the stores at their block and instruction ordinal. Slot IDs from
    # greedy allocation cannot be looked up by their post-coloring number.
    old_stores = [l for l in before[store_block]['lines'] if re.match(r'\s*STD ',l)]
    new_stores = [l for l in greedy[store_block]['lines'] if re.match(r'\s*STD ',l)]
    ordinal = next(i for i,l in enumerate(old_stores) if re.search(r'%stack\.'+str(colored)+r'(?!\d)',l))
    assert len(old_stores) == len(new_stores)
    assert re.search(r'STD %'+value+r', %stack\.'+str(original)+r', 0', new_stores[ordinal])
    pending = {value}; retained = {}
    for depth in range(3):
        following = set()
        for v in pending - retained.keys():
            retained[v] = definitions.get(v, [])
            following.update(x for d in retained[v] for x in re.findall(r'%(\d+)',d['instruction'].split('=',1)[-1]))
        pending = following - retained.keys()
    ir_lines = [l.strip() for l in head.splitlines()
                if any(re.search(re.escape(v)+r'(?![\w.])',l) for v in [ir_value,ir_byte])
                or any(l.strip().startswith(v+' = ') for v in ['%.4904989','%.7904992'])]
    debug_ids = {m for ds in retained.values() for d in ds for m in re.findall(r'debug-location !(\d+)',d['instruction'])}
    colored_refs = references(before, colored)
    records.append(dict(offset=offset, colored_slot=colored, greedy_slot=original,
                        machine_store=dict(block=store_block, before=old_stores[ordinal].strip(), greedy=new_stores[ordinal].strip()),
                        llvm_value=ir_value, llvm_byte_index=ir_byte, llvm_ir=ir_lines,
                        virtual_definitions=retained, debug_metadata={k:metadata[k] for k in debug_ids},
                        greedy_references=references(greedy,original),
                        colored_accesses=dict(Counter(r['instruction'].split(' = ')[-1].split()[0] for r in colored_refs)),
                        lifetime=lifetime(colored,457) if colored == 532 else None))
obj = PREVIOUS/'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
result = dict(request='post-BZEDvA',candidate_commit='f05859694d657050d2b6f64ac4da6ec596c70f34',
              object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
              frame_bytes=816,records=records,
              correction='Greedy spill IDs are matched through block store order, not equated to colored IDs.')
RAW.mkdir(parents=True, exist_ok=True)
(RAW/'value-lifetime-evidence-v2.json').write_text(json.dumps(result,indent=2)+'\n')
for r in records:
    print(json.dumps(dict(offset=r['offset'],colored=r['colored_slot'],greedy=r['greedy_slot'],llvm=r['llvm_value'],
                         accesses=r['colored_accesses'],lifetime=r['lifetime'] and {k:v for k,v in r['lifetime'].items() if k!='references'})))

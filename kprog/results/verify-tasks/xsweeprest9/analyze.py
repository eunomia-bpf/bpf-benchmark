import collections
import hashlib
import json
import re
import sys
from pathlib import Path

root = Path('/var/tmp/kprog-worktrees/kprog-xsweeprest8')
sys.path.insert(0, str(root / 'kprog'))
import verifier_shaping as v

raw = Path('/workspaces/kprog-raw/xsweeprest9')
intermediates = Path('/var/tmp/kprog-tmp/xsweeprest8/retained-intermediates')
mir = (intermediates / 'trusted_x86.bpf.packed.mir').read_text()
source = (intermediates / 'trusted_x86.bpf.c').read_text().splitlines()
document = next(d for d in mir.split('\n---\n') if 'body:             |' in d)
head, body = document.split('body:             |', 1)
blocks = v.machine_blocks(body)
parents = {n: set() for n in blocks}
for n, block in blocks.items():
    for target in block['successors']:
        parents[target].add(n)
metadata = {int(m[1]): m[2] for m in re.finditer(r'!(\d+) = (!DILocation[^\n]+)', mir)}
native = {}
last = None
for i, line in enumerate(source, 1):
    m = re.search(r'/\* 0x[0-9a-f]+:.*?\*/', line)
    if m:
        last = m[0]
    native[i] = last

def locations(line):
    match = re.search(r'debug-location !(\d+)', line)
    result = []
    while match and int(match[1]) in metadata:
        location = metadata[int(match[1])]
        lineno = int(re.search(r'line: (\d+)', location)[1])
        result.append(dict(metadata=int(match[1]), line=lineno,
                           native_instruction=native.get(lineno)))
        match = re.search(r'inlinedAt: !(\d+)', location)
    return result

def register_definitions(n, end, reg):
    pending, seen, result = [(n, end)], set(), []
    while pending:
        block, stop = pending.pop()
        if (block, stop) in seen:
            continue
        seen.add((block, stop))
        for i in range(stop - 1, -1, -1):
            line = blocks[block]['lines'][i]
            if reg in v.register_effects(line)[1]:
                result.append(dict(block=block, index=i, instruction=line.strip(),
                                   locations=locations(line)))
                break
        else:
            if not parents[block]:
                result.append(dict(block=block, index=-1, instruction='entry live-in', locations=[]))
            pending.extend((p, len(blocks[p]['lines'])) for p in parents[block])
    return sorted(result, key=lambda t: (t['block'], t['index']))

slots = []
for slot in (662, 682):
    sites = []
    events = {n: [] for n in blocks}
    for n, block in blocks.items():
        for i, line in enumerate(block['lines']):
            if not re.search(r'%stack\.' + str(slot) + r'(?!\d)', line):
                continue
            store = re.match(r'\s*STD (?:killed )?\$r(\d+)', line)
            site = dict(block=n, index=i, instruction=line.strip(),
                        operation='store' if line.lstrip().startswith('ST') else 'reload',
                        locations=locations(line))
            if store:
                site['register_definitions'] = register_definitions(n, i, int(store[1]))
            sites.append(site)
            events[n].append(site)
    stores = [s for s in sites if s['operation'] == 'store']
    ids = {(s['block'], s['index']): i for i, s in enumerate(stores)}
    outgoing = dict.fromkeys(blocks, 0)
    queue, queued = collections.deque(blocks), set(blocks)
    while queue:
        n = queue.popleft()
        queued.remove(n)
        value = 0
        for p in parents[n]:
            value |= outgoing[p]
        for event in events[n]:
            if event['operation'] == 'store':
                value = 1 << ids[n, event['index']]
        if value != outgoing[n]:
            outgoing[n] = value
            for target in blocks[n]['successors']:
                if target not in queued:
                    queue.append(target)
                    queued.add(target)
    for n in blocks:
        value = 0
        for p in parents[n]:
            value |= outgoing[p]
        for event in events[n]:
            if event['operation'] == 'store':
                value = 1 << ids[n, event['index']]
            else:
                event['reaching_stores'] = [dict(block=stores[i]['block'], index=stores[i]['index'])
                                            for i in range(value.bit_length()) if value & (1 << i)]
    slots.append(dict(slot=slot, stores=len(stores), reloads=len(sites)-len(stores), sites=sites))

report = dict(request='post-MtIuQx', source_commit='906ebb3f08c99031cfd87e6079ad42990fd9b5b6',
              mir_sha256=hashlib.sha256(mir.encode()).hexdigest(),
              source_sha256=hashlib.sha256('\n'.join(source).encode()).hexdigest(), slots=slots)
(raw / 'instruction-evidence.json').write_text(json.dumps(report, indent=2))
for slot in slots:
    print('slot', slot['slot'], 'stores', slot['stores'], 'reloads', slot['reloads'])
    for store in [s for s in slot['sites'] if s['operation']=='store' and
                  (slot['slot']==682 or s['block']==15)]:
        reloads = [s for s in slot['sites'] if s['operation']=='reload' and
                   dict(block=store['block'], index=store['index']) in s['reaching_stores']]
        print('store', store['block'], store['index'], 'reaches',len(reloads),'reloads')
        for definition in store.get('register_definitions',[])[:2]:
            print('definition', definition)
        print('first reload source chains', [s['locations'] for s in reloads[:2]])

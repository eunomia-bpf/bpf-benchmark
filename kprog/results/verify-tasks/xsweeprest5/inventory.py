"""Record private frame cells and their retained source locations."""
import collections
import json
import pathlib
import re

raw = pathlib.Path('/workspaces/kprog-raw/xsweeprest5')
scratch = pathlib.Path('/var/tmp/kprog-tmp/xsweeprest5')
previous = pathlib.Path('/var/tmp/kprog-tmp/xsweeprest4/retained-intermediates')

def inventory(packed, allocated, source):
    text = packed.read_text()
    docs = text.split('\n---\n')
    document = next(d for d in docs if 'name:            trusted_x86_x86_sim_xdp' in d)
    head, body = document.split('body:             |', 1)
    final = next(d for d in allocated.read_text().split('\n---\n')
                 if 'name:            trusted_x86_x86_sim_xdp' in d)
    frame = final.split('body:             |', 1)[0]
    declaration = r'^  - \{ id: (\d+),.*?\}'
    originals = list(re.finditer(declaration, head, re.M | re.S))
    finals = list(re.finditer(declaration, frame, re.M | re.S))
    metadata = dict(re.findall(r'^\s*!(\d+) = ([^\n]*)', text, re.M))
    c = source.read_text().splitlines()
    refs = collections.defaultdict(list)
    block = None
    for index, line in enumerate(body.splitlines()):
        label = re.match(r'\s*bb\.(\d+)', line)
        if label:
            block = int(label[1])
        for slot in set(map(int, re.findall(r'%stack\.(\d+)', line))):
            refs[slot].append((index, block, line.strip()))

    def location(line):
        debug = re.search(r'debug-location !(\d+)', line)
        if not debug:
            return None
        node = debug[1]
        visited = set()
        while node not in visited:
            visited.add(node)
            data = metadata.get(node, '')
            parent = re.search(r'inlinedAt: !(\d+)', data)
            if not parent:
                break
            node = parent[1]
        number = re.search(r'line: (\d+)', data)
        if not number:
            return dict(debug=int(debug[1]))
        n = int(number[1])
        comments = [l.strip() for l in c[max(0, n - 6):n]
                    if re.search(r'/\* 0x[0-9a-f]+:', l)]
        return dict(debug=int(debug[1]), generated_line=n,
                    native_instruction=comments[-1] if comments else None)

    rows = []
    for ordinal, original in enumerate(originals):
        slot = int(original[1])
        accesses = refs[slot]
        if not accesses:
            continue
        stores = [a for a in accesses if a[2].startswith('ST')]
        reads = [a for a in accesses if not a[2].startswith('ST')]
        allocated_slot = finals[ordinal] if ordinal < len(finals) else None
        offset = re.search(r'offset: (-?\d+)', allocated_slot[0]) if allocated_slot else None
        size = int(re.search(r'size: (\d+)', original[0])[1])
        ir = re.search(r'%ir\.([0-9]+)', ' '.join(a[2] for a in accesses[:4]))
        alloca = re.search(r'^\s*%' + ir[1] + r' = alloca ([^\n]+)', text, re.M) if ir else None
        examples = (stores[:1] + reads[:2])
        rows.append(dict(slot=slot, allocated_slot=int(allocated_slot[1]) if allocated_slot else None,
            size=size, offset=int(offset[1]) if offset else None,
            stores=len(stores), reads=len(reads),
            volatile=any('volatile' in a[2] for a in accesses),
            source_alloca=alloca[0].strip() if alloca else None,
            examples=[dict(mir_line=a[0], block=a[1], instruction=a[2],
                           source=location(a[2])) for a in examples]))
    return dict(frames=list(map(int, re.findall(r'^  stackSize: +(\d+)', final, re.M))),
                objects=rows, declared_bytes=sum(r['size'] for r in rows),
                single_read_slots=[r['slot'] for r in rows if r['reads'] == 1])

tag = inventory(previous / 'trusted_x86.bpf.packed.mir', scratch / 'frame.mir',
                previous / 'trusted_x86.bpf.c')
(raw / 'tag-word-inventory.json').write_text(json.dumps(tag, indent=2))
print('tag-word:', tag['frames'], len(tag['objects']), 'objects;',
      'single-read slots', tag['single_read_slots'])
if (raw / 'copy-layout-complete.json').exists():
    copy = inventory(scratch / 'copy.packed.mir', scratch / 'copy-frame.mir', scratch / 'copy.c')
    (raw / 'copy-tag-inventory.json').write_text(json.dumps(copy, indent=2))
    print('copy-tag:', copy['frames'], len(copy['objects']), 'objects;',
          'single-read slots', copy['single_read_slots'])

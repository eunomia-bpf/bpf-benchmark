"""Record reaching stores and physical register definitions for one retained MIR use."""
from pathlib import Path
import gzip, re, json
root = Path('/workspaces/kprog-raw/xlsframe66')
source = Path('/workspaces/kprog-raw/xlsframe59/direct-byte.mir.gz')
text = gzip.open(source, 'rt').read()
body = text.split('body:             |', 1)[1]
blocks = {int(m[1]): c.splitlines() for c in re.split(r'(?=^  bb\.)', body, flags=re.M)
          if (m := re.match(r'  bb\.(\d+)', c))}
parents = {}
for n, lines in blocks.items():
    successors = next((line for line in lines if 'successors:' in line), '')
    for target in re.findall(r'%bb\.(\d+)', successors):
        parents.setdefault(int(target), []).append(n)
def stores(start, pattern):
    queue = list(parents[start]); seen = set(); found = []
    while queue:
        n = queue.pop()
        if n in seen: continue
        seen.add(n)
        hits = [i for i, line in enumerate(blocks[n]) if re.search(pattern, line)]
        if hits:
            i = hits[-1]
            found.append(dict(block=n, line=i, instruction=blocks[n][i].strip()))
        else:
            queue.extend(parents.get(n, []))
    return dict(visited_blocks=len(seen), writes=found)
def registers(start, position, reg):
    queue = [(start, position, reg)]; seen = set(); found = []
    while queue:
        n, pos, reg = queue.pop()
        if (n, pos, reg) in seen: continue
        seen.add((n, pos, reg))
        for i in range(pos - 1, -1, -1):
            line = blocks[n][i]
            m = re.match(r'\s*\$[rw]' + str(reg) + r' = (.*)', line)
            if not m: continue
            copy = re.match(r'COPY (?:killed )?\$[rw](\d+)', m[1])
            found.append(dict(block=n, line=i, register=reg, instruction=line.strip()))
            if copy: queue.append((n, i, int(copy[1])))
            break
        else:
            queue.extend((p, len(blocks[p]), reg) for p in parents.get(n, []))
    return found
at = next(i for i, line in enumerate(blocks[29658]) if 'STB32 $w3' in line)
mask = next(i for i, line in enumerate(blocks[30111]) if '$w6 = AND_ri_32' in line)
report = dict(request='post-LSEu4v', source_mir=str(source), use_block=30109,
              tag=stores(30109, r'STB32 .*%stack\.2309, 6'),
              payload=stores(30109, r'STD .*%stack\.1295, 0'),
              stored_tag_register=registers(29658, at, 3),
              stored_payload_register=registers(29658, at, 1),
              later_tag_register=registers(30111, mask, 6),
              later_payload_register=registers(30112, 4, 8))
interesting = {29658, 30109, 30110, 30111, 30112}
for field in ['stored_tag_register', 'stored_payload_register', 'later_tag_register', 'later_payload_register']:
    interesting.update(row['block'] for row in report[field])
report['mir_blocks'] = {str(n): blocks[n] for n in sorted(interesting)}
ids = set(re.findall(r'!(\d+)', '\n'.join('\n'.join(blocks[n]) for n in interesting)))
report['metadata'] = {m[1]: m[2] for m in re.finditer(r'^\s*!(\d+) = (.*)', text, re.M) if m[1] in ids}
(root / 'reaching-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print('Reaching tag/payload stores:', len(report['tag']['writes']), len(report['payload']['writes']))
for field in ['later_tag_register', 'later_payload_register']:
    print(field, json.dumps(report[field]))

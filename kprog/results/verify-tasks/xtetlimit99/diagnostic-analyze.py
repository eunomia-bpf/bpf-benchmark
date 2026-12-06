from pathlib import Path
import collections, hashlib, json, re, struct
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/xtetlimit99/diagnostic')
identity = json.loads((R / 'identity.json').read_text())
focus = set(identity['focus'])
counts = collections.Counter()
exact = {n: set() for n in focus}
normalized = {n: set() for n in focus}
values = {n: collections.defaultdict(collections.Counter) for n in focus}
samples = {n: [] for n in focus}
pat = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens = re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
lines = 0
with (R / 'full-state.log').open(errors='replace') as f:
    for line in f:
        lines += 1
        m = pat.match(line)
        if not m:
            continue
        n = int(m[1])
        counts[n] += 1
        if n not in focus:
            continue
        state = line.split(';', 1)[1].strip() if ';' in line else ''
        exact[n].add(hashlib.sha256(state.encode()).hexdigest())
        norm = re.sub(r'\b(id|ref_obj_id)=\d+', r'\1=#', state)
        normalized[n].add(hashlib.sha256(norm.encode()).hexdigest())
        if len(samples[n]) < 12 and state not in samples[n]:
            samples[n].append(state)
        matches = list(tokens.finditer(state))
        for i, token in enumerate(matches):
            value = state[token.end():matches[i+1].start() if i+1 < len(matches) else len(state)].strip()
            values[n][token[1]][value] += 1
mapping = json.loads(Path('/workspaces/kprog-raw/xtetlimit98/instruction-evidence.json').read_text())
records = sorted(mapping['B_to_P'], key=lambda x: x['B'])
with Path(identity['object']).open('rb') as f:
    elf = ELFFile(f)
    code = elf.get_section_by_name('kprobe/trusted').data()
    detail = []
    for n in sorted(focus):
        opcode, regs, offset, immediate = struct.unpack_from('<BBhi', code, 8*n)
        previous = [r for r in records if r['B'] <= n]
        source = previous[-1] if previous else None
        native = [r for r in previous if 'P' in r]
        detail.append(dict(B=n, visits=counts[n], unique_state_annotations=len(exact[n]),
                           unique_state_annotations_without_ids=len(normalized[n]),
                           opcode=opcode, dst=regs & 15, src=regs >> 4, offset=offset,
                           immediate=immediate, nearest_source=source,
                           nearest_native=native[-1] if native else None,
                           values={k: dict(distinct=len(v), most_common=v.most_common(8)) for k,v in values[n].items()},
                           sample_states=samples[n]))
report = identity | dict(log_bytes=(R/'full-state.log').stat().st_size, lines=lines,
                         captured_instruction_visits=sum(counts.values()),
                         distinct_instructions=len(counts), focus_states=detail,
                         hotspots=counts.most_common(12),
                         interpretation='Counts cover the captured log window. Post-instruction annotations and cumulative processing work are distinct measurements.')
(R/'histogram.json').write_text(json.dumps(report, indent=2)+'\n')
(R/'visits.json').write_text(json.dumps(dict(counts))+'\n')
print('captured visits', sum(counts.values()), 'distinct instructions', len(counts))
for row in detail:
    print('B', row['B'], 'visits', row['visits'], 'unique states', row['unique_state_annotations'],
          'without ids', row['unique_state_annotations_without_ids'],
          'nearest native', (row['nearest_native'] or {}).get('P'))

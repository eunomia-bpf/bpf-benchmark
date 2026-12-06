from pathlib import Path
from collections import Counter, defaultdict
import bisect, gzip, json, re, struct, subprocess
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/xtetlimit58')
D = R / 'diagnostic2'
G = Path('/workspaces/kprog-raw/xtetlimit56/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
key = G.name
pat = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
counts = Counter()
instruction = {}
samples = defaultdict(list)
seen = defaultdict(set)
target = set(range(38000, 38061))
log = D / 'full-state.log'
with log.open(errors='replace') as f:
    for line in f:
        m = pat.match(line)
        if m:
            b = int(m[1])
            counts[b] += 1
            instruction.setdefault(b, line.partition(';')[0].strip())
            if b in target:
                state = line.partition(';')[2].strip()
                if state not in seen[b] and len(samples[b]) < 128:
                    seen[b].add(state)
                    samples[b].append(state)

with (G / 'trusted_x86.bpf.o').open('rb') as f:
    elf = ELFFile(f)
    btf = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(offset):
        return strings[offset:strings.index(b'\0', offset)].decode(errors='replace')
    ext = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', ext)
    pos, end = h[3]+h[6], h[3]+h[6]+h[7]
    size = struct.unpack_from('<I', ext, pos)[0]
    pos += 4
    sections = {}
    while pos < end:
        name, count = struct.unpack_from('<II', ext, pos)
        pos += 8
        records = []
        for _ in range(count):
            offset, file, line, column = struct.unpack_from('<IIII', ext, pos)
            pos += size
            records.append(dict(B=offset//8, file=string(file), text=string(line), line=column>>10))
        sections[string(name)] = records
    main = next(s for s in sections if s != '.text')
    base = elf.get_section_by_name(main).data_size//8
    def mapping(b):
        section = '.text' if b >= base else main
        local = b-base if b >= base else b
        rows = sections[section]
        i = bisect.bisect_right([r['B'] for r in rows], local)-1
        return dict(rows[i], B=b, section=section)
    mapped = {str(b): mapping(b) for b in sorted(target | {b for b, _ in counts.most_common(20)})}

tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
differing = {}
for b, states in samples.items():
    values = defaultdict(set)
    for state in states:
        matches = list(tokens.finditer(state))
        for i, m in enumerate(matches):
            values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
    differing[str(b)] = {k: sorted(v) for k, v in values.items() if len(v)>1}

report = dict(diagnostic_only=True, indexed_verdict_unchanged=True, request=key,
              source_commit='21fa46ce4a935b831d8d7f92bf1d59d97e58191e',
              captured_instruction_visits=sum(counts.values()), distinct_instructions=len(counts),
              hottest=[dict(B=b,visits=n,mapping=mapped[str(b)]) for b,n in counts.most_common(20)],
              target={str(b):dict(visits=counts[b],instruction=instruction.get(b),mapping=mapped[str(b)],
                                 sample_states=samples[b],differing=differing.get(str(b),{})) for b in sorted(target)})
(D/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(D/'visits.json').write_text(json.dumps(counts,sort_keys=True)+'\n')
print(json.dumps(dict(captured_visits=report['captured_instruction_visits'],distinct=report['distinct_instructions'],
                     target_visits=counts[38037],hotspots=counts.most_common(8))))

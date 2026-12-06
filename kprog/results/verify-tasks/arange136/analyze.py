from pathlib import Path
from collections import Counter, defaultdict
import sys, re, json, gzip, tarfile, hashlib, struct, bisect
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/arange136')
n = int(sys.argv[1])
suffix, target = [('3JT6pR', 19722), ('fSeJSO', 37661)][n - 1]
key = 'arm64_qemu_corpus_19700101_000003_665543-post-' + suffix
archive = R / f'arange136-{n}-diagnostic-result.tar.gz'
out = R / f'diagnostic-{n}'
out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
    for m in t:
        assert m.isfile() and '/' not in m.name
        with t.extractfile(m) as src, (out / m.name).open('wb') as dst:
            import shutil
            shutil.copyfileobj(src, dst)
identity = json.loads((out / 'identity.json').read_text())
obj = Path('/workspaces/kprog-raw/arange134/gen') / key / 'trusted_arm64.bpf.o'
assert identity['B_sha256'] == hashlib.sha256(obj.read_bytes()).hexdigest()
assert identity['context'] == json.loads((R / f'context-{n}.json').read_text())
pat = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
token = re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts = Counter()
instructions = {}
targets = set(range(target - 18, target + 80))
states = defaultdict(Counter)
values = defaultdict(lambda: defaultdict(Counter))
with gzip.open(out / 'full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        m = pat.match(line)
        if not m:
            continue
        b = int(m[1])
        counts[b] += 1
        instructions.setdefault(b, m[3].split(';')[0].strip())
        if b not in targets or ';' not in line:
            continue
        state = re.sub(r'\bid=\d+', 'id=*', line.split(';', 1)[1].strip())
        states[b][state] += 1
        matches = list(token.finditer(state))
        for i, match in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(state)
            values[b][match[1]][state[match.end():end].strip()] += 1
with obj.open('rb') as f:
    elf = ELFFile(f)
    labels = []
    for cu in elf.get_dwarf_info().iter_CUs():
        for die in cu.iter_DIEs():
            if die.tag != 'DW_TAG_label' or 'DW_AT_name' not in die.attributes:
                continue
            name = die.attributes['DW_AT_name'].value.decode()
            match = re.fullmatch(r'arm64_l_([0-9a-f]+)(?:_.*)?', name)
            if match and 'DW_AT_decl_line' in die.attributes:
                labels.append((die.attributes['DW_AT_decl_line'].value,
                               '0x' + match[1], name))
    labels.sort()
    btf = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[h[3] + h[6]:h[3] + h[6] + h[7]]
    def st(i):
        return strings[i:strings.index(b'\0', i)].decode(errors='replace')
    ext = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', ext)
    pos, end = h[3] + h[6], h[3] + h[6] + h[7]
    size = struct.unpack_from('<I', ext, pos)[0]
    pos += 4
    source = []
    while pos < end:
        name, num = struct.unpack_from('<II', ext, pos)
        pos += 8
        for _ in range(num):
            off, fn, ln, lc = struct.unpack_from('<IIII', ext, pos)
            pos += size
            if st(name) == 'kprobe/trusted':
                source.append(dict(B=off // 8, file=st(fn), text=st(ln), line=lc >> 10))
def describe(b):
    ix = bisect.bisect_right([x['B'] for x in source], b) - 1
    result = dict(B=b, visits=counts[b], instruction=instructions[b],
                  source=source[ix] if ix >= 0 else None)
    if ix >= 0 and source[ix]['file'].endswith('.bpf.c'):
        j = bisect.bisect_right([x[0] for x in labels], source[ix]['line']) - 1
        if j >= 0:
            result['native'] = dict(P=labels[j][1], label=labels[j][2],
                                    label_line=labels[j][0])
    return result
report = dict(request=key, source_commit=identity['source_commit'],
              diagnostic_only=True, indexed_verdict_unchanged=True,
              captured_instruction_visits=sum(counts.values()),
              distinct_instructions=len(counts),
              top=[describe(b) for b, c in counts.most_common(12)],
              target=target, neighborhood=[])
for b in sorted(targets & counts.keys()):
    item = describe(b)
    item['distinct_normalized_states'] = len(states[b])
    item['tokens'] = {k: dict(distinct=len(v), counts=dict(v.most_common(128)))
                      for k, v in values[b].items()}
    item['state_examples'] = [s for s, c in states[b].most_common(3)]
    report['neighborhood'].append(item)
(R / f'histogram-{n}.json').write_text(json.dumps(report, indent=2) + '\n')
(R / f'analyzed-{n}.done').write_text('complete\n')
print(key, 'visits', report['captured_instruction_visits'],
      'distinct instructions', report['distinct_instructions'])
for item in report['neighborhood']:
    if item['B'] in range(target - 4, target + 5):
        print('B' + str(item['B']), 'visits', item['visits'],
              'states', item['distinct_normalized_states'],
              'token variants', {k: v['distinct'] for k, v in item['tokens'].items()})

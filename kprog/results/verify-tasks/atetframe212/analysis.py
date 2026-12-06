from pathlib import Path
import bisect, collections, gzip, hashlib, json, re, struct, subprocess
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/atetframe212')
PREV = Path('/workspaces/kprog-raw/atetframe210')
obj = next((PREV / 'gen').glob('*/trusted_arm64.bpf.o'))
log = next((PREV / 'results/atetframe210-001').glob('*.log.gz'))
counts = collections.Counter()
samples = collections.defaultdict(list)
states = collections.defaultdict(set)
instructions = {}
last = collections.deque(maxlen=14)
decoded = 0
with gzip.open(log, 'rt', errors='replace') as f:
    for line in f:
        decoded += len(line)
        last.append(line.rstrip())
        m = re.match(r'^(\d+): \(([a-f0-9]{2})\) (.*)', line)
        if m:
            n = int(m[1])
            counts[n] += 1
            instructions.setdefault(n, line.strip().split(';')[0].strip())
            if len(samples[n]) < 3:
                samples[n].append(line.rstrip())
            if n in (126136, 126143, 231568):
                states[n].add(line.rstrip())
        if 'Processed 16777217' in line:
            refusal_context = list(last)
with obj.open('rb') as f:
    elf = ELFFile(f)
    b = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(i):
        return strings[i:strings.index(b'\0', i)].decode()
    x = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', x)
    p = h[3]+h[6]
    end = p+h[7]
    size = struct.unpack_from('<I', x, p)[0]
    p += 4
    rows = []
    while p < end:
        name, n = struct.unpack_from('<II', x, p)
        p += 8
        for _ in range(n):
            off, fn, line, lc = struct.unpack_from('<IIII', x, p)
            p += size
            if string(name) == 'kprobe/trusted':
                rows.append(dict(B=off//8, file=string(fn), line=lc>>10,
                                 column=lc&1023, source=string(line)))
    rows.sort(key=lambda r: r['B'])
    positions = [r['B'] for r in rows]
    bytecode = list(struct.iter_unpack('<BBhi', elf.get_section_by_name('kprobe/trusted').data()))
anchors = json.loads((PREV/'source-line-anchors.json').read_text())['anchors']
native_positions = sorted(map(int, anchors))
def location(target):
    row = dict(rows[bisect.bisect_right(positions, target)-1])
    if row['file'].endswith('trusted_arm64.bpf.c'):
        row['native_anchor'] = anchors[str(native_positions[bisect.bisect_right(native_positions, row['line'])-1])]
    return row
targets = [126136,126143,231568]
def register_values(lines, register):
    values = set()
    for line in lines:
        m = re.search(r'\b'+register+r'=(\d+)\b', line)
        if m:
            values.add(int(m[1]))
    return sorted(values)
proof = obj.with_name('trusted_arm64.proof.o')
native = subprocess.check_output(['llvm-objdump-18','-d',str(proof)],text=True).splitlines()
native_excerpt = []
for line in native:
    m = re.match(r'^\s*([0-9a-f]+):',line)
    if m and (0x590 <= int(m[1],16) <= 0x59c or 0x1768 <= int(m[1],16) <= 0x1774 or 0x1980 <= int(m[1],16) <= 0x19ac):
        native_excerpt.append(line)
report = dict(request='post-BZEDvA', source_commit='e15887d196cd9c13a3fbf73867784e1094d76e8d',
              verification_commit='c65d03ba6587a59916d4e33853e8757c12664b10',
              object=str(obj), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
              retained_log=str(log), retained_log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
              verdict='refused', processed=16777217, first_refusal_B=231568,
              direct_frame_bytes=504, decoded_log_bytes=decoded,
              captured_instruction_visits=sum(counts.values()), distinct_instructions=len(counts),
              log_scope='Retained ordinary log only; histogram describes its captured records.',
              native_excerpt=native_excerpt,
              refusal_context=refusal_context,
              top=[dict(B=n, visits=c, instruction=instructions[n], source=location(n)) for n,c in counts.most_common(12)],
              targets=[dict(B=n,visits=counts[n],instruction=instructions.get(n),
                            source=location(n),samples=samples[n],distinct_captured_states=sorted(states[n]),
                            captured_R2_values=register_values(states[n],'R2'),
                            encoded_instruction=list(bytecode[n])) for n in targets])
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('post-BZEDvA: refused at B231568, processed=16777217, stack=504')
print('Captured visits:', sum(counts.values()), 'distinct instructions:', len(counts))
for t in report['targets']:
    print('B'+str(t['B']), 'visits='+str(t['visits']), t['source'].get('native_anchor'), t['instruction'])

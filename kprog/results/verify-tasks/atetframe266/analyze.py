import bisect, collections, gzip, hashlib, json, re, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/atetframe266')
O = Path('/workspaces/kprog-raw/atetframe264')
rec = json.loads((O / 'load-results.json').read_text())[0]
source = Path('/var/tmp/kprog-tmp/atetframe257/retained.c').read_text().splitlines()
ops = {}; current = {}
for i, line in enumerate(source, 1):
    m = re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/', line)
    if m: current = dict(P=m[1], native=m[2])
    ops[i] = current
with open(rec['B'], 'rb') as f:
    elf = ELFFile(f)
    b = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def st(i): return strings[i:strings.index(b'\0', i)].decode(errors='replace')
    x = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', x)
    p = h[3]+h[6]; end = p+h[7]
    size = struct.unpack_from('<I', x, p)[0]; p += 4
    sections = {}
    while p < end:
        name, num = struct.unpack_from('<II', x, p); p += 8
        rows = []
        for _ in range(num):
            off, file, line, col = struct.unpack_from('<IIII', x, p); p += size
            row = dict(B=off//8, file=st(file), text=st(line), line=col>>10)
            if row['file'].endswith('.c') and 0 < row['line'] <= len(source):
                row['retained_source_text_matches'] = row['text'] == source[row['line']-1]
                if row['retained_source_text_matches']: row.update(ops[row['line']])
            rows.append(row)
        sections[st(name)] = rows
    main = elf.get_section_by_name('kprobe/trusted').data()
rows = sections['kprobe/trusted']; starts = [r['B'] for r in rows]
def loc(n): return rows[bisect.bisect_right(starts, n)-1]
counts = collections.Counter(); pcounts = collections.Counter(); observations = {}
samples = collections.defaultdict(list); tail = collections.deque(maxlen=12)
insn = re.compile(r'^(\d+): \(')
checkpoints = collections.deque(maxlen=8)
last_n = None; processed = None; stack = None; refusal = None
with gzip.open(O/'results/atetframe264-001/full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        line = line.rstrip(); tail.append(line)
        m = insn.match(line)
        if m:
            n = int(m[1]); last_n = n; counts[n] += 1
            pcounts[loc(n).get('P', 'unmapped')] += 1
            observations[n] = line
            if len(samples[n]) < 4 and line not in samples[n]: samples[n].append(line)
        if line.startswith('from ') and ' to 18481' in line: checkpoints.append(line)
        if line.startswith('BPF program is too large.'): refusal = dict(B=last_n, message=line)
        m = re.match(r'processed (\d+) insns', line)
        if m: processed = int(m[1])
        m = re.match(r'stack depth (\d+)', line)
        if m: stack = int(m[1])
assert refusal and processed and stack
first = refusal['B']; refusal['location'] = loc(first)
selected = sorted(set(range(first-6, first+4)) | {n for n,c in counts.most_common(8)})
evidence = []
for n in selected:
    if n*8+8 > len(main): continue
    op, regs, off, imm = struct.unpack_from('<BBhi', main, n*8)
    evidence.append(dict(B=n, opcode=hex(op), dst=regs&15, src=regs>>4, offset=off,
                         immediate=imm, location=loc(n), visits=counts[n],
                         last_observation=observations.get(n), samples=samples[n]))
report = dict(request=rec['key'], source_commit=rec['source_commit'],
              verify_commit=rec['verify_commit'], B=rec['B'],
              B_sha256=hashlib.sha256(Path(rec['B']).read_bytes()).hexdigest(),
              verdict=rec['status'], processed=processed, stack_bytes=stack,
              first_refusal=refusal, captured_instruction_visits=sum(counts.values()),
              distinct_instructions=len(counts), top_native_visits=pcounts.most_common(10),
              top_instructions=counts.most_common(10), instruction_evidence=evidence,
              last_helper_checkpoints=list(checkpoints), last_lines=list(tail),
              mapping_basis='Candidate BTF locations and line text matched to retained atetframe257 generated C; native proof instructions are checked separately.')
(R/'instruction-evidence.json').write_text(json.dumps(report, indent=2)+'\n')
print('verdict',rec['status'],'processed',processed,'first B',first,'P',refusal['location'].get('P'),'stack',stack)
print('top native visits',pcounts.most_common(5))
print('top B visits',counts.most_common(5))

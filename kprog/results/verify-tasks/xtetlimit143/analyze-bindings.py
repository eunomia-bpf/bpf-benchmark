import bisect, collections, csv, gzip, json, re, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/xtetlimit143')
M = json.loads((R/'native-btf-map.json').read_text())
HEADS = json.loads((R/'candidate-head-B.json').read_text())
OBJ = Path('/workspaces/kprog-raw/xtetlimit142/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with OBJ.open('rb') as f:
    elf = ELFFile(f)
    code = elf.get_section_by_name('kprobe/trusted').data() + elf.get_section_by_name('.text').data()
ins = [struct.unpack_from('<BBhi', code, n) for n in range(0, len(code), 8)]
fullstack = ((1 << 512)-1) << 11
fullregs = (1 << 11)-1
def stackmask(offset, size):
    assert -512 <= offset < 0 and offset+size <= 0
    return ((1 << size)-1) << (11+512+offset)
def bit(n): return 1 << n
facts = []
for i, (op, regs, off, imm) in enumerate(ins):
    dst, src, cl, kind = regs & 15, regs >> 4, op & 7, op & 0xf0
    reads = writes = 0; succ = [i+1]
    if cl in (4, 7):
        writes |= bit(dst)
        if kind != 0xb0: reads |= bit(dst)
        if op & 8: reads |= bit(src)
    elif cl == 1:
        reads |= bit(src); writes |= bit(dst)
        reads |= stackmask(off, {0:4, 8:2, 16:1, 24:8}[op & 24]) if src == 10 else fullstack
    elif cl in (2, 3):
        reads |= bit(dst)
        if cl == 3: reads |= bit(src)
        if dst == 10 and op & 0xe0 != 0xc0:
            writes |= stackmask(off, {0:4, 8:2, 16:1, 24:8}[op & 24])
        elif op & 0xe0 == 0xc0:
            reads |= fullstack
    elif cl in (5, 6):
        if kind == 0x90: reads |= bit(0); succ = []
        elif kind == 0x80:
            reads |= fullregs | fullstack
            writes |= sum(bit(n) for n in range(6))
        elif kind == 0: succ = [i+1+off]
        else:
            reads |= bit(dst)
            if op & 8: reads |= bit(src)
            succ.append(i+1+off)
    elif op == 0x18: writes |= bit(dst); succ = [i+2]
    else: reads |= fullregs | fullstack
    facts.append((reads, writes, [n for n in succ if 0 <= n < len(ins)]))
live = [0]*len(ins)
for iteration in range(10000):
    changed = False
    for i in range(len(ins)-1, -1, -1):
        reads, writes, succ = facts[i]; out = 0
        for n in succ: out |= live[n]
        value = reads | (out & ~writes)
        if live[i] != value: live[i] = value; changed = True
    if not changed: break
else: raise RuntimeError('liveness did not converge')
records = M['B_to_P']; indices = [x['B'] for x in records]
def witness(start, mask, direct_only=False):
    todo = collections.deque([(start,mask)]); seen = set()
    while todo:
        n, remaining = todo.popleft()
        if (n,remaining) in seen: continue
        seen.add((n,remaining)); reads, writes, succ = facts[n]
        if reads & remaining:
            row = records[max(0,bisect.bisect_right(indices,n)-1)]
            op, regs, off, imm = ins[n]
            direct = ((remaining < 1 << 11 and op != 0x85) or (op & 7 == 1 and regs >> 4 == 10 and bool(stackmask(off,{0:4,8:2,16:1,24:8}[op & 24]) & remaining)))
            if direct or not direct_only:
                return dict(B=n, P=row.get('P'), source=row['text'], exact=row.get('exact_line_text_match',False),direct_binding_read=direct,kind='direct read' if direct else 'conservative alias or call boundary')
        remaining &= ~writes
        if remaining: todo.extend((next_n,remaining) for next_n in succ)
    return None
bindings = {b: collections.defaultdict(collections.Counter) for b in HEADS.values()}
snapshots = collections.Counter(); signatures = collections.defaultdict(set)
with gzip.open(R/'diagnostic/full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        m = re.match(r'^(?:from \d+ to )?(\d+): (R\d+=.*)',line)
        if not m or int(m[1]) not in bindings: continue
        b = int(m[1]); ids = {}
        def rename(m):
            ids.setdefault(m[1],len(ids)+1)
            return 'id='+str(ids[m[1]])
        state = re.sub(r'(?<!\w)id=(\d+)',rename,m[2].strip())
        snapshots[b] += 1; signatures[b].add(state)
        fields=list(re.finditer(r'(?<!\S)(R\d+|fp-\d+)=',state))
        for n, field in enumerate(fields):
            value=state[field.end():fields[n+1].start() if n+1<len(fields) else len(state)].strip()
            bindings[b][field[1]][value] += 1
rows = []
for p, b in HEADS.items():
    differing = []
    for key, vals in bindings[b].items():
        if len(vals) <= 1: continue
        mask = bit(int(key[1:])) if key.startswith('R') else stackmask(int(key[2:]),8)
        idless={re.sub(r'(?<!\w)id=\d+,?', '',v) for v in vals}
        differing.append(dict(binding=key, distinct=len(vals), distinct_without_identity_numbers=len(idless),samples=vals.most_common(4),
            dead_in_generated_CFG=not bool(mask & live[b]), first_read=witness(b,mask),direct_read_witness=witness(b,mask,direct_only=True)))
    rows.append(dict(P=p,B=b,snapshots=snapshots[b],signatures=len(signatures[b]),varying=differing))
output = dict(source_commit=M['source_commit'],B_sha256=M['B_sha256'],liveness_iterations=iteration+1,
    liveness_policy='Byte-granular direct-frame accesses; all frame bytes observed at calls and indirect loads; all registers observed at calls. Dead means no possible read before overwrite under this conservative CFG.',heads=rows)
(R/'binding-analysis.json').write_text(json.dumps(output,indent=2)+'\n')
for row in rows:
    print(row['P'], 'signatures', row['signatures'], 'varying',[(v['binding'],v['distinct'],'dead' if v['dead_in_generated_CFG'] else 'live') for v in row['varying']])

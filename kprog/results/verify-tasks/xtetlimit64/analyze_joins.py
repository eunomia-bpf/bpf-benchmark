from pathlib import Path
import collections, gzip, hashlib, json, re, struct
from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/xtetlimit64')
CAP = Path('/workspaces/kprog-raw/xtetlimit61/diagnostic')
OBJ = Path('/workspaces/kprog-raw/xtetlimit59/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with OBJ.open('rb') as f:
    elf = ELFFile(f)
    data = elf.get_section_by_name('kprobe/trusted').data()
ops = [struct.unpack_from('<BBhi', data, i) for i in range(0, len(data), 8)]
def successors(n):
    op, regs, off, imm = ops[n]
    if op == 0x18: return [n+2]
    if op in (0x05, 0x06): return [n+1+off]
    if op == 0x95: return []
    if op & 7 in (5,6) and op & 0xf0 not in (0x80,0x90):
        return [n+1, n+1+off]
    return [n+1]

instpat = re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
statepat = re.compile(r'^(\d+): (R\d|frame\d)')
regpat = re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
anchors = [29998, 30037, 30468, 30494]
branches = [29968, 29984, 29997, 30006, 30467, 30471, 30481, 30511, 30513, 33226]
visits = collections.Counter()
texts = {}
edges = collections.Counter()
gaps = collections.Counter()
records = collections.defaultdict(list)
fragments = collections.Counter()
last = None
with gzip.open(CAP/'full-state.log.gz', 'rt', errors='replace') as f:
    for line in f:
        m = instpat.match(line)
        if m:
            n = int(m[1]); visits[n] += 1
            if last in branches:
                (edges if n in successors(last) else gaps)[(last,n)] += 1
            last = n
            if n in branches: texts.setdefault(n, line.split(';')[0].strip())
            continue
        m = statepat.match(line)
        if not m: continue
        n = int(m[1])
        if n not in anchors: continue
        s = line.split(': ',1)[1].strip()
        matches = list(regpat.finditer(s))
        row = {m[1].removesuffix('_w'):s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip() for i,m in enumerate(matches)}
        if not all('fp-'+str(off) in row for off in (16,24,32)):
            fragments[n] += 1; continue
        records[n].append(row)

def normalized(value):
    return re.sub(r'\b(?:id|ref_obj_id)=\d+,?', '', value)
def key(row, fields):
    return tuple((k, normalized(row.get(k, '<absent>'))) for k in fields)
report = {
    'task':'xtetlimit64', 'request':'post-13aOPX',
    'source_commit':'3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7',
    'capture':str(CAP/'full-state.log.gz'),
    'capture_sha256':hashlib.sha256((CAP/'full-state.log.gz').read_bytes()).hexdigest(),
    'B_sha256':hashlib.sha256(OBJ.read_bytes()).hexdigest(),
    'scope':'Retained partial diagnostic buffer. Instruction visits, full-state records and fragments are separate counts. Consecutive records count an edge only when the second instruction is a static successor. Identity-normalized signatures describe shapes, not semantic equivalence or checker state equality.',
    'capture_instruction_visits':sum(visits.values()),
    'branches':[], 'anchors':[]
}
mapping = json.loads((CAP/'source-map.json').read_text())
for n in branches:
    src = max((r for r in mapping if r['B']<=n),key=lambda r:r['B'])
    report['branches'].append({'B':n, 'visits':visits[n], 'instruction':texts.get(n),
        'static_successors':successors(n),
        'observed_contiguous_edges':{str(to):edges[(n,to)] for to in successors(n)},
        'noncontiguous_next_records':sum(v for (frm,to),v in gaps.items() if frm==n),
        'source':{'line':src['line'],'text':src['text']}})

tags = ['fp-16','fp-24','fp-32']
caches = ['fp-96','fp-104']
for n in anchors:
    rows = records[n]
    fields = sorted(set().union(*(r.keys() for r in rows)))
    variants = {k:collections.Counter(normalized(r.get(k,'<absent>')) for r in rows) for k in fields}
    varying = {k:dict(v) for k,v in variants.items() if len(v)>1}
    fixed_tags = {k:dict(variants[k]) for k in tags}
    register_spills = {k:dict(variants[k]) for k in ['fp-344','fp-416','fp-448','fp-488']}
    all_shapes = collections.Counter(key(r,fields) for r in rows)
    cache_shapes = collections.Counter(key(r,caches) for r in rows)
    other_fields = [k for k in fields if k not in caches]
    joint = collections.Counter((key(r,caches),key(r,other_fields)) for r in rows)
    others = collections.Counter(key(r,other_fields) for r in rows)
    grouped_cache = collections.defaultdict(set)
    for r in rows: grouped_cache[key(r,other_fields)].add(key(r,caches))
    by_loop = []
    for loop in sorted({r.get('R8','<absent>') for r in rows}):
        subset = [r for r in rows if r.get('R8','<absent>') == loop]
        low = {key(r,['fp-96']) for r in subset}
        high = {key(r,['fp-104']) for r in subset}
        pairs = {key(r,caches) for r in subset}
        by_loop.append({'R8':loop,'records':len(subset),
            'cache96_shapes':len(low),'cache104_shapes':len(high),
            'cache_pair_shapes':len(pairs),
            'equals_cartesian_product':len(pairs)==len(low)*len(high)})
    report['anchors'].append({'B':n,'visits':visits[n],
        'full_state_records':len(rows),'partial_state_records':fragments[n],
        'identity_normalized_full_shapes':len(all_shapes),
        'packed_stack_tags':fixed_tags,'tag_joint_shapes':len({key(r,tags) for r in rows}),
        'selected_register_spills':register_spills,
        'cache_pair_shapes':len(cache_shapes),'other_field_shapes':len(others),
        'joint_shapes':len(joint),
        'max_cache_shapes_per_equal_other_fields':max(map(len,grouped_cache.values()),default=0),
        'by_loop_index':by_loop,
        'varying_fields':varying,
        'samples':rows[:2]})

report['observed_helper_calls_in_B29963_B30518'] = [
    {'B':n,'helper_id':op[3],'visits':visits[n]}
    for n,op in enumerate(ops) if 29963<=n<=30518 and op[0]==0x85 and op[1]>>4==0 and visits[n]
]

native = {}
nativepat = re.compile(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*([a-z][a-z0-9]*)\s*(.*)$')
for line in Path('/workspaces/kprog-raw/xtetlimit63/native-disassembly.txt').read_text().splitlines():
    m = nativepat.match(line)
    if m: native[int(m[1],16)] = (m[2],m[3].strip())
pcs = sorted(native); nextpc = dict(zip(pcs,pcs[1:]))
paths = []
def walk(pc, path):
    path = path+[pc]
    if pc in (0x1d5e,0x1f31,0x2137):
        paths.append({'stop':hex(pc),'path':[hex(p) for p in path]}); return
    assert pc not in path[:-1], 'unexpected cycle in prefix'
    op,args = native[pc]
    if op.startswith('j'):
        target = re.match(r'([0-9a-f]+)\s+<',args)
        assert target
        walk(int(target[1],16),path)
        if op=='jmp': return
    assert not op.startswith(('call','ret')), 'prefix crosses call or return'
    walk(nextpc[pc],path)
walk(0x1d34,[])
report['native_prefix'] = {'start':'0x1d34',
    'stop_scope':'Stop at loop exit 0x2137, bit-0 branch region 0x1d5e, or identifier load 0x1f31. Paths are CFG prefixes, not complete dynamic paths or evidence of independent branch feasibility.',
    'paths':paths,'path_count_by_stop':dict(collections.Counter(p['stop'] for p in paths)),
    'join_value_difference':'Both 0x1d5e and 0x1f31 join the indexed 32-bit load into r12d at 0x1f23 with r12d=0 at 0x1d51. Those values are source data, not alternative metadata encodings.'}

identity = json.loads(Path('/workspaces/kprog-raw/xtetlimit59/identity.json').read_text())
wt = Path('/var/tmp/kprog-worktrees/kprog-xtetlimit64')
hash_record = Path(__file__).parent/'restored-source-hashes.json'
if wt.exists():
    source_hashes = {p:hashlib.sha256((wt/p).read_bytes()).hexdigest()
                     for p in identity['source_files_sha256'] if p!='kprog/docs/freeze-open.tsv'}
    hash_record.write_text(json.dumps(source_hashes,indent=2)+'\n')
else:
    source_hashes = json.loads(hash_record.read_text())
assert source_hashes == {p:h for p,h in identity['source_files_sha256'].items()
                         if p!='kprog/docs/freeze-open.tsv'}
report['restored_source_sha256'] = source_hashes
assert report['B_sha256']=='6c61a2b0e2a6f0b20eb4185dbcececcdf3360d8736ff3cb2e48488f1b50bef05'
assert report['capture_instruction_visits']==450553
for a in report['anchors']:
    assert a['tag_joint_shapes']==1
    assert [x['cache_pair_shapes'] for x in sorted(a['by_loop_index'],key=lambda x:int(x['R8']))]==[2,6,18,54]
assert report['native_prefix']['path_count_by_stop']=={'0x2137':1,'0x1d5e':2,'0x1f31':2}
report['validation'] = 'Retained B digest, seven restored source digests, 450553 capture visits, one packed-tag shape per anchor, cache progression 2/6/18/54 at all four anchors, and five native CFG prefixes checked.'

(RAW/'join-alternatives.json').write_text(json.dumps(report,indent=2)+'\n')
print('capture visits',sum(visits.values()))
for a in report['anchors']:
    print('B',a['B'],'visits',a['visits'],'full',a['full_state_records'],
          'tag shapes',a['tag_joint_shapes'],'full shapes',a['identity_normalized_full_shapes'],
          'cache',a['cache_pair_shapes'],'others',a['other_field_shapes'])
for b in report['branches']:
    print('branch',b['B'],'visits',b['visits'],'edges',b['observed_contiguous_edges'],
          'gaps',b['noncontiguous_next_records'])

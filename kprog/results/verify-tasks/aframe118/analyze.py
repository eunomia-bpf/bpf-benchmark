from pathlib import Path
import collections, re, gzip, tarfile, json, struct, bisect, hashlib
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/aframe118')
A = R / 'aframe118-diagnostic-result.tar.gz'
out = R / 'diagnostic'
out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
    for m in t:
        assert m.isfile() and '/' not in m.name
        p = out / m.name
        with t.extractfile(m) as src, p.open('wb') as dst:
            import shutil
            shutil.copyfileobj(src, dst)
obj = Path('/workspaces/kprog-raw/aframe116/gen-combined/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
identity = json.loads((out / 'identity.json').read_text())
assert identity['B_sha256'] == hashlib.sha256(obj.read_bytes()).hexdigest()
assert identity['diagnostic'] and identity['indexed_verdict_unchanged']
sections = {}
with obj.open('rb') as f:
    e = ELFFile(f)
    b = e.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def st(n):
        return strings[n:strings.index(0,n)].decode(errors='replace')
    ext = e.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII',ext)
    off, end = h[3]+h[6], h[3]+h[6]+h[7]
    size = struct.unpack_from('<I',ext,off)[0]
    off += 4
    while off < end:
        section,n = struct.unpack_from('<II',ext,off)
        off += 8
        rows = []
        for _ in range(n):
            ins,file,line,col = struct.unpack_from('<IIII',ext,off)
            off += size
            rows.append(dict(B=ins//8,file=st(file),text=st(line),line=col>>10))
        sections[st(section)] = rows
    main = 'kprobe/trusted'
    base = e.get_section_by_name(main).data_size//8
starts = {k:[r['B'] for r in v] for k,v in sections.items()}
def mapping(n):
    section = '.text' if n >= base else main
    idx = n-base if n >= base else n
    q = bisect.bisect_right(starts[section],idx)-1
    return dict(sections[section][q],section=section) if q>=0 else {}
counts = collections.Counter()
inst = {}
pat = re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
log = out/'full-state.log.gz'
with gzip.open(log,'rt',errors='replace') as f:
    for l in f:
        m = pat.match(l)
        if m:
            n = int(m[1])
            counts[n] += 1
            inst.setdefault(n,l.strip().split(';')[0].strip())
regions = {'store_P0x3318':(10818,11050),'preceding_copy_tail':(10300,10818),'helper':(base,10**9)}
selected = {n for n,_ in counts.most_common(24)} | set(range(10866,10876))
for a,b in regions.values():
    selected.update(n for n,_ in collections.Counter({n:c for n,c in counts.items() if a<=n<b}).most_common(8))
# Header line records expose expanded fill and copy regions when available.
for n,c in counts.items():
    m = mapping(n)
    if 'verifier_range_shaping.h' in m.get('file','') and c>=100:
        selected.add(n)
selected = set(sorted(selected,key=lambda n:counts[n],reverse=True)[:100]) | set(range(10866,10876))
tokens = re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
values = {n:collections.defaultdict(set) for n in selected}
samples = {n:[] for n in selected}
cap = 256
with gzip.open(log,'rt',errors='replace') as f:
    for l in f:
        m=pat.match(l)
        if not m or int(m[1]) not in selected:
            continue
        n=int(m[1])
        state=l.split(';',1)[1].strip() if ';' in l else ''
        if state and len(samples[n])<8 and state not in samples[n]:
            samples[n].append(state)
        ms=list(tokens.finditer(state))
        for i,m in enumerate(ms):
            v=state[m.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()
            if len(values[n][m[1]])<cap:
                values[n][m[1]].add(v)
report = dict(diagnostic_only=True,indexed_verdict_unchanged=True,identity=identity,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),dimension_value_cap=cap,regions={},top=[])
for name,(a,b) in regions.items():
    report['regions'][name]={'visits':sum(c for n,c in counts.items() if a<=n<b),'top':counts.__class__({n:c for n,c in counts.items() if a<=n<b}).most_common(8)}
for n in sorted(selected,key=lambda n:(-counts[n],n)):
    dims={k:{'count_up_to_cap':len(v),'cap_reached':len(v)>=cap,'values':sorted(v)} for k,v in values[n].items() if len(v)>1}
    report['top'].append(dict(B=n,visits=counts[n],instruction=inst.get(n),source=mapping(n),differing=dims,sample_states=samples[n]))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
with (R/'instruction-counts.tsv').open('w') as f:
    f.write('B\tvisits\tinstruction\n')
    for n,c in counts.most_common():
        f.write(f'{n}\t{c}\t{inst[n]}\n')
summary={k:report[k] for k in ['diagnostic_only','indexed_verdict_unchanged','captured_instruction_visits','distinct_instructions','regions']}
summary['top']=[dict(B=v['B'],visits=v['visits'],source=v['source'],dimensions={k:x['count_up_to_cap'] for k,x in v['differing'].items()}) for v in report['top'][:12]]
summary['B10871']=next(v for v in report['top'] if v['B']==10871)
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('captured instruction visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'])
for v in summary['top'][:6]:
    print('B',v['B'],'visits',v['visits'],'dimensions',v['dimensions'])
print('B10871 visits',summary['B10871']['visits'])

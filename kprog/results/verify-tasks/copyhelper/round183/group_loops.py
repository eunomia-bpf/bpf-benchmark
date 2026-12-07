import bisect,collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/copyhelper183');O=Path('/workspaces/kprog-raw/copyhelper182');KEY='x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
with (Path('/workspaces/kprog-raw/copyhelper180/gen')/KEY/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()
counts={int(b):n for b,n in json.loads(gzip.open(O/'instruction-counts.json.gz','rt').read()).items()};heads={}
for at in range(len(code)//8):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,at*8)
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0:heads.setdefault(at+1+off,[]).append(at)
loops={h:{'head':h,'backedges':ends,'end':max(ends),'visits':0,'head_visits':counts.get(h,0),'incoming_records':0,'predecessors':collections.Counter(),'register_shapes':collections.defaultdict(collections.Counter),'examples':[]} for h,ends in heads.items()}
for b,n in counts.items():
 spans=[h for h,g in loops.items() if h<=b<=g['end']]
 if spans:loops[min(spans,key=lambda h:loops[h]['end']-h)]['visits']+=n
btf=json.loads((O/'btf.json').read_text());keys=[x['B'] for x in btf]
for h,g in loops.items():
 k=bisect.bisect_right(keys,h)-1;g['source']=btf[k] if k>=0 else None
pat=re.compile(r'^from (\d+) to (\d+): (.*)');reg=re.compile(r'(?:^| )(R\d+(?:_[wD])?|fp-\d+)=')
for line in gzip.open(O/'diagnostic/full-state.log.gz','rt',errors='replace'):
 m=pat.match(line)
 if not m or int(m[2]) not in loops:continue
 g=loops[int(m[2])];g['incoming_records']+=1;g['predecessors'][int(m[1])]+=1
 matches=list(reg.finditer(m[3]));shape={x[1]:re.sub(r'id=\d+,?', '',m[3][x.end():matches[i+1].start() if i+1<len(matches) else len(m[3])].strip()) for i,x in enumerate(matches)}
 for k,v in shape.items():g['register_shapes'][k][v]+=1
 if len(g['examples'])<3 and shape not in g['examples']:g['examples'].append(shape)
rows=sorted(loops.values(),key=lambda x:-x['visits'])
for g in rows:g['register_shapes']={k:{'distinct':len(v),'top':v.most_common(4)} for k,v in g['register_shapes'].items()}
report={'source_commit':'b133a4dbd3b7fd37a7e437e19fc6375bd39ad39b','request':'post-fg2gAp','visit_basis':'Whole-run counters; instruction assigned to smallest enclosing backward-branch interval.','incoming_basis':'Retained rotating state-log tail; identifiers normalized; missing heads have zero captured records.','loops':rows}
with gzip.open(R/'loop-head-evidence.json.gz','wt') as f:json.dump(report,f)
for g in rows[:5]:print(json.dumps({'head':g['head'],'visits':g['visits'],'head_visits':g['head_visits'],'incoming_records':g['incoming_records'],'varying_cells':sum(v['distinct']>1 for v in g['register_shapes'].values())}))

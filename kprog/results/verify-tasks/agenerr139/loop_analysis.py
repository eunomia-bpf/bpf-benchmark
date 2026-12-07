from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,gzip,collections,re,hashlib
R=Path('/workspaces/kprog-raw/agenerr139')
m=json.load(gzip.open('/workspaces/kprog-raw/agenerr138/B-mapping.json.gz','rt'))
with open(m['B'],'rb') as f:code=ELFFile(f).get_section_by_name('kprobe/trusted').data()
assert hashlib.sha256(Path(m['B']).read_bytes()).hexdigest()==m['B_sha256']
identity=json.loads(Path('/workspaces/kprog-raw/agenerr139/diagnostic/identity.json').read_text())
capture_identity=identity
assert identity['source_commit']==capture_identity['source_commit']==m['source_commit']
assert identity['B_sha256']==m['B_sha256'] and identity['coverage_ok']
N=len(code)//8
ins=[struct.unpack_from('<BBhi',code,8*i) for i in range(N)]
succ={};leaders={0}
for i,(op,reg,off,imm) in enumerate(ins):
 if op==0x18: ss=[i+2]
 elif op&7 in (5,6):
  kind=op&0xf0
  if kind==0x90:ss=[]
  elif kind==0x80:ss=[i+1]
  elif kind==0: ss=[i+1+(imm if op==0x06 else off)]
  else:ss=[i+1,i+1+off]
  if kind not in (0x80,):leaders.update(ss);leaders.add(i+1)
 else:ss=[i+1]
 succ[i]=[s for s in ss if 0<=s<N]
leaders=sorted(x for x in leaders if 0<=x<N)
owner={};ends={}
for a,b in zip(leaders,leaders[1:]+[N]):
 for i in range(a,b):owner[i]=a
 ends[a]=b
G={h:set(owner[s] for s in succ[ends[h]-1]) for h in leaders}
pred=collections.defaultdict(set)
for h,ss in G.items():
 for s in ss:pred[s].add(h)
seen={0};order=[];stack=[(0,False)]
while stack:
 n,done=stack.pop()
 if done:order.append(n);continue
 stack.append((n,True))
 for s in G[n]:
  if s not in seen:seen.add(s);stack.append((s,False))
rpo=order[::-1];rank={n:i for i,n in enumerate(rpo)};idom={0:0}
def intersect(a,b):
 while a!=b:
  while rank[a]>rank[b]:a=idom[a]
  while rank[b]>rank[a]:b=idom[b]
 return a
changed=True
while changed:
 changed=False
 for n in rpo[1:]:
  ps=[p for p in pred[n] if p in idom]
  if not ps:continue
  d=ps[0]
  for p in ps[1:]:d=intersect(d,p)
  if idom.get(n)!=d:idom[n]=d;changed=True
def dominates(a,b):
 while rank[b]>rank[a]:b=idom[b]
 return a==b
loops={};latches=collections.defaultdict(list)
for tail in rpo:
 for h in G[tail]:
  if not dominates(h,tail):continue
  nodes={h,tail};todo=[] if tail==h else [tail]
  while todo:
   n=todo.pop()
   for p in pred[n]:
    if p not in nodes:nodes.add(p);todo.append(p)
  loops.setdefault(h,set()).update(nodes);latches[h].append(tail)
counts={int(k):v for k,v in json.loads(Path('/workspaces/kprog-raw/agenerr139/diagnostic/counters.json').read_text())['counts'].items()}
blockcounts={h:sum(counts.get(i,0) for i in range(h,ends[h])) for h in leaders}
exclusive=collections.Counter();outside=0
for block,count in blockcounts.items():
 contained=[h for h,ns in loops.items() if block in ns]
 if contained:exclusive[min(contained,key=lambda h:(len(loops[h]),h))]+=count
 else:outside+=count
rows=[]
for h,c in exclusive.most_common():
 rows.append(dict(head=h,P=m['mapping'].get(str(h),{}).get('P'),source=m['mapping'].get(str(h),{}),latches=latches[h],blocks=len(loops[h]),exclusive_visits=c,inclusive_visits=sum(blockcounts[b] for b in loops[h]),head_visits=counts.get(h,0)))
region_by_instruction={}
last_region={}
for key,source in sorted(m['mapping'].items(),key=lambda x:int(x[0])):
 section=source['section']
 if source.get('P'):last_region[section]=source['P']
 region_by_instruction[int(key)]=last_region.get(section)
for row in rows:row['P_region']=region_by_instruction.get(row['head'])
heads={x['head'] for x in rows[:12]};samples={h:set() for h in heads};incoming={h:set() for h in heads};capture_counts=collections.Counter()
pat=re.compile(r'^(\d+): \([a-f0-9]{2}\)');branch=re.compile(r'^from (\d+) to (\d+):\s*(.*)');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def normalize(s):
 s=re.sub(r'\b(?:refs|id|ref_obj_id|ref_id)=\d+',lambda m:m[0].split('=')[0]+'=<identifier>',s)
 return s.strip()
with gzip.open('/workspaces/kprog-raw/agenerr139/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  mat=pat.match(line)
  if mat and int(mat[1]) in heads:
   h=int(mat[1]);capture_counts[h]+=1
   if ';' in line and len(samples[h])<512:samples[h].add(normalize(line.split(';',1)[1]))
  mat=branch.match(line)
  if mat and int(mat[2]) in heads and len(incoming[int(mat[2])])<512:incoming[int(mat[2])].add(normalize(mat[3]))
def differences(states):
 values=collections.defaultdict(set)
 for s in states:
  ts=list(tok.finditer(s))
  for j,t in enumerate(ts):values[t[1]].add(s[t.end():ts[j+1].start() if j+1<len(ts) else len(s)].strip())
 return {k:sorted(v)[:16] for k,v in values.items() if len(v)>1}
for row in rows[:12]:
 h=row['head'];row.update(capture_head_visits=capture_counts[h],incoming_states=len(incoming[h]),incoming_differences=differences(incoming[h]),instruction_states=len(samples[h]),instruction_differences=differences(samples[h]))
report=dict(source_commit=m['source_commit'],B=m['B'],B_sha256=m['B_sha256'],whole_run_visits=sum(counts.values()),outside_loop_visits=outside,natural_loops=len(loops),method='CFG natural loops: head dominates latch; assign visits to smallest containing loop. Inclusive counts overlap. State differences use the rotating state log from this same diagnostic invocation; counters cover the complete run. Identity/reference identifiers removed for value comparison.',capture='/workspaces/kprog-raw/agenerr139/diagnostic/full-state.log.gz',loops=rows)
assert sum(exclusive.values())+outside==sum(counts.values())
(R/'loop-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('natural loops',len(loops),'outside visits',outside)
for x in rows[:5]:print('head',x['head'],'visits',x['exclusive_visits'],'incoming',x.get('incoming_states'),'differing',','.join(x.get('incoming_differences',{})))

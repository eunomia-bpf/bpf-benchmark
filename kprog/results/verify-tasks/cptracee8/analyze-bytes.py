import json,re,struct,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
root=Path('/workspaces/kprog-raw/cptracee8');obj=Path('/workspaces/kprog-raw/cptracee5/gen-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/trusted_x86.bpf.o')
with obj.open('rb') as f:data=ELFFile(f).get_section_by_name('raw_tracepoint/trusted').data()
a=[struct.unpack('<BBhi',data[i:i+8]) for i in range(0,len(data),8)];n=len(a);parents=[[] for _ in a];succ=[];uses=[0]*n;kills=[0]*n
for i,(op,regs,off,imm) in enumerate(a):
 dst,src=regs&15,regs>>4;cl=op&7;edges=[] if op==0x95 else [i+(2 if op==0x18 else 1)]
 if cl in (5,6) and op not in (0x85,0x95):edges=[i+1+off]+([] if (op&0xf0)==0 else [i+1])
 edges=[x for x in edges if x<n];succ.append(edges)
 for t in edges:parents[t].append(i)
 if cl in (1,2,3) and ((src==10 and cl==1) or (dst==10 and cl in (2,3))):
  width={0:4,8:2,16:1,24:8}[op&24];mask=sum(1<<b for b in range(off+288,off+288+width) if 0<=b<8)
  if cl==1:uses[i]=mask
  else:kills[i]=mask
live=[0]*n;q=collections.deque(range(n-1,-1,-1));queued=set(q)
while q:
 i=q.popleft();queued.remove(i);v=uses[i]
 for j in succ[i]:v|=live[j]&~kills[i]
 if v!=live[i]:
  live[i]=v
  for p in parents[i]:
   if p not in queued:q.append(p);queued.add(p)
text={int(m[1]):m[2] for l in (root/'candidate.dis').read_text().splitlines() if (m:=re.match(r'\s*(\d+):\s*(.*)',l))}
h=json.loads(Path('/workspaces/kprog-raw/cptracee7/diagnostic/histogram.json').read_text());vis={int(k):v for k,v in h.get('instruction_visits',{}).items()} if 'instruction_visits' in h else {};joins=[]
for i in range(138200,139000):
 if len(parents[i])>1:joins.append(dict(B=i,incoming=parents[i],live_bytes=[b for b in range(8) if live[i]>>b&1],instruction=text[i]))
addresses=[];other=[]
for i,(op,r,o,im) in enumerate(a):
 d,s=r&15,r>>4
 if op in (0xbf,0xbc) and s==10:addresses.append(dict(B=i,destination=d,next=[text.get(x) for x in range(i+1,i+3)]))
 elif ((s==10 and (op&7)!=1) or (d==10 and (op&7) not in (2,3))) and op not in (0x18,0x00):other.append(dict(B=i,op=op,registers=r,text=text.get(i)))
report=dict(source_commit='7db62348b4',slot='fp-288',join_B=138585,join_live_bytes=[b for b in range(8) if live[138585]>>b&1],joins=joins,address_constructions=len(addresses),address_patterns=dict(collections.Counter(str(x['next']) for x in addresses)),other_r10=other)
(root/'byte-liveness.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='joins'}));print('joins',len(joins));print('\n'.join(json.dumps(j) for j in joins[:16]))
frontiers={}
for start in [138342,138347,138583,138585]:
 by_byte={}
 for byte in range(8):
  seen=set();pending=[start];reads=[]
  while pending:
   i=pending.pop()
   if i in seen:continue
   seen.add(i)
   if uses[i]>>byte&1:reads.append(i);continue
   if kills[i]>>byte&1:continue
   pending.extend(succ[i])
  by_byte[str(byte)]=sorted(reads)
 frontiers[str(start)]=by_byte
report['first_reads_before_write']=frontiers
report['helper_alias_conclusion']='All frame-derived addresses are fp-16 or fp-1; no helper argument can address fp-288. Helpers use nonnegative destination lengths.'
(root/'byte-liveness.json').write_text(json.dumps(report,indent=2))
import gzip
counts=collections.Counter();transitions=collections.defaultdict(collections.Counter);last=None;targets={138303,138333,138342,138347,138438,138573,138583,138585};pat=re.compile(r'^(\d+): \([0-9a-f]{2}\) ')
with gzip.open('/workspaces/kprog-raw/cptracee7/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   i=int(m[1])
   if i in targets:counts[i]+=1;transitions[i][str(last)]+=1
   last=i
measured=dict(source_commit='7db62348b4',diagnostic_only=True,captured_visits=h['captured_visits'],joins=[dict(B=i,visits=counts[i],captured_incoming=dict(transitions[i]),live_bytes=[b for b in range(8) if live[i]>>b&1],first_reads=frontiers.get(str(i))) for i in sorted(targets)])
(root/'measured-joins.json').write_text(json.dumps(measured,indent=2))
print('measured joins',[(i,counts[i]) for i in sorted(targets)])
print('first low-word readers', {k:v['0'] for k,v in frontiers.items()})

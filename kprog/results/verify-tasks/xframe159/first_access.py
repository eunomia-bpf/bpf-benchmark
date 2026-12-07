"""Trace bytecode direct spill accesses across its static control-flow graph."""
import bisect,collections,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe159')
with open('/workspaces/kprog-raw/xframe157/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o','rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()
ins=list(struct.iter_unpack('<BBhi',code));btf=json.loads(Path('/workspaces/kprog-raw/xframe158/btf.json').read_text());indices=[x['B'] for x in btf]
def source(b):
 r=btf[bisect.bisect_right(indices,b)-1]
 return dict(B=b,line=r['line'],text=r['text'],opcode=hex(ins[b][0]),dst=ins[b][1]&15,src=ins[b][1]>>4,offset=ins[b][2],immediate=ins[b][3])
def succ(b):
 o,r,d,imm=ins[b];cls=o&7;kind=o&0xf0
 if o==0x18:return (b+2,)
 if cls in (5,6):
  if kind==0x90:return ()
  if kind==0x80:return (b+1,)
  if kind==0:return (b+(imm if cls==6 else d)+1,)
  return (b+1,b+d+1)
 return (b+1,)
def trace(start,offset):
 # Each bit is one still-observable byte of the original eight-byte spill.
 q=collections.deque([(start,255)]);seen=set();events=collections.defaultdict(set);reads=set();kills=set();barriers=set()
 while q:
  b,mask=q.popleft()
  if (b,mask) in seen or not 0<=b<len(ins):continue
  seen.add((b,mask));o,r,d,im=ins[b];dst=r&15;src=r>>4;cls=o&7
  isload=cls==1 and o&0xe0==0x60
  isstore=cls in (2,3) and o&0xe0==0x60
  n={0:4,8:2,16:1,24:8}.get(o&24,0)
  if isload and src!=10:barriers.add(b)
  if o==0x85:barriers.add(b)
  if (isload and src==10) or (isstore and dst==10):
   covered=sum(1<<i for i in range(8) if d<=offset+i<d+n)
   if covered&mask:
    events['load' if isload else 'store'].add(b)
    if isload:reads.add(b);continue
    mask &= ~covered
    if not mask:kills.add(b);continue
  for nxt in succ(b):q.append((nxt,mask))
 return dict(start_B=start,location=f'fp{offset}',states_visited=len(seen),first_direct_reads=[source(b) for b in sorted(reads)],full_overwrites=[source(b) for b in sorted(kills)],possible_alias_or_call_B_count=len(barriers),possible_alias_or_call_B_first=sorted(barriers)[:8],direct_access_scope='Direct fp-relative reads and byte-covering writes only. Non-fp loads and calls are possible aliases; no native deadness is inferred from a direct-only result.')
slots=[-280,-288,-304,-328,-336,-344,-352,-360,-384,-392,-408,-416,-472]
report=[]
for start in [328545,328580]:
 for off in slots:
  row=trace(start,off)
  prior=[]
  for b in range(start-1,-1,-1):
   o,r,d,im=ins[b]
   if d==off and (o&7==1 and r>>4==10 or o&7 in (2,3) and r&15==10):
    prior.append(source(b))
    if len(prior)==3:break
  row['preceding_static_accesses']=prior;report.append(row)
  print(start,off,'reads',[r['B'] for r in row['first_direct_reads'][:5]],'kills',len(row['full_overwrites']),'possible alias/call',row['possible_alias_or_call_B_count'])
(R/'first-access-evidence.json').write_text(json.dumps(report,indent=2)+'\n')

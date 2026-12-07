import bisect,collections,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe162')
with open('/workspaces/kprog-raw/xframe160/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o','rb') as f:
 e=ELFFile(f); ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()+e.get_section_by_name('.text').data()))
btf=json.loads(Path('/workspaces/kprog-raw/xframe161/btf.json').read_text()); ix=[q['B'] for q in btf]
source=Path('/var/tmp/kprog-tmp/xframe162/source/trusted_x86.bpf.c').read_text().splitlines()
def mapping(b):
 i=bisect.bisect_right(ix,b)-1
 while i>=0 and not btf[i]['line']:i-=1
 q=btf[i]; line=q['line']; native=[]
 # Rendering omits four range-identity declarations; anchor by source text.
 candidates=[j for j in range(max(0,line-100),min(len(source),line+100)) if source[j]==q['text']]
 if candidates:
  j=min(candidates,key=lambda j:abs(j+1-line))
  for k in range(j,max(-1,j-35),-1):
   if '/* 0x' in source[k] or source[k].startswith('x86_l_'):native.append(source[k].strip());break
 return dict(B=b,source_line=line,text=q['text'],preceding_native=native)
def succ(i):
 op,reg,off,imm=ins[i];cl=op&7;kind=op&0xf0
 if op==0x18:return (i+2,)
 if cl in (5,6):
  if kind==0x90:return ()
  if kind==0:return (i+1+off,)
  if kind!=0x80:return (i+1,i+1+off)
 return (i+1,) if i+1<len(ins) else ()
def effects(i):
 op,reg,off,imm=ins[i];cl=op&7;d=reg&15;s=reg>>4;kind=op&0xf0;read=set();write=set();call=False
 if op==0x18:write.add('R'+str(d))
 elif cl==1:
  read.add('R'+str(s));write.add('R'+str(d))
  if s==10:read.update('fp'+str(x) for x in range(off,off+{0:4,8:2,16:1,24:8}[op&24]))
 elif cl in (2,3):
  read.add('R'+str(d))
  if cl==3:read.add('R'+str(s))
  if d==10:write.update('fp'+str(x) for x in range(off,off+{0:4,8:2,16:1,24:8}[op&24]))
 elif cl in (4,7):
  write.add('R'+str(d))
  if kind!=0xb0:read.add('R'+str(d))
  if op&8:read.add('R'+str(s))
 elif cl in (5,6):
  if kind==0x80:
   read.update('R'+str(x) for x in range(1,6));write.update('R'+str(x) for x in range(6));call=True
  elif kind==0x90:read.add('R0')
  elif kind:
   read.add('R'+str(d))
   if op&8:read.add('R'+str(s))
 return read,write,call
def first_use(loc):
 keys={loc} if loc.startswith('R') else {'fp'+str(x) for x in range(int(loc[2:]),int(loc[2:])+8)}
 todo=[329458];seen=set();reads=[];calls=[];writes=[]
 while todo:
  b=todo.pop()
  if b in seen or not 0<=b<len(ins):continue
  seen.add(b);rd,wr,call=effects(b)
  if rd&keys:reads.append(b);continue
  if wr&keys:
   if keys<=wr:writes.append(b);continue
   # Partial writes do not prove the entire prior spill dead.
  if call and loc.startswith('fp'):calls.append(b);continue
  todo.extend(succ(b))
 return dict(first_reads=[mapping(x) for x in sorted(reads)[:8]],first_read_count=len(reads),overwritten_paths=len(writes),opaque_call_boundaries=calls[:8],visited=len(seen))
d=json.loads((R/'incoming-state-evidence.json').read_text())['targets'][1]
values=[]
for v in d['variables']:
 if v['shape_variants']>1:
  x=dict(location=v['location'],shape_variants=v['shape_variants'],shapes=v['shapes'],**first_use(v['location']));values.append(x)
result=dict(request='post-0s9h2j',B_commit='30582e4bc42bdf565c7f7102ebd3d0ad265189cc',branch=mapping(329161),observed_test_value=-168,observed_successor=329458,scope='Direct first-read analysis follows the observed branch successor. An opaque call boundary prevents a dead-value conclusion for frame bytes. Static reads establish potential liveness, not runtime equality or a source-level proof.',values=values)
(R/'live-value-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for x in values:print(x['location'],x['shape_variants'],'first reads',[q['B'] for q in x['first_reads']],'opaque calls',x['opaque_call_boundaries'][:2])

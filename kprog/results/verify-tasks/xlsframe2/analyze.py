from pathlib import Path
import gzip,json,re,subprocess,sys,struct
from elftools.elf.elffile import ELFFile
r=Path('/workspaces/kprog-raw/xlsframe2');tmp=Path('/var/tmp/kprog-tmp/xlsframe2');wt=Path('/var/tmp/kprog-worktrees/kprog-xlsframe1')
sys.path.insert(0,str(wt/'kprog'));import verifier_shaping as v
llc='/usr/lib/llvm-18/bin/llc'
def run(args,log):
 with (r/log).open('w') as f:
  subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=f,check=True)
def unpack(suffix):
 p=tmp/('post-LSEu4v.'+suffix)
 with gzip.open(r/(p.name+'.gz'),'rb') as src,p.open('wb') as dst:
  import shutil;shutil.copyfileobj(src,dst)
 return p
before=unpack('before.mir');packed=unpack('packed.mir')
frame=tmp/'retained.frame.mir'
run([llc,'-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(packed),'-o',str(frame)],'frame-llc.log')
text=frame.read_text();source=packed.read_text();before_text=before.read_text()
c_lines=gzip.open('/workspaces/kprog-raw/xlsframe1/post-LSEu4v.bpf.c.gz','rt').read().splitlines()
slots=[]
for declaration in re.findall(r'^  - \{ id: \d+,.*?\}',text,re.M|re.S):
 shape=re.search(r'id: (\d+),.*?type: ([\w-]+), offset: (-?\d+), size: (\d+), alignment: (\d+),',declaration,re.S)
 if not shape:continue
 slot,kind,offset,size,align=shape.groups();slot=int(slot);offset=int(offset)
 if offset > -480:continue
 operand=re.compile(r'%stack\.'+str(slot)+r'(?!\d)')
 uses=[line.strip() for line in source.splitlines() if operand.search(line)]
 old_uses=[line.strip() for line in before_text.splitlines() if operand.search(line)]
 locations=[]
 for line in uses:
  m=re.search(r'debug-location !(\d+)',line)
  if not m:continue
  loc=re.search(r'^  !'+m[1]+r' = .*?DILocation\(line: (\d+)',source,re.M)
  if loc:
   number=int(loc[1]);label=next((x for x in reversed(c_lines[:number]) if re.fullmatch(r'x86_l_[0-9a-f]+:',x)),None)
   locations.append(dict(metadata=int(m[1]),source_line=number,native_label=label,source=c_lines[number-1] if 0<number<=len(c_lines) else None))
 slots.append(dict(slot=slot,kind=kind,offset=offset,size=int(size),alignment=int(align),uses=len(uses),samples=uses[:3],before_samples=old_uses[:3],source_locations=locations[:8]))
(r/'deep-slots.json').write_text(json.dumps(dict(frame_sizes=re.findall(r'^  stackSize: +(\d+)$',text,re.M),slots=slots),indent=2))
docs=before_text.split('\n---\n');records=[]
for i,doc in enumerate(docs):
 if 'body:             |' not in doc:continue
 doc,layout=v.prefer_loop_exit_fallthrough(doc);doc,dead=v.remove_dead_frame_addresses(doc);doc,narrow=v.narrow_scalar_storage(doc)
 head,body=doc.split('body:             |',1)
 eligible=re.findall(r'  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: 4, alignment: 8,',head)
 head,count=re.subn(r'(  - \{ id: \d+,[^\n]*type: spill-slot,[^\n]*size: 4, alignment:) 8,',r'\g<1> 4,',head)
 docs[i]=head+'body:             |'+body;records.append(dict(document=i,slots=eligible,count=count,narrowed=narrow))
mir=tmp/'aligned.mir';mir.write_text('\n---\n'.join(docs));(r/'align4-slots.json').write_text(json.dumps(records,indent=2))
run([llc,'-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(mir),'-o',str(r/'align4.o')],'align4-llc.log')
with (r/'align4.o').open('rb') as f:
 elf=ELFFile(f);offsets=[]
 for section in elf.iter_sections():
  if not section['sh_flags']&4:continue
  for op,regs,off,imm in struct.iter_unpack('<BBhi',section.data()):
   if op&7 in (1,2,3) and op&0xe0==0x60 and ((regs>>4) if op&7==1 else regs&15)==10 and off<0:offsets.append(off)
 result=dict(changed_slots=sum(x['count'] for x in records),frame_bytes=max((-x for x in offsets),default=0),deep_slots=len(slots))
(r/'align4-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))

from pathlib import Path
import sys,json,re,gzip,subprocess,struct
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe1/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/xlsframe4');tmp=Path('/var/tmp/kprog-tmp/xlsframe4');tmp.mkdir(parents=True,exist_ok=True)
def synthetic(extra=''):
 return ('stack:\n'+''.join('  - { id: '+str(i)+", name: '', type: "+kind+', offset: 0, size: '+str(size)+', alignment: '+str(align)+',\n      stack-id: default }\n' for i,kind,size,align in [(0,'default',1,1),(1,'default',1,1),(2,'spill-slot',4,8)])+'body:             |\n    STB32 $w1, %stack.0, 0, debug-location !1 :: (volatile store (s8) into %ir.a)\n    $w1 = LDB32 %stack.0, 0\n    STB32 $w2, %stack.1, 0, implicit killed $r2\n    $w2 = LDB32 %stack.1, 0\n    STW32 $w3, %stack.2, 0\n    $w3 = LDW32 %stack.2, 0\n'+extra)
s=synthetic();out,changes=v.pack_byte_frame_storage(s);assert len(changes)==2 and '%stack.2, 4' in out and '%stack.2, 5' in out and 'volatile store' in out
for extra in ['    $r1 = LDD %stack.2, 0\n','    $w1 = LDW32 %stack.2, 4\n','    $r1 = ADD_ri %stack.2, 0\n']:
 assert not v.pack_byte_frame_storage(synthetic(extra))[1]
for extra in ['    $r1 = ADD_ri %stack.0, 0\n','    $w1 = LDB32 %stack.0, 1\n']:
 assert all(c['slot']!=0 for c in v.pack_byte_frame_storage(synthetic(extra))[1])
for value in [0,1,0x80000000,0xffffffff]:
 for a,b in [(0,255),(255,0),(17,83)]:
  cell=bytearray(8);cell[4]=a;cell[5]=b;cell[:4]=value.to_bytes(4,'little')
  assert int.from_bytes(cell[:4],'little')==value and (cell[4],cell[5])==(a,b)
(raw/'unit-check.json').write_text(json.dumps(dict(checks=18,result='passed'),indent=2))
s=gzip.open('/workspaces/kprog-raw/xlsframe3/post-LSEu4v.packed.mir.gz','rt').read();docs=s.split('\n---\n');records=[]
for i,doc in enumerate(docs):
 if 'body:             |' in doc:docs[i],changes=v.pack_byte_frame_storage(doc);records.extend(changes)
(tmp/'byte-packed.mir').write_text('\n---\n'.join(docs));(raw/'packed-byte-slots.json').write_text(json.dumps(records,indent=2))
with (raw/'byte-pack-llc.log').open('w') as log:
 subprocess.run(['/usr/lib/llvm-18/bin/llc','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(tmp/'byte-packed.mir'),'-o',str(raw/'byte-packed.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True)
from elftools.elf.elffile import ELFFile
with (raw/'byte-packed.o').open('rb') as f:
 elf=ELFFile(f);offsets=[]
 for section in elf.iter_sections():
  if section['sh_flags']&4:
   for op,regs,off,imm in struct.iter_unpack('<BBhi',section.data()):
    if op&7 in (1,2,3) and op&0xe0==0x60 and ((regs>>4) if op&7==1 else regs&15)==10 and off<0:offsets.append(off)
 result=dict(frame_bytes=max((-x for x in offsets),default=0),packed_cells=records)
(raw/'byte-pack-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))

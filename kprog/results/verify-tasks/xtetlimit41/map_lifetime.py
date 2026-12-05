import sys,json,re,struct
from pathlib import Path
from collections import deque
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit41/kprog')
from verifier_shaping import machine_blocks
r=Path('/workspaces/kprog-raw/xtetlimit41');d=json.loads((r/'mir-slot-evidence.json').read_text());b=Path(d['mir']).read_text().rsplit('body:             |',1)[1];blocks=machine_blocks(b);parents={n:set() for n in blocks};uses={};kills={};accesses=[]
for n,block in blocks.items():
 read=written=False
 for t in block['successors']:parents[t].add(n)
 for i,l in enumerate(block['lines']):
  if not re.search(r'%stack\.215(?!\d)',l):continue
  store=l.lstrip().startswith('STD ');read|=not store and not written;written|=store;accesses.append(dict(block=n,index=i,operation=l.strip()))
 uses[n]=read;kills[n]=written
livein=dict.fromkeys(blocks,False);liveout=dict(livein);q=deque(blocks);queued=set(q)
while q:
 n=q.popleft();queued.remove(n);out=any(livein[t] for t in blocks[n]['successors']);incoming=uses[n] or (out and not kills[n]);liveout[n]=out
 if incoming!=livein[n]:
  livein[n]=incoming
  for p in parents[n]-queued:q.append(p);queued.add(p)
p=next(Path('/workspaces/kprog-raw/xtetlimit40/gen').glob('*/trusted_x86.bpf.o'));bytecode=[]
with p.open('rb') as f:
 e=ELFFile(f);s=e.get_section_by_name('kprobe/trusted').data()
 for i in range(0,len(s),8):
  op,reg,off,imm=struct.unpack_from('<BBhi',s,i)
  if off==-520 and (op==0x7b and reg&15==10 or op==0x79 and reg>>4==10):bytecode.append(dict(B=i//8,opcode=hex(op),register=(reg>>4 if op==0x7b else reg&15)))
result=dict(source_commit='4681260ce8',root_slot=192,spill_slot=215,allocated_slot=64,offset=-520,definition=dict(block=7121,expression='root slot 192 + 24248',register='R3',root='process_call_heap map lookup result'),accesses=accesses,live_in_blocks=sum(livein.values()),live_out_blocks=sum(liveout.values()),bytecode=bytecode)
(r/'lifetime.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))

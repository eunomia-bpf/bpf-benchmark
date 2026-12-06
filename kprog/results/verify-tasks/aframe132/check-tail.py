import sys,subprocess,json,re
from pathlib import Path
from dataclasses import replace
W=Path('/var/tmp/kprog-worktrees/kprog-aframe132');R=Path('/workspaces/kprog-raw/aframe132')
sys.path[:0]=[str(W/'kprog/arm64/micro-prog'),str(W/'kprog')]
import generate_micro_sim_proofs as isa
import verifier_shaping as sh
obj='/workspaces/kprog-raw/aframe123/gen-specialized/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o'
s=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',obj],text=True,stdin=subprocess.DEVNULL)
ins=isa.parse_flat_instructions(s);inc=set();pred={}
for i in ins:
 if (i.mnemonic in {'b','bl','tbz','tbnz','cbz','cbnz'} or i.mnemonic.startswith('b.')) and not i.reloc_symbol:
  t=isa.branch_target(i.operands[-1]);inc.add(t);pred.setdefault(t,set()).add(i.addr)
# Capture emitted native operations, then execute them independently of the matcher.
record=[];original=isa.calls.append_insn
def capture(lines,i,*args):
 record.append(i);lines.append('OP_'+str(len(record)-1))
isa.calls.append_insn=capture
out=sh.arm64_copy_tail_entries(ins,isa=isa,incoming=inc,predecessors=pred)
isa.calls.append_insn=original
assert len(out)==1
key=next(iter(out));assert ins[key].addr==0x32ec
text=out[key][2];cases={};base=None;bits=None
for line in text.splitlines():
 m=re.fullmatch(r'case (\d+)U:',line)
 if m:
  if base is None:base=int(m[1])
  else:bits=int(m[1]);cases[base,bits]=[]
 elif line.startswith('OP_') and base is not None and bits is not None:cases[base,bits].append(record[int(line[3:])])
 elif line=='break;':base=bits=None
assert len(cases)==264
body={i.addr:i for i in ins if 0x32ec<=i.addr<=0x3330}
def execute(seq,base,bits,delta,upper,native):
 regs={f'x{k}':0xdddd0000+k for k in range(31)};regs.update(x9=base+(upper<<32),x8=(0xa5a5<<32)|bits,x2=10000+delta,sp=9896)
 mem={};events=[];flags=(1,0,1,1)
 def readreg(r):return regs.get('x'+r[1:],0)&(0xffffffff if r.startswith('w') else 0xffffffffffffffff)
 def write(r,v):regs['x'+r[1:]]=v&(0xffffffff if r.startswith('w') else 0xffffffffffffffff)
 def step(i):
  o=i.operands
  if i.mnemonic in {'add','orr'}:
   a=readreg(o[1]) if o[1]!='sp' else regs['sp'];v=isa.parse_imm(o[2]);write(o[0],a+v if i.mnemonic=='add' else a|v)
  elif i.mnemonic.startswith(('ldr','str')):
   m=re.fullmatch(r'\[(x\d+), (.*)\]',o[1]);assert m,o
   idx=m[2];offset=isa.parse_imm(idx) if idx.startswith('#') else readreg('w9')
   addr=regs[m[1]]+offset;size=1 if i.mnemonic.endswith('b') else 2 if i.mnemonic.endswith('h') else 4
   if i.mnemonic.startswith('ldr'):
    data=bytes(mem.get(addr+k,((addr+k)*37+11)%256) for k in range(size));write(o[0],int.from_bytes(data,'little'));events.append(('read',addr,data))
   else:
    data=readreg(o[0]).to_bytes(4,'little')[:size];mem.update({addr+k:v for k,v in enumerate(data)});events.append(('write',addr,data))
 if native:
  pc=0x32ec
  while pc!=0x2e08:
   i=body[pc];o=i.operands
   if i.mnemonic in {'tbz','tbnz'}:
    yes=bool(readreg(o[0])&(1<<isa.parse_imm(o[1])))
    pc=isa.branch_target(o[-1]) if yes==(i.mnemonic=='tbnz') else pc+4
   elif i.mnemonic=='b':pc=isa.branch_target(o[0])
   else:step(i);pc+=4
 else:
  for i in seq:step(i)
 return regs,mem,events,flags
count=0
for (base,bits),seq in cases.items():
 for delta in (-9,-1,0,1,9,4096):
  for upper in (0,0x12345678):
   assert execute(seq,base,bits,delta,upper,False)==execute(None,base,bits,delta,upper,True),(base,bits,delta,upper)
   count+=1
# The original branch remains the fallback; irregular shapes retain generic lowering.
assert record[-1]==body[0x32ec]
bad=[replace(i,operands=('w9','w9','#0x1')) if i.addr==0x331c else i for i in ins]
assert not sh.arm64_copy_tail_entries(bad,isa=isa,incoming=inc,predecessors=pred)
result={'cases':count,'tail_bases':list(range(0,129,4)),'checks':['ordered reads and writes','overlapping memory','all registers','NZCV','upper X9 bits','generic fallback','irregular-shape fallback'],'original_cfg_entries':[hex(x) for x in sorted(pred[0x32ec])]+['0x32e8 fallthrough']}
(R/'check-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

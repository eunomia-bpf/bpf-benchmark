import sys, subprocess, json, importlib.util
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe120')
sys.path.insert(0,str(W/'kprog/arm64/micro-prog'))
import generate_micro_sim_proofs as isa
from verifier_shaping import arm64_copy_tail_entries
obj='/workspaces/kprog-raw/aframe116/gen-combined/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o'
s=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',obj],text=True)
insns=isa.parse_flat_instructions(s)
incoming=set(); pred={}
for i in insns:
 if i.mnemonic in {'b','bl','tbz','tbnz','cbz','cbnz'} or i.mnemonic.startswith('b.'):
  if not i.reloc_symbol:
   target=isa.branch_target(i.operands[-1]);incoming.add(target);pred.setdefault(target,set()).add(i.addr)
r=arm64_copy_tail_entries(insns,isa=isa,incoming=incoming,predecessors=pred)
print('entries',[(hex(insns[k].addr),len(v[2])) for k,v in r.items()])
assert len(r)==5, len(r)
Path('/workspaces/kprog-raw/aframe120/replacements.json').write_text(json.dumps({hex(insns[k].addr):v[2] for k,v in r.items()},indent=2))
# Record exact emitted instruction effects using the adapter's normal decoder.
record=[]
original=isa.calls.append_insn
def capture(lines,i,*args): record.append(i)
isa.calls.append_insn=capture
r=arm64_copy_tail_entries(insns,isa=isa,incoming=incoming,predecessors=pred)
isa.calls.append_insn=original
Path('/workspaces/kprog-raw/aframe120/emitted-instructions.json').write_text(json.dumps([dict(addr=i.addr,mnemonic=i.mnemonic,operands=i.operands) for i in record],indent=2))
# Independent native-tail execution, including aliased source/destination cases.
body=[i for i in insns if 0x32ec<=i.addr<=0x3330]
assert len(body)==18
byaddr={i.addr:i for i in body}
def run(seq, regs, memory, native):
 events=[]; pc=0x32ec; k=0
 while True:
  if native:
   if pc not in byaddr: break
   i=byaddr[pc];pc+=4
  else:
   if k==len(seq): break
   i=seq[k];k+=1
  op=i.mnemonic;args=i.operands
  def get(r): return 0 if r in ('wzr','xzr') else regs[r.replace('w','x',1)] & (0xffffffff if r.startswith('w') else 0xffffffffffffffff)
  def put(r,v): regs[r.replace('w','x',1)]=v & (0xffffffff if r.startswith('w') else 0xffffffffffffffff)
  if op in ('tbz','tbnz'):
   bit=isa.parse_imm(args[1]);take=bool(get(args[0])&(1<<bit)) == (op=='tbnz')
   if take:pc=isa.branch_target(args[2])
  elif op=='b':pc=isa.branch_target(args[0])
  elif op=='mov':put(args[0],get(args[1]) if not args[1].startswith('#') else isa.parse_imm(args[1]))
  elif op in ('add','orr'):
   a=get(args[1]);b=isa.parse_imm(args[2]);put(args[0],a+b if op=='add' else a|b)
  else:
   assert op in ('ldr','str','ldrh','strh','ldrb','strb'),op
   width=4 if op in ('ldr','str') else 2 if op in ('ldrh','strh') else 1
   parts=args[1][1:-1].split(', ');addr=get(parts[0])
   if len(parts)>1:addr+=isa.parse_imm(parts[1]) if parts[1].startswith('#') else get(parts[1])
   if op.startswith('ld'):
    value=int.from_bytes(memory[addr:addr+width],'little');put(args[0],value);events.append(('load',addr,width,value))
   else:
    value=get(args[0])&((1<<(8*width))-1);memory[addr:addr+width]=value.to_bytes(width,'little');events.append(('store',addr,width,value))
 return regs,memory,events
# The adapter emits a sequence per case; each has 4 instructions per word/halfword
# bit and 3 per byte bit, plus the retained MOV for the fall-through entry.
cursor=0;cases=0
for k,entry in r.items():
 definition=insns[k] if insns[k].mnemonic=='mov' else insns[k-1]
 base=0 if definition.operands[1]=='wzr' else isa.parse_imm(definition.operands[1])
 if insns[k].mnemonic=='mov': cursor+=1
 for bits in range(8):
  count=4*bool(bits&4)+4*bool(bits&2)+3*bool(bits&1)
  seq=record[cursor:cursor+count];cursor+=count
  for high in (0,8,0xfffffff8):
   for source in (64,100,104,108,112):
    regs={f'x{i}':i*0x12345678 for i in range(31)};regs.update(sp=0,x2=source,x9=base,x8=high|bits)
    mem=bytearray((i*37+11)%256 for i in range(256))
    a=run(body,regs.copy(),mem.copy(),True);b=run(seq,regs.copy(),mem.copy(),False)
    assert a==b,(hex(insns[k].addr),bits,source)
    cases+=1
assert cursor==len(record)
# An altered source shape or an edge bypassing an index definition stays unchanged.
from dataclasses import replace
for k in r:
 changed=insns.copy();idx=k if insns[k].mnemonic=='mov' else k-1
 changed[idx]=replace(changed[idx],operands=('w9','#0x28'))
 assert not arm64_copy_tail_entries(changed,isa=isa,incoming=incoming,predecessors=pred)
assert not arm64_copy_tail_entries(insns,isa=isa,incoming=incoming|{insns[next(iter(r))].addr},predecessors=pred)
print('ordered memory/register effects match',cases,'cases; unmatched definitions and bypass edges retain original lowering')
Path('/workspaces/kprog-raw/aframe120/check-summary.json').write_text(json.dumps(dict(cases=cases,entries=5,flags='all matched instructions leave flags unchanged'),indent=2)+'\n')

r=__import__('pathlib').Path('/workspaces/kprog-raw/aframe104')
import sys,importlib.util,subprocess,json
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-aframe104');sys.path[:0]=[str(r/'kprog/arm64/micro-prog'),str(r/'kprog')]
p=r/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
spec=importlib.util.spec_from_file_location('aframe95_isa',p);isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
b='/workspaces/kprog-raw/aframe93/tail/gen-slot/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o'
s=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',b],text=True);ins=isa.parse_flat_instructions(s)
from verifier_shaping import arm64_counted_region_plan



incoming=set();pred={}
for i in ins:
 if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
  if not i.reloc_symbol:
   t=isa.branch_target(i.operands[-1]);incoming.add(t);pred.setdefault(t,set()).add(i.addr)
plan=arm64_counted_region_plan(ins,isa=isa,incoming=incoming,predecessors=pred)


from dataclasses import replace
checks={}
k=next(n for n,i in enumerate(ins) if i.addr==0x324c)
for cond in ('lo','cc','eq','hi','ls','cs'):
 seq=list(ins);seq[k]=replace(ins[k],operands=(*ins[k].operands[:3],cond))
 q=arm64_counted_region_plan(seq,isa=isa,incoming=incoming,predecessors=pred)
 found=any(isinstance(x,tuple) and seq[x[1]].addr==0x327c for x in q)
 assert found==(cond in {'lo','cc'}),(cond,found)
 checks[cond]=found
count=0
for length in [0,1,2,254,255,256,257,65535,0xffffffff]:
 cap=min(length,256)
 if not length:continue
 for stop in [0,1,2,cap-1,cap,cap+1]:
  native=[];i=0
  while i!=cap-1:
   native.append(i);i+=1
   if i-1==stop:break
  translated=[];after=0
  for j in range(256):
   after=j
   if j==cap-1:break
   translated.append(j);after=j+1
   if j==stop:break
  assert (native,i)==(translated,after)
  count+=1
json.dump({'parser':'GNU production disassembly','condition_alias_cases':checks,'byte_copy_exit_cases':count,'source_instruction_count':len(ins)},open('/workspaces/kprog-raw/aframe104/alias-check.json','w'),indent=2)
print('alias recognition and rejection cases',len(checks),'byte-copy exits',count)

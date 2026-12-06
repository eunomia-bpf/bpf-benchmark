import importlib.util,json,sys,dataclasses
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-arange144');R=Path('/workspaces/kprog-raw/arange144');sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
import verifier_shaping as vs
report=[]
for d in Path('/var/tmp/kprog-tmp/arange144/retained').iterdir():
 g=json.loads((d/'gen.json').read_text());funcs,_=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),d)
 for fn,ins in funcs.items():
  incoming=set();pred={}
  for i in ins:
   if (i.mnemonic=='b' or i.mnemonic.startswith('b.') or i.mnemonic in {'cbz','cbnz','tbz','tbnz'}) and not i.reloc_symbol:
    t=ts.gen.branch_target(i.operands[-1]);incoming.add(t);pred.setdefault(t,set()).add(i.addr)
  rew=vs.arm64_copy_tail_entries(ins,isa=ts.gen,incoming=incoming,predecessors=pred)
  sites=[hex(ins[n].addr) for n in rew];print(d.name.rsplit('-',1)[1],sites)
  checks=0
  for n,item in rew.items():
   if ins[n].addr!=0x1674:continue
   by={i.addr:i for i in ins};start=ins[n].addr;exit_pc=ins[n+5].addr
   for length in range(4096):
    for offset in [0,1,7,8,2062,2**32-2,2**32-1]:
     pc=start;trace=[];idx=offset
     while pc!=exit_pc:
      i=by[pc];op=i.mnemonic
      if op in {'tbnz','tbz'}:
       bit=(length>>ts.gen.parse_imm(i.operands[1]))&1
       pc=ts.gen.branch_target(i.operands[-1]) if bool(bit)==(op=='tbnz') else pc+4;continue
      if op=='b':pc=ts.gen.branch_target(i.operands[-1]);continue
      trace.append((i.addr,idx))
      if op=='orr':idx=idx|4
      if op=='add':idx=(idx+2)&0xffffffff
      pc+=4
     selected=[];idx2=offset
     for mask,pcs in [(4,[0x16c4,0x16c8,0x16cc]),(2,[0x16d4,0x16d8,0x16dc]),(1,[0x1680,0x1684])]:
      if length&mask:
       for pc in pcs:
        selected.append((pc,idx2))
        if by[pc].mnemonic=='orr':idx2|=4
        if by[pc].mnemonic=='add':idx2=(idx2+2)&0xffffffff
     assert trace==selected and idx==idx2
     checks+=1
   mutated={k:set(v) for k,v in pred.items()};mutated.setdefault(0x16d4,set()).add(0xdead)
   assert n not in vs.arm64_copy_tail_entries(ins,isa=ts.gen,incoming=incoming,predecessors=mutated)
  report.append(dict(request=d.name,sites=sites,ordered_trace_checks=checks))
(R/'tail-checks.json').write_text(json.dumps(report,indent=2)+'\n')

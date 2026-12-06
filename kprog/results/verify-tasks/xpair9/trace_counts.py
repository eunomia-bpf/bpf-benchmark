import importlib.util,json,subprocess,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xpair9');p=w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(p.parent));s=importlib.util.spec_from_file_location('trace_isa',p);isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
obj='/workspaces/kprog-raw/xpair3/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3/trusted_x86.proof.o'
insns=isa.parse_asm_text(subprocess.check_output(['objdump','-dr','-z','--insn-width=16','-Mintel',obj],text=True,stdin=subprocess.DEVNULL));by={i.addr:i for i in insns};prev={i.addr:set() for i in insns}
for i,nxt in zip(insns,insns[1:]):
 edges=[] if i.mnemonic in {'jmp','ret'} else [nxt.addr]
 if i.mnemonic.startswith('j') and isa.has_direct_branch_target(i.operands[0]):edges.append(isa.branch_target(i.operands[0]))
 for edge in edges:
  if edge in prev:prev[edge].add(i.addr)
regions=[]
for start in [0x166f,0x215f]:
 todo=[(start,'X86_RBP')];seen=set();defs={};transfers={};calls=set()
 while todo:
  pc,reg=todo.pop()
  if (pc,reg) in seen:continue
  seen.add((pc,reg))
  for parent in prev[pc]:
   i=by[parent];a=i.operands;dst=isa.reg_info(a[0]) if a else None
   if i.mnemonic=='call' and reg not in {'X86_RBX','X86_RBP','X86_R12','X86_R13','X86_R14','X86_R15'}:calls.add(parent);continue
   writes=i.mnemonic not in {'cmp','test','push','jmp','ret','nop'} and not i.mnemonic.startswith('j') and dst and dst[0]==reg
   if writes:
    key=f'{parent:x}:{reg}'
    source=isa.reg_info(a[1]) if len(a)>1 else None
    if i.mnemonic=='mov' and source:
     transfers[key]={'pc':hex(parent),'op':i.mnemonic,'operands':a};todo.append((parent,source[0]))
    else:defs[key]={'pc':hex(parent),'op':i.mnemonic,'operands':a}
   else:todo.append((parent,reg))
 result={'sum_pc':hex(start),'visited':len(seen),'definitions':list(defs.values()),'transfers':list(transfers.values()),'call_boundaries':[hex(c) for c in sorted(calls)]};regions.append(result)
 print(hex(start),'states',len(seen),'definitions',len(defs),'transfers',len(transfers),'calls',len(calls))
 for d in defs.values():print(' definition',d)
 print(' transfers',list(transfers.values()))
Path('/workspaces/kprog-raw/xpair9/count-definitions.json').write_text(json.dumps({'native_object':obj,'regions':regions},indent=2)+'\n')

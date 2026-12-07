import importlib.util,json,subprocess,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xpair13');p=w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(p.parent));s=importlib.util.spec_from_file_location('trace_isa',p);isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
obj='/workspaces/kprog-raw/xpair12/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3/trusted_x86.proof.o'
insns=isa.parse_asm_text(subprocess.check_output(['objdump','-dr','-z','--insn-width=16','-Mintel',obj],text=True,stdin=subprocess.DEVNULL));by={i.addr:i for i in insns};prev={i.addr:set() for i in insns}
for i,nxt in zip(insns,insns[1:]):
 edges=[] if i.mnemonic in {'jmp','ret'} else [nxt.addr]
 if i.mnemonic.startswith('j') and isa.has_direct_branch_target(i.operands[0]):edges.append(isa.branch_target(i.operands[0]))
 for edge in edges:
  if edge in prev:prev[edge].add(i.addr)

from verifier_shaping import x86_word_copy_counter_ranges
from dataclasses import replace
facts=x86_word_copy_counter_ranges(insns,isa=isa)
assert facts[0x218e]['count_range']==(8,110) and facts[0x218e]['mask']==120
negative=0
for pc,changes in [(0x219b,{'operands':('ecx','0x8')}),(0x2198,{'operands':('eax','[rcx+0x10]')}),(0x21a2,{'mnemonic':'jb'}),(0x218a,{'operands':('2190',)}),(0x2194,{'operands':('QWORD PTR [rdi+rax*1]','rbp')}),(0x1ffe,{'mnemonic':'jb'})]:
 altered=[replace(i,**changes) if i.addr==pc else i for i in insns]
 assert 0x218e not in x86_word_copy_counter_ranges(altered,isa=isa),(hex(pc),changes)
 negative+=1
assert 0x218e not in x86_word_copy_counter_ranges(insns,isa=isa,incoming={0x218e})
identities=0
for count in range(8,111):
 c=0
 while True:
  assert c<=count-8 and (c&120)==c
  identities+=1
  if c+16>count:break
  c+=8
out={'facts':{hex(pc):{k:v for k,v in f.items() if k!='window'} for pc,f in facts.items()},'induction_identities':identities,'negative_cases':negative+1,'native_semantics':'head c=0 or old c+8 with old c+16<=count; head c<=count-8<=102'}
Path('/workspaces/kprog-raw/xpair13/word-subset-checks.json').write_text(json.dumps(out,indent=2)+'\n')
print('passed',identities,'induction identities,',negative+1,'negative cases;',len(facts),'native loops')

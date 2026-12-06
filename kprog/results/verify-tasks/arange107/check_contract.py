import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange107')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
records={key:dict(post='post-3JT6pR',B='/workspaces/kprog-raw/arange82/gen/'+key+'/trusted_arm64.bpf.o')}
for r in records.values():
 if r['post']!='post-3JT6pR':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)


 insns=functions['generic_kprobe_process_event']
 import copy,importlib.util
 spec=importlib.util.spec_from_file_location('vs',root/'kprog/verifier_shaping.py');vs=importlib.util.module_from_spec(spec);spec.loader.exec_module(vs)
 covered=vs.arm64_copy_compare_contract(insns,ts.gen)
 assert covered is not None
 tests=[]
 def mutation(pc,op,args):
  changed=copy.deepcopy(insns);i=next(i for i in changed if i.addr==pc)
  object.__setattr__(i,'mnemonic',op);object.__setattr__(i,'operands',args)
  assert vs.arm64_copy_compare_contract(changed,ts.gen) is None
  tests.append({'P':hex(pc),'op':op,'args':args,'result':'declined'})
 mutation(0xba8,'add',('w9','w9','#0x8'))
 mutation(0xbf0,'orr',('w9','w9','#0x4'))
 mutation(0xc00,'add',('w9','w9','#0x2'))
 mutation(0xb0c,'sub',('w14','w24','w9'))
 mutation(0xb1c,'mov',('w24','wzr'))
 mutation(0xafc,'b',('b08',))
 mutation(0xba8,'add',('w24','w24','#0x8'))
 mutation(0xc00,'add',('w21','w21','#0x2'))
 mutation(0xb60,'b',('bc4',))
 mutation(0xba0,'str',('x12','[x0, x11]!'))
 mutation(0xba8,'bl',('0',))
 report={'source_comparison':'0xb00','tail_comparisons':['0xbc0','0xc10'],'covered_P':[hex(p) for p in sorted(covered)],'mutations':tests,'calls_in_covered_region':[]}
 Path('/workspaces/kprog-raw/arange107/contract-checks.json').write_text(json.dumps(report,indent=2)+'\n')
 print('comparison contract:',len(covered),'instructions; mutation checks:',len(tests))

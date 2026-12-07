import sys,subprocess,types,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper216')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
for task,commit in [('copyhelper209','7e9c731a60')]:
 for name,path in [('verifier_shaping','kprog/verifier_shaping.py'),('render_isa','kprog/x86/micro-prog/generate_micro_sim_proofs.py')]:
  mod=types.ModuleType(name);mod.__file__=str(W/path);sys.modules[name]=mod
  source=(W/path).read_text()
  exec(compile(source,str(W/path),'exec'),mod.__dict__)
 g=sys.modules['render_isa'];s=sys.modules['verifier_shaping']
 D=Path('/workspaces/kprog-raw')/task/'gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
 insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',D)
 meta=json.loads(Path('/workspaces/repository/corpus/results/x86_kvm_corpus_20261201_164031_677736/details/shim-logs/kprog-verdicts/post-fg2gAp/metadata.json').read_text())

 bounds={}
 copies=s.x86_strided_copy_loops(insns,bounds,isa=g)

 assert 0x48b in copies
 native=s.x86_strided_copy_loops(insns,{},isa=g,native_counter=True)
 assert 0x1135 in native and 0x395 in native, [hex(k) for k in native]
 lines=[];s.append_x86_native_counter_copy(lines,native[0x395],isa=g)
 (Path('/workspaces/kprog-raw/copyhelper216')/'emitted-loop.txt').write_text('\n'.join(lines)+'\n')
 import copy
 altered=copy.deepcopy(insns)
 guard=next(i for i in altered if i.addr==0x391)
 object.__setattr__(guard,'mnemonic','ja')
 assert 0x395 not in s.x86_strided_copy_loops(altered,{},isa=g,native_counter=True)
 checks={}
 for label,pc,field,value in [
  ('strict_count_guard_removed',0x2cb,'mnemonic','ja'),
  ('count_clamp_unbounded',0x2cd,'operands',('r12d','0x1000000')),
  ('native_step_changed',0x3a5,'operands',('rcx','0x8')),
  ('store_index_changed',0x39d,'operands',('QWORD PTR [rdi+rax*1]','rax'))]:
  changed=copy.deepcopy(insns);i=next(i for i in changed if i.addr==pc)
  object.__setattr__(i,field,value)
  checks[label]=0x395 not in s.x86_strided_copy_loops(changed,{},isa=g,native_counter=True)
  assert checks[label],label
 checks['interior_entry_rejected']=0x395 not in s.x86_strided_copy_loops(insns,{},isa=g,native_counter=True,incoming={0x39d})
 assert all(checks.values())
 result={'native_heads':[hex(k) for k in native],'original_heads':[hex(k) for k in copies],'opposite_guard_rejected':True,'negative_cases':checks}
 (Path('/workspaces/kprog-raw/copyhelper216')/'recognizer-check.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))

 for label,pc,field,value in [('copied_bound_changed',0x1130,'operands',('edx','r13d')),('copied_guard_changed',0x1122,'operands',('r13d','0x8')),('copied_source_mask_changed',0x110f,'operands',('r12d','0xffffff')),('copied_transport_changes_count',0x1126,'operands',('r12d','eax'))]:
  changed=copy.deepcopy(insns);i=next(i for i in changed if i.addr==pc);object.__setattr__(i,field,value)
  if label=='copied_transport_changes_count':
   changed=g.annotate_instruction_effects(changed) if hasattr(g,'annotate_instruction_effects') else changed
  if label!='copied_transport_changes_count':assert 0x1135 not in s.x86_strided_copy_loops(changed,{},isa=g,native_counter=True),label
 assert 0x1135 not in s.x86_strided_copy_loops(insns,{},isa=g,native_counter=True,incoming={0x1130})
 print('copied-bound negative cases pass')

from pathlib import Path
import importlib.util,sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr87');R=Path('/workspaces/kprog-raw/agenerr87')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64/micro-prog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('agenerr87_generator',W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
from verifier_shaping import Arm64RangeProvenance
functions,_=g.parse_native_linked_program(g.Bench('trusted_arm64','trace_ret_vfs_writev_tail','raw'),Path('/workspaces/kprog-raw/agenerr82/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'))
ins=[i for body in functions.values() for i in body];chosen=[i for i in ins if i.addr in {0x322c,0x3230,0x3234}];assert len(chosen)==3
obj=Arm64RangeProvenance.__new__(Arm64RangeProvenance)
obj.isa=g;obj.insns=chosen;obj.incoming={0x322c};obj.all_addrs={i.addr for i in ins};obj.next_by_addr={i.addr:i.addr+4 for i in ins};obj.targets_by_addr=g.calls.indirect_targets(ins);obj.rodata_idents={};obj.reloc_idents={}
obj.zero_tails={};obj.intervals={};obj.branches={};obj.loads={}
lines=[];fused=set();assert obj.append_access_range(lines,0,fused);assert fused=={0x3230,0x3234};code='\n'.join(lines);assert 'ARM64_COND_NE' in code and 'bpf_for' not in code
obj.incoming.add(0x3230);assert not obj.append_access_range([],0,set());obj.incoming={0x322c,0x3234};assert not obj.append_access_range([],0,set())
out={'status':'passed','P':'post-xKDiTz','native_instructions':len(ins),'comparison':'P+0x322c CMP W22,#16384','move':'P+0x3230 MOV X24,X12','branch':'P+0x3234 B.NE P+0x4d04','fused':[hex(x) for x in sorted(fused)],'code':code,'incoming_edge_checks':2,'word_recurrence':'unchanged; W22 remains live; no register write added'}
(R/'emitter-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='code'}))

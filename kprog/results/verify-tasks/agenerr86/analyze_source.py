from pathlib import Path
import importlib.util,sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr86');R=Path('/workspaces/kprog-raw/agenerr86')
sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/arm64/micro-prog'));sys.path.insert(0,str(W/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('agenerr86_generator',W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
functions,_=g.parse_native_linked_program(g.Bench('trusted_arm64','trace_ret_vfs_writev_tail','raw'),Path('/workspaces/kprog-raw/agenerr82/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'))
ins=[i for body in functions.values() for i in body];targets=g.calls.indirect_targets(ins);states={};layout=g.collect_layout(ins,targets,g,source_states=states)
result={}
for pc in [0x3214,0x3220,0x4a7c,0x4ba4]:
 st=states[((),pc)];sp=st.aliases[31];slot=sp+40 if type(sp) is int else None
 result[hex(pc)]={'sp':sp,'slot_sp_plus_0x28':slot,'slot_pointer_provenance':str(st.pointers.get(slot,False)),'slot_ghost':slot in st.ghost_memory,'w13_maximum':st.maxima[13],'x2_maximum':st.maxima[2],'w22_maximum':st.maxima[22],'x20_alias':str(st.aliases[20]),'x20_ghost':st.ghost[20]}
assert states[((),0x3220)].maxima[2]==4095
out={'layout':str(layout),'selected_states':result,'scope':'Native source layout/provenance analysis; False excludes a native private-stack alias but does not alone prove a simulator scalar tag. No tag substitution is made.'}
(R/'source-provenance.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

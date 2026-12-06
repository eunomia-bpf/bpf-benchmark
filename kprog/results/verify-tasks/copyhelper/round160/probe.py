import importlib.util,json,sys,time
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper160');R=Path('/workspaces/kprog-raw/copyhelper160')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('native_probe',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
a,functions,end,_=m.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
states={};edges=set();m.check_definedness([*a,*(i for b in functions.values() for i in b)],{},end,m,packet_abi=False,incoming_states=states,cfg_edges=edges)
from verifier_shaping import x86_stack_reload_bounds,x86_cursor_reconstruction,x86_scalar_progress_adds
facts=set();memory={};x86_stack_reload_bounds(a,states,isa=m,subfunctions=functions.values(),count_disjoint=facts,scalar_memory=memory)
c=x86_cursor_reconstruction(a,states,edges,facts,isa=m)
cmps={};loads={};tests={};ev={};x86_scalar_progress_adds(a,states,edges,facts,memory,{v['progress'] for v in c.values()},isa=m,comparisons=cmps,loads=loads,tests=tests,evidence=ev)
by={i.addr:i for i in a};ri={r:n for n,r in enumerate(dict.fromkeys(v[0] for v in m.REGS.values()))}
selected={}
for pc in (0xc2c,0xc35,0xf2a,0xf33,0xf5f,0x1089,0x10b0,0x10c4,0x10d6,0x10e4,0x110c,0x110f):
 i=by[pc];ss=[st for (_,at),st in states.items() if at==pc]
 selected[hex(pc)]={'instruction':i.raw,'contexts':len(ss),'predecessors':[hex(p) for p,q in edges if q==pc],'registers':{r:[{'tag':st.tags[ri[r]],'alias':repr(st.aliases[ri[r]]),'constant':st.constants[ri[r]]} for st in ss] for r in ['X86_RCX','X86_RAX','X86_R15','X86_RSP']}}
slots={hex(pc):memory['location'](by[pc],by[pc].operands[1]) for pc in (0x10b0,0x10c4)}
d={'candidate_content':{str(p.relative_to(W)):__import__('hashlib').sha256(p.read_bytes()).hexdigest() for p in [W/'kprog/verifier_shaping.py',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py']},'sites':selected,'private_slots':slots,'cursor_origins':{hex(k):v for k,v in c.items()},'raw_scalar_reloads':{hex(k):v for k,v in loads.items()},'callback_preserves_eight_bytes':{hex(pc):memory['callback_disjoint'](0x1089,slot) for pc,slot in [(0x10b0,slots['0x10b0']),(0x10c4,slots['0x10c4'])]},'graph':ev}
(R/'proof-probe.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({k:d[k] for k in ['private_slots','cursor_origins','callback_preserves_eight_bytes']},sort_keys=True))
print('measured reloads scalar-selected',0x10b0 in loads,0x10c4 in loads)

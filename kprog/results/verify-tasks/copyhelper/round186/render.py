import importlib.util,sys,json,bisect,re
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper185');R=Path('/workspaces/kprog-raw/copyhelper185')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('render_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
D=Path('/workspaces/kprog-raw/copyhelper182/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text())
original_relation=g.x86_bounded_pair_reloads
def record_relation(*a,**kw):
 result=original_relation(*a,**kw)
 (R/'pair-relation.json').write_text(json.dumps(result,indent=2))
 return result
g.x86_bounded_pair_reloads=record_relation
text=g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
S=Path('/var/tmp/kprog-tmp/copyhelper186');S.mkdir(parents=True,exist_ok=True);(S/'attribution.bpf.c').write_text(text)
lines=text.splitlines();labels=[]
for i,line in enumerate(lines,1):
 m=re.match(r'\s*x86_l_([0-9a-f]+):',line)
 if m:labels.append((i,int(m[1],16)))
(R/'native-labels.json').write_text(json.dumps(labels))
(R/'native-insns.json').write_text(json.dumps([dict(P=hex(x.addr),mnemonic=x.mnemonic,operands=x.operands) for x in insns],indent=2))
print('rendered source lines',len(lines),'native labels',len(labels))

import importlib.util,sys,json
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit161');raw=Path('/workspaces/kprog-raw/xtetlimit161');sys.path.insert(0,str(root/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('generate_micro_sim_proofs',root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
old=Path('/workspaces/kprog-raw/xtetlimit160/candidate2-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
a=json.loads((old/'artifacts.json').read_text());i,f,e,r=g.parse_native_linked_program('trusted_x86',old)
original=g.boolean_result_fold;selected=[]
def record(*args,**kwargs):
 result=original(*args,**kwargs)
 if result:
  selected.append({k:v for k,v in result.items() if k in ('frame_restores','frame_restore_tags','frame_entry_saves')})
 return result
g.boolean_result_fold=record
text=g.render_program('trusted_x86',i,f,kind='raw',exit_addr=e,rodata16=r,program_section='kprobe/generic_kprobe_process_filter',trusted_map_bindings=[dict(m,native_symbol=m['name']) for m in a['maps']])
Path('/var/tmp/kprog-tmp/xtetlimit161/render.c').write_text(text)
(raw/'source-frame-evidence.json').write_text(json.dumps(selected,indent=2)+'\n');print('Rendered source and recorded frame proof facts.')

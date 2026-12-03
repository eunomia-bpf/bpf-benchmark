import sys,json,importlib.util,subprocess
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-atrlimit17')
sys.path.insert(0,str(w/'kprog'))
spec=importlib.util.spec_from_file_location('inspect_specializer',w/'kprog/arm64/trusted_specializer.py')
s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s;spec.loader.exec_module(s)
out=Path('/var/tmp/kprog-tmp/atrlimit17')
for post in ['BYpc61','JKA8lH']:
 d=Path('/workspaces/kprog-raw/atrlimit14/gen')/('arm64_qemu_corpus_19700101_000002_713901-post-'+post)
 a=json.loads((d/'artifacts.json').read_text())
 funcs,ro=s.gen.parse_native_linked_program(s.gen.Bench('trusted_arm64',a['symbol'],'raw'),d)
 text=s.gen.render_program('trusted_arm64',a['symbol'],funcs,'raw',rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']])
 text=text.replace('#include "../arm64_sim_local_bpf.h"', '#include '+json.dumps(str(w/'kprog/arm64/arm64_sim_local_bpf.h')))
 source=out/('post-'+post+'.bpf.c');source.write_text(text)

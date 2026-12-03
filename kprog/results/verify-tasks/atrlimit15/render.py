import sys,json,importlib.util
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-atrlimit15')
sys.path.insert(0,str(w/'kprog'))
spec=importlib.util.spec_from_file_location('atrlimit15_specializer',w/'kprog/arm64/trusted_specializer.py')
s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s;spec.loader.exec_module(s)
for post in ['BYpc61','JKA8lH']:
 d=Path('/workspaces/kprog-raw/atrlimit14/gen')/('arm64_qemu_corpus_19700101_000002_713901-post-'+post)
 a=json.loads((d/'artifacts.json').read_text())
 funcs,ro=s.gen.parse_native_linked_program(s.gen.Bench('trusted_arm64',a['symbol'],'raw'),d)
 text=s.gen.render_program('trusted_arm64',a['symbol'],funcs,'raw',rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']])
 out=Path('/var/tmp/kprog-tmp/atrlimit15')/('post-'+post+'.bpf.c');out.write_text(text)
 print(post,len(text),flush=True)
 lines=text.splitlines()
 with (Path('/workspaces/kprog-raw/atrlimit15')/('post-'+post+'-source-map.txt')).open('w') as f:
  for start,end in [(16960,17005),(16145,16164),(16870,16942)]:
   for n in range(start,end): f.write(f'{n+1}: {lines[n]}\n')

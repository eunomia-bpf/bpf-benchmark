from pathlib import Path
import sys,shutil,json
w=Path('/var/tmp/kprog-worktrees/kprog-xtetfilter14');sys.path.insert(0,str(w/'kprog/x86'));import trusted_specializer as t
out=Path('/var/tmp/kprog-tmp/xtetfilter14/audit');out.mkdir(parents=True,exist_ok=True)
d=Path('/workspaces/kprog-raw/xtetfilter11/round-advance/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX');shutil.copy2(d/'trusted_x86.proof.o',out/'trusted_x86.proof.o')
ins,fns,exit,ro=t.gen.parse_native_linked_program('trusted_x86',out);m=json.loads((d/'artifacts.json').read_text())
s=t.gen.render_program('trusted_x86',ins,fns,kind='raw',exit_addr=exit,rodata16=ro,program_section='kprobe',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in m['maps']])
(out/'render.c').write_text(s)
lines=s.splitlines();hits=[i for i,l in enumerate(lines) if 'memset' in l.lower()]
print('source lines',len(lines),'fill references',len(hits));print('\n'.join(f'{i+1}: {lines[i]}' for i in range(6955,min(6974,len(lines)))))

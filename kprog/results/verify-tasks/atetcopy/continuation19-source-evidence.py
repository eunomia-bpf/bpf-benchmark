from pathlib import Path
import sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy19');R=Path('/workspaces/kprog-raw/atetcopy19')
sys.path.insert(0,str(W/'kprog'))
from arm64 import trusted_specializer as t
row=(R/'requests.tsv').read_text().strip().split('\t');meta=json.loads(Path(row[5]).read_text());meta['section']='kprobe/trusted';t.declarations(meta);G=R/'gen'/(row[0]+'-'+row[2])
f,ro=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64',row[3],'raw'),G)
text=t.gen.render_program('trusted_arm64',row[3],f,t.context_kind(meta['prog_type']),rodata16=ro,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']])
lines=text.splitlines();out='\n'.join(f'{i+1}: {lines[i]}' for i in range(2283,2343))+'\n';(R/'generated-source-context.txt').write_text(out);print(out)

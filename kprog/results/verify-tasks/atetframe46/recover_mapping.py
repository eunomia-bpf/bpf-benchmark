from pathlib import Path
import sys,json,importlib.util,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe44')
sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as s
R=Path('/workspaces/kprog-raw/atetframe44')
rows=(R/'requests.tsv').read_text().strip().split('\t')
meta=json.loads(Path(rows[5]).read_text())
output=R/'packed/gen'/f'{rows[0]}-{rows[2]}'
g=s.gen
functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64',rows[3],'raw'),output)
functions=s.arm64_section_map_relocations(functions,Path(rows[4]),meta['maps'],isa=g)
text=g.render_program('trusted_arm64',rows[3],functions,s.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
text=s.arm64_masked_ranges(text,functions,isa=g)
lines=text.splitlines(); n=3841; row=lines[n-1]
labels=[(i+1,l.strip()) for i,l in enumerate(lines[:n]) if l.startswith('L') or '/*' in l]
p=Path('/workspaces/kprog-raw/atetframe46/instruction-evidence.json');d=json.loads(p.read_text());d['P_mapping_recovery']=dict(method='Render source in memory from retained native proof with candidate generator; no compilation or load',proof=str(output/'trusted_arm64.proof.o'),render_sha256=hashlib.sha256(text.encode()).hexdigest(),line=n,statement=row.strip(),preceding_labels=labels[-4:]);p.write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d['P_mapping_recovery']))

from pathlib import Path
import sys,json,re
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe281');R=Path('/workspaces/kprog-raw/atetframe281');OLD=Path('/workspaces/kprog-raw/atetframe279')
sys.path.insert(0,str(W/'kprog/arm64'));import trusted_specializer as t
out=Path('/var/tmp/kprog-tmp/atetframe281/source');out.mkdir(parents=True,exist_ok=True)
obj=next((OLD/'gen').glob('*/trusted_arm64.proof.o'));(out/obj.name).symlink_to(obj)
a=json.loads(next((OLD/'gen').glob('*/artifacts.json')).read_text())
f,ro=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64',a['symbol'],'raw'),out)
row=(OLD/'requests.tsv').read_text().strip().split('\t');native=Path(row[4]);f=t.arm64_section_map_relocations(f,native,a['maps'],isa=t.gen)
text=t.gen.render_program('trusted_arm64',a['symbol'],f,'raw',rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
text=t.arm64_masked_ranges(text,f,isa=t.gen);(out/'mapped.c').write_text(text)
lines=text.splitlines();i=19108
assert lines[i].strip()=='ARM64_SIM_BPF_CALL_bpf_map_lookup_elem();',lines[i]
label=next(s.strip() for s in reversed(lines[:i]) if re.match(r'arm64_l_[0-9a-f]+:',s));pc=int(label.split('_')[-1][:-1],16)
ins=next(iter(f.values()));near=[dict(P=hex(x.addr),raw=x.raw) for x in ins if pc-24 <= x.addr <= pc+24]
e=dict(request='post-BZEDvA',source_commit='df7cce5ecc032e2e4a1f6e416a2809f156a11531',B=57216,P=hex(pc),processed=16777217,frame=472,generated_line=i+1,native=near)
(R/'native-instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n');print(json.dumps(e))

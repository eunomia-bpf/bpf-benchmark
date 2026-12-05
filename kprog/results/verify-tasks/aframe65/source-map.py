from pathlib import Path
import importlib.util,sys,json,shutil
W=Path('/var/tmp/kprog-worktrees/kprog-aframe58');sys.path.insert(0,str(W/'kprog'))
s=importlib.util.spec_from_file_location('arm_source_map',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
r=Path('/workspaces/kprog-raw/aframe54/requests.tsv').read_text().splitlines()[0].split('\t');md=json.loads(Path(r[5]).read_text());g=Path('/var/tmp/kprog-tmp/aframe65-source');g.mkdir(parents=True,exist_ok=True)
shutil.copyfile('/workspaces/kprog-raw/aframe61/gen-packed/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o',g/'trusted_arm64.proof.o')
f,ro=m.gen.parse_native_linked_program(m.gen.Bench('trusted_arm64',r[3],'raw'),g)
f=m.arm64_section_map_relocations(f,Path(r[4]),md['maps'],isa=m.gen)
t=m.gen.render_program('trusted_arm64',r[3],f,m.context_kind(md['prog_type']),rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in md['maps']])
t=m.arm64_masked_ranges(t,f,isa=m.gen);(g/'trusted_arm64.bpf.c').write_text(t)
a=t.splitlines();out=[]
print('Reconstructed',len(a),'source lines')

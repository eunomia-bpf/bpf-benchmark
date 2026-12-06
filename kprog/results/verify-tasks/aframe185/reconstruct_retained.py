from pathlib import Path
import sys,types,subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-aframe185');R=Path('/workspaces/kprog-raw/aframe185');D=Path('/var/tmp/kprog-tmp/aframe185');REV='aa16b20cc85dd01d59865685080d5d5ba25441ab'
sys.path.insert(0,str(W/'kprog'));mod=types.ModuleType('verifier_shaping');mod.__file__=str(W/'kprog/verifier_shaping.py');sys.modules['verifier_shaping']=mod
historical=subprocess.check_output(['git','show',REV+':kprog/verifier_shaping.py'],cwd=W,text=True,stdin=subprocess.DEVNULL);exec(compile(historical,mod.__file__,'exec'),mod.__dict__)
sys.path.insert(0,str(W/'kprog/arm64'));import trusted_specializer as a
req=(R/'requests.tsv').read_text().rstrip('\n').split('\t');meta=json.loads(Path(req[5]).read_text());B=Path('/workspaces/kprog-raw/aframe180/gen')/(req[0]+'-'+req[2]);f,ro=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',req[3],'raw'),B);f=mod.arm64_section_map_relocations(f,Path(req[4]),meta['maps'],isa=a.gen)
t=a.gen.render_program('trusted_arm64',req[3],f,a.context_kind(meta['prog_type']),rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']]);t=mod.arm64_masked_ranges(t,f,isa=a.gen);(D/'reconstructed.bpf.c').write_text(t)
print('retained render lines',len(t.splitlines()),'alias exclusion',mod.arm64_stack_aliases_excluded([i for body in f.values() for i in body],a.gen.calls.indirect_targets([i for body in f.values() for i in body]),isa=a.gen),flush=True)

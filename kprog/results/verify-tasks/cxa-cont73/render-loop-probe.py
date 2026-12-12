"""Compare source-region plans using retained native proof bytes; compile and load nothing."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
work=Path(sys.argv[1]);label=sys.argv[2]
sys.path[:0]=[str(work/'kprog/arm64'),str(work/'kprog')]
import trusted_specializer as specializer
from verifier_shaping import arm64_section_map_relocations
from trusted_service import normalize
R=Path('/workspaces/kprog-raw/cxa-arg64')
results=[]
for row in [line.split('\t') for line in (R/'requests.tsv').read_text().splitlines()]:
 key=row[0]+'-'+row[2];directory=R/'gen'/key;metadata=normalize(json.loads(Path(row[5]).read_text()));g=specializer.gen;start=time.monotonic()
 functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64',row[3],'raw'),directory)
 functions=arm64_section_map_relocations(functions,Path(row[4]),metadata['maps'],isa=g)
 source=g.render_program('trusted_arm64',row[3],functions,specializer.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=metadata['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'])for m in metadata['maps']])
 results.append(dict(request=key,source_chars=len(source),source_sha256=hashlib.sha256(source.encode()).hexdigest(),iterator_loops=source.count('bpf_for('),countdowns=source.count('bpf_for(__a64_countdown_iter'),qword_loops=source.count('bpf_for(__a64_qword_iter'),seconds=round(time.monotonic()-start,3),source_commit=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()))
(R/('render-loop-'+label+'.json')).write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))

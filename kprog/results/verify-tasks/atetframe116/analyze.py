from pathlib import Path
import sys, importlib.util, json, re, struct, hashlib, gzip, subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe116');OLD=Path('/workspaces/kprog-raw/atetframe114');W=Path(sys.argv[1])  # Candidate source tree restored through coordinator/wt.sh.
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA';G=OLD/'gen'/key
candidate='7f38dc1d028714d67d62759f6714d697976259dd'
subprocess.run(['git','-C',str(W),'diff','--exit-code',candidate,'HEAD','--','kprog/arm64','kprog/trusted_generation.py','kprog/trusted_service.py'],stdin=subprocess.DEVNULL,check=True,stdout=subprocess.DEVNULL)
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('atetframe116_reader',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);isa=m.gen
from trusted_service import normalize
row=(OLD/'requests.tsv').read_text().splitlines()[0].split('\t');metadata=normalize(json.loads(Path(row[5]).read_text()));native=Path(row[4])
functions,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G)
functions=m.arm64_section_map_relocations(functions,native,metadata['maps'],isa=isa)
text=isa.render_program('trusted_arm64',row[3],functions,m.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=metadata['section'],trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size'],allocator_target=m.configured_target()) for x in metadata['maps']])
text=m.arm64_masked_ranges(text,functions,isa=isa)
text=text.replace('#include "../arm64_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/arm64/arm64_sim_local_bpf.h')))
lines=text.splitlines();evidence=json.loads((OLD/'instruction-evidence.json').read_text());record=evidence['line_record'];assert lines[record['line']-1]==record['statement']
window=json.loads((R/'btf-source-window.json').read_text());assert all(lines[x['line']-1]==x['statement'] for x in window)
label=None
for line in lines[:record['line']]:
 if re.match(r'^arm64_l_[0-9a-f]+:',line):label=line.split(':')[0]
assert label is not None
pc=int(label.removeprefix('arm64_l_'),16)
from arm64_map_value_provenance import map_value_intervals
insns=[i for fn in functions.values() for i in fn];contexts={}
facts=map_value_intervals(isa,insns,[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in metadata['maps']],context_states=contexts,entry_context=True,entry_pc=insns[0].addr)
near=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands,relocation=i.reloc_symbol,facts={k:v for k,v in facts.get(i.addr,{}).items() if isinstance(k,str) and k in ('ARM64_X0','ARM64_X1','ARM64_X8','ARM64_X19','ARM64_X20','ARM64_X30')}) for i in insns if pc-16<=i.addr<=pc+12]
evidence.update(P=hex(pc),native_label=label,source_mapping_method='Re-render retained native proof with unchanged candidate source; assert all 27 BTF line records in the source window match exact line numbers and text.',btf_window_records=len(window),native_instructions=near)
idx=record['line']-1
start=next(i for i in range(idx,-1,-1) if lines[i].startswith(label+':'))
evidence['source_block']=lines[start:idx+1]
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
# Retain only the bounded relevant checker instruction records, without a second load.
log=gzip.open(json.loads((OLD/'load-results.json').read_text())[0]['log'],'rt',errors='replace').read();ls=log.splitlines();hits=[i for i,l in enumerate(ls) if re.match(r'\s*167622:',l)]
(R/'checker-instruction-context.json').write_text(json.dumps(dict(B=167622,records=[ls[max(0,i-5):i+5] for i in hits]),indent=2)+'\n')
proof=G/'trusted_arm64.proof.o';old=Path('/workspaces/kprog-raw/atetframe110/gen')/key/proof.name
identity=dict(new_path=str(proof),new_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),old_path=str(old),old_exists=old.exists())
if old.exists():identity.update(old_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),same=old.read_bytes()==proof.read_bytes())
(R/'native-proof-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
print('Mapped B167622 to P'+hex(pc)+'; '+str(len(window))+' exact BTF source-line matches; retained verdict only.')
print('Native proof comparison available:',old.exists(),'; same:',identity.get('same'))

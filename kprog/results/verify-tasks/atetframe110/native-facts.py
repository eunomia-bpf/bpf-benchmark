from pathlib import Path
import sys, json, importlib.util
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe110');sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('atetframe110_native',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);isa=m.gen
R=Path('/workspaces/kprog-raw/atetframe110');old=Path('/workspaces/kprog-raw/atetframe104/bytes/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA')
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');metadata=json.loads(Path(row[5]).read_text());native=Path(row[4])
functions,_=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),old)
functions=m.arm64_section_map_relocations(functions,native,metadata['maps'],isa=isa)
insns=[i for fn in functions.values() for i in fn]
from arm64_map_value_provenance import map_value_intervals
contexts={};facts=map_value_intervals(isa,insns,[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in metadata['maps']],context_states=contexts,entry_context=True,entry_pc=insns[0].addr)
pcs=[0,0x438,0x43c,0x440,0x444]
out=dict(native_entry=insns[0].addr,source_commit=(R/'candidate-commit.txt').read_text().strip(),instructions=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands,relocation=i.reloc_symbol,facts={k:v for k,v in facts.get(i.addr,{}).items() if isinstance(k,str) and k in ['ARM64_X0','ARM64_X1','ARM64_X2','ARM64_X19']}) for i in insns if i.addr in pcs])
(R/'native-context-facts.json').write_text(json.dumps(out,indent=2)+'\n')
for i in out['instructions']:print(i)

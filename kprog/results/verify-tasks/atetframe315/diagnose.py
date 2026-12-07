from pathlib import Path
import sys,json,struct,re,bisect,subprocess,importlib.util
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe313');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe315')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('task_specializer',W/'kprog/arm64/trusted_specializer.py');sp=importlib.util.module_from_spec(spec);spec.loader.exec_module(sp);isa=sp.gen
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2]
G=R/'gen'/key
functions,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G)
from trusted_service import normalize
meta=normalize(json.loads(Path(row[5]).read_text()))
from verifier_shaping import arm64_section_map_relocations,arm64_masked_ranges
functions=arm64_section_map_relocations(functions,Path(row[4]),meta['maps'],isa=isa)
bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'],allocator_target=sp.configured_target()) for m in meta['maps']]



from verifier_shaping import arm64_difference_inductions
all_insns=[i for body in functions.values() for i in body]
pred={i.addr+4:{None} for i in all_insns if i.mnemonic in {'bl','blr'}}
for i in all_insns:
 if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
  if not i.reloc_symbol:
   pred.setdefault(isa.branch_target(i.operands[-1]),set()).add(i.addr)
changes={hex(body[k].addr):v for body in functions.values() for k,v in arm64_difference_inductions(body,isa=isa,predecessors=pred).items()}
Path('/workspaces/kprog-raw/atetframe315/induction-sites.json').write_text(json.dumps(changes,indent=2)+'\n')
print('native substitution sites',list(changes))

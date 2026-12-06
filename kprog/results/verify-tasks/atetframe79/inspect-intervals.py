from pathlib import Path
import sys,json,importlib.util
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe79')
spec=importlib.util.spec_from_file_location('atetframe79_specializer',W/'kprog/arm64/trusted_specializer.py')
ts=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ts;spec.loader.exec_module(ts)
g=ts.gen
D=Path('/workspaces/kprog-raw/atetframe63/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ')
functions,_=g.parse_native_linked_program(g.Bench('trusted_arm64','generic_retkprobe_filter_arg','raw'),D)
insns=[i for f in functions.values() for i in f]
from verifier_shaping import Arm64RangeProvenance
obj=Arm64RangeProvenance.__new__(Arm64RangeProvenance);obj.isa=g
metadata=json.loads((D/'artifacts.json').read_text());bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in metadata['maps']]
facts=obj.map_value_intervals(insns,bindings)
facts={pc:{str(k):v for k,v in state.items()} for pc,state in facts.items()}
pcs=[0x24,0x30,0x34,0x3c,0x14c,0x150,0x1ac,0x42c,0x4a4,0x2fc0,0x2fd8,0x2fdc,0x2fe0,0x2fe4]
summary={'source':str(W),'instruction_count':len(insns),'facts_at':{hex(pc):facts.get(pc) for pc in pcs},'relevant_relocations':[{'pc':hex(i.addr),'relocation':i.reloc_symbol} for i in insns if i.addr in {0x24,0x28,0x2c,0x30}],'entry_roots':[hex(i.addr) for i in insns if i.mnemonic=='bl' and not i.reloc_symbol and g.branch_target(i.operands[-1])==0x2fc0]}
Path('/workspaces/kprog-raw/atetframe79/receipt/interval-transport.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'instructions':len(insns),'map_origin_at_0x3c':facts.get(0x3c),'target_state_at_0x2fdc':facts.get(0x2fdc),'target_state_at_0x2fe4':facts.get(0x2fe4)}))

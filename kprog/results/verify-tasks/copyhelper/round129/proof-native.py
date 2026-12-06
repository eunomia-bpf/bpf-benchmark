"""Read instruction coordinates from the retained source-proof object."""
import importlib.util,sys,json
from pathlib import Path
root=Path('/workspaces/repository');sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('coordinate_isa',root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
insns,*_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
rows=[dict(P=hex(i.addr),end=hex(i.end_addr),mnemonic=i.mnemonic,operands=i.operands) for i in insns if any(a<=i.addr<b for a,b in [(0x4500,0x4589),(0x4640,0x4664),(0x46cb,0x4789)])]
Path('/workspaces/kprog-raw/copyhelper129/proof-native-dependencies.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:
 if r['P'] in {'0x455f','0x4644','0x4648','0x4650','0x4725','0x4729','0x472c','0x472f','0x4735','0x4778'}:print(r)
print('retained-proof dependency instructions',len(rows))

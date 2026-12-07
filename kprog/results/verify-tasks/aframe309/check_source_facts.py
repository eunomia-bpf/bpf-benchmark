import sys,json
from pathlib import Path
from types import SimpleNamespace as N
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-aframe309/kprog')
from verifier_shaping import Arm64RangeProvenance
results=[]
for alias,ghost in [(False,False),(True,False),(False,True),(None,False)]:
 p=object.__new__(Arm64RangeProvenance)
 p.insns=[N(addr=0x90,mnemonic='str',operands=['x8','[sp, #72]'])]
 for a in ['skb_ends','nonstack_fills','zero_tails','intervals','branches','loads','next_by_addr','targets_by_addr','rodata_idents','reloc_idents']:setattr(p,a,{})
 p.all_addrs={0x90}
 p.nonstack_states={0x90:N(aliases=[alias]*32,ghost=[ghost]*32)}
 p.isa=N(target_register=lambda s:8,parse_mem=lambda a,i:N(base='ARM64_SP'),reg_const=lambda s:'ARM64_X8',calls=N(append_insn=lambda out,*args:out.append('native-store')))
 lines=[]
 selected=p.append_access_range(lines,0,set())
 results.append(dict(alias=alias,ghost=ghost,selected=selected,coordinate_conversion_omitted='#define ARM64_SIM_L_KNOWN_NONCOORD_STORE 1' in lines,native_stores=lines.count('native-store')))
Path('/workspaces/kprog-raw/aframe309/source-fact-checks.json').write_text(json.dumps(results,indent=2)+'\n')
for r in results:print(r)

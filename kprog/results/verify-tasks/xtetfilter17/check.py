from pathlib import Path
import sys,dataclasses,json
sys.path.insert(0,str(Path.cwd()/'kprog/x86'));import trusted_specializer as t
from verifier_shaping import x86_two_latch_countdown
p=Path('/workspaces/kprog-raw/xtetfilter15/round-finite/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
insns,_,_=t.gen.parse_native_link_blob('trusted_x86',p)
r=x86_two_latch_countdown(insns,isa=t.gen)
assert set(r)=={0x2193,0x219a,0x238d},list(map(hex,r))
assert not x86_two_latch_countdown(insns,isa=t.gen,incoming=[0x2288])
modified=[dataclasses.replace(i,operands=('r12d','0x0')) if i.addr==0x218d else i for i in insns]
assert not x86_two_latch_countdown(modified,isa=t.gen)
print(json.dumps(dict(recognized=list(map(hex,r)),external_entry_rejected=True,zero_count_rejected=True)))
Path('/workspaces/kprog-raw/xtetfilter17/check.json').write_text(json.dumps(r,indent=2))

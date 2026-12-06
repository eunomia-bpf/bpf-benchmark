import sys, importlib.util, json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe174')
sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer
from verifier_shaping import Arm64RangeProvenance
isa=trusted_specializer.gen
base=[('ldr',('x9','[x0, #208]')),('ldp',('w10','w11','[x0, #112]')),('sub',('w10','w10','w11'))]
def run(extra, expected, name):
    instructions=base+extra+[('ret',())]
    ins=[isa.NativeInsn(n*4,op,args,'') for n,(op,args) in enumerate(instructions)]
    obj=object.__new__(Arm64RangeProvenance);obj.isa=isa;obj.skb_ends={}
    obj.skb_headlen_guards(ins,{}, {})
    assert bool(obj.skb_ends)==expected,(name,obj.skb_ends)
    return {'case':name,'recognized':bool(obj.skb_ends)}
add=('add',('x10','x9','x10'))
cases=[run([add],True,'linear-end'),run([('mov',('x12','x10')),('add',('x10','x9','x12'))],True,'headlen-copy'),run([('mov',('w9','w9')),add],False,'data-truncation'),run([('mov',('x10','#0')),add],False,'length-clobber'),run([('bl',('0x0',)),add],False,'call'),run([('str',('w11','[x0, #112]')),add],False,'packet-store'),run([('add',('x10','x9','x10','lsl #1'))],False,'shifted-add')]
Path('/workspaces/kprog-raw/aframe174/unit.json').write_text(json.dumps(cases,indent=2)+'\n')
print('focused cases passed:',len(cases))

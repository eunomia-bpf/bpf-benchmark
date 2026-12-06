import importlib.util,sys,json,os,re
from pathlib import Path
from types import SimpleNamespace as I
W=Path(os.environ.get('KPROG_WORKTREE','/var/tmp/kprog-worktrees/kprog-aframe256'));sys.path.insert(0,str(W/'kprog'))
import verifier_shaping as vs
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
def ins(pc,op,*args):return I(addr=pc,mnemonic=op,operands=args)
pair={('x9','x10',16)}
def check(body,want):assert vs.arm64_copy_register_pairs(body,body[-1].addr,isa=ts.gen)==want
check([ins(0,'add','x10','x9','#16'),ins(4,'nop')],pair)
check([ins(0,'sub','x9','x10','#16'),ins(4,'nop')],pair)
for op,args in [('mov',('w9','w0')),('bl',('0x100',)),('str',('x0','[x9], #8')),('mystery',('x10',))]:
 check([ins(0,'add','x10','x9','#16'),ins(4,op,*args),ins(8,'nop')],set())
check([ins(0,'b.eq','0xc'),ins(4,'add','x10','x9','#16'),ins(8,'b','0x10'),ins(12,'sub','x9','x10','#16'),ins(16,'nop')],pair)
check([ins(0,'b.eq','0xc'),ins(4,'add','x10','x9','#16'),ins(8,'b','0x10'),ins(12,'nop'),ins(16,'nop')],set())
check([ins(0,'add','x10','x9','#16'),ins(4,'cbnz','x0','0x4'),ins(8,'nop')],pair)
check([ins(0,'add','w10','w9','#16'),ins(4,'nop')],set())
check([ins(0,'add','x10','x9','#16'),ins(4,'br','x0'),ins(8,'nop')],set())
body=ts.gen.parse_flat_instructions(Path('/workspaces/kprog-raw/aframe251/P-disassembly.txt').read_text())
actual=vs.arm64_copy_register_pairs(body,0x3cc4,isa=ts.gen);assert actual==pair
print('11 native-CFG unit cases pass; request loop pair:',sorted(actual))
# Canonical ADD retains the raw coordinate/tag; SUB uses a materialized
# native value except for STACK. Include distinct stack and return bases.
tags=dict(re.findall(r'#define ARM64_SIM_TAG_(STACK|RETURN) (\d+)U', (W/'kprog/arm64/arm64_sim_local_bpf.h').read_text())); stack_tag=int(tags['STACK']); return_tag=int(tags['RETURN'])
mask=(1<<64)-1;cases=0
for stack in [0,0x100000000000,mask-15]:
 for ret in [0,0x200000000000,mask-31]:
  def native(bits,tag):return (bits+({stack_tag:stack,return_tag:ret}.get(tag,0)))&mask
  for tag in range(11):
   for bits in [0,1,15,16,17,(1<<32)-1,1<<32,mask-16,mask-1,mask]:
    for form in ['ADD','SUB']:
     if form=='ADD':lo=(bits,tag);hi=((bits+16)&mask,tag)
     else:
      hi=(bits,tag);lo=(((bits if tag==stack_tag else native(bits,tag))-16)&mask,tag if tag==stack_tag else 0)
     restored=(((native(*hi) if lo[1]==0 else hi[0])-16)&mask,lo[1])
     assert restored==lo,(stack,ret,tag,bits,form,restored,lo)
     cases+=1
print('materialized/raw reconstruction cases:',cases)
Path('/workspaces/kprog-raw/aframe256/pair-evidence.json').write_text(json.dumps({'native_instructions':len(body),'loop':'0x3cc4','pairs':sorted(actual),'cfg_cases':11,'materialization_cases':cases,'stack_tag':stack_tag,'return_tag':return_tag},indent=2)+'\n')

import runpy,sys,json
from pathlib import Path
from dataclasses import replace
sys.argv=['probe.py','/var/tmp/kprog-worktrees/kprog-copyhelper171','/workspaces/kprog-raw/copyhelper171']
d=runpy.run_path('/workspaces/kprog-raw/copyhelper171/probe.py')
isa,main,pair=d['isa'],d['main'],d['pair']
from verifier_shaping import x86_copy_endpoint_transport,x86_seven_copy_loops
checks=[]
def check(name,body=main,incoming=()):
 facts=x86_copy_endpoint_transport(body,{0x10b0:pair},isa=isa,incoming=incoming)
 assert 0x1252 not in facts,(name,facts)
 checks.append(dict(case=name,result=True))
def mutated(pc,**kw):return [replace(i,**kw) if i.addr==pc else i for i in main]
assert d['facts'][0x1252]['endpoint']==4095
assert d['facts'][0x1252]['cases']==2048
check('unknown-tail-entry',incoming={0x1250})
check('unknown-loop-entry',incoming={0x1138})
check('cursor-clobber',mutated(0x10e4,operands=('r15','r14')))
check('changed-count-construction',mutated(0x10d6,mnemonic='add'))
check('changed-step',mutated(0x1144,operands=('rsi','0x18')))
check('nonzero-initial-counter',mutated(0x1133,mnemonic='mov',operands=('ecx','0x1')))
check('changed-count-guard',mutated(0x112e,mnemonic='ja'))
check('partial-count-write',mutated(0x110c,operands=('r12w','ax')))
check('guard-flags-clobber',mutated(0x1126,mnemonic='test',operands=('r8','r8')))
# Direct native loop simulation checks its induction and final comparison.
iterations=0
for count in range(8,4097):
 counter=0
 while True:
  index=counter;counter=index+8;index+=16;iterations+=1
  if index>count:break
 assert counter==count&~7 and index==counter+8
checks.append(dict(case='native-seven-loop-induction',counts=4089,iterations=iterations,result=True))
# Every conditional tail endpoint, including modular pointer wrap.
values=0
for remaining in range(4097):
 count=(4096-remaining)&4095 if remaining else 0
 if count&1:
  index=count&~1
  for base in (0,1,4095,1<<63,(1<<64)-4096,(1<<64)-1):
   assert (base+remaining+index)&((1<<64)-1)==(base+4095)&((1<<64)-1)
   values+=1
checks.append(dict(case='endpoint-and-pointer-wrap',cases=values,result=True))
Path('/workspaces/kprog-raw/copyhelper171/focused.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(dict(checks=len(checks),all_pass=True,endpoint=4095,tail_cases=2048,induction_iterations=iterations,pointer_cases=values)))

assert d['facts'][0x1238]['endpoints'] == [4093,4094]
assert d['facts'][0x1238]['endpoint'] == 4094
assert d['facts'][0x1238]['residue_mask'] == 1
assert d['facts'][0x1238]['cases'] == 2048
assert d['facts'][0x1238]['width'] == 16
halfchecks=[]
def halfcheck(name,body=main,incoming=()):
 facts=x86_copy_endpoint_transport(body,{0x10b0:pair},isa=isa,incoming=incoming)
 assert 0x1238 not in facts,(name,facts)
 halfchecks.append(name)
halfcheck('unknown-halfword-entry',incoming={0x1236})
halfcheck('unknown-loop-entry',incoming={0x1138})
halfcheck('cursor-clobber',mutated(0x10e4,operands=('r15','r14')))
halfcheck('changed-count-construction',mutated(0x10d6,mnemonic='add'))
halfcheck('changed-step',mutated(0x1144,operands=('rsi','0x18')))
halfcheck('nonzero-initial-counter',mutated(0x1133,mnemonic='mov',operands=('ecx','0x1')))
halfcheck('changed-count-guard',mutated(0x112e,mnemonic='ja'))
halfcheck('partial-count-write',mutated(0x110c,operands=('r12w','ax')))
halfcheck('guard-flags-clobber',mutated(0x1126,mnemonic='test',operands=('r8','r8')))
halfcheck('clobbered-halfword-index',mutated(0x1236,operands=('edx','r8d')))
halfcheck('wrong-halfword-bit',mutated(0x122e,operands=('al','0x1')))
halfcheck('out-of-interval-address',mutated(0x1236,mnemonic='or',operands=('edx','0x2000')))
# The residue expression preserves exact modular addresses, both bytes and
# every source start, including wrap of the pointer's numeric representation.
counts={};cases=0
for remaining in range(4097):
 count=(4096-remaining)&4095 if remaining else 0
 if count&2:
  original=remaining+(count&~3);equal=4094-(remaining&1)
  assert original==equal and equal+1<4096
  counts[equal]=counts.get(equal,0)+1
  for base in (0,1,4095,1<<63,(1<<64)-4096,(1<<64)-1):
   for byte in (0,1):
    assert (base+original+byte)&((1<<64)-1)==(base+equal+byte)&((1<<64)-1)
    cases+=1
assert counts=={4093:1024,4094:1024}
result=dict(all_pass=True,negative_cases=halfchecks,source_starts=counts,modular_byte_cases=cases,fact=d['facts'][0x1238])
Path('/workspaces/kprog-raw/copyhelper171/halfword-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))

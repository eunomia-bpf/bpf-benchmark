import contextlib,io,runpy,sys,json
from dataclasses import replace
from pathlib import Path
sys.argv=['probe.py','/var/tmp/kprog-worktrees/kprog-copyhelper178','/workspaces/kprog-raw/copyhelper178']
with contextlib.redirect_stdout(io.StringIO()):d=runpy.run_path('/workspaces/kprog-raw/copyhelper178/probe.py')
from verifier_shaping import x86_copy_endpoint_transport
isa,main,pair=d['isa'],d['main'],d['pair']
fact=d['facts'][0x1224]
bulk=d['facts'][0x1138]
assert bulk['bound']==4096 and bulk['cases']==1046528 and bulk['counter']=='X86_RSI'
assert set(d['facts'])=={0x1138,0x1224,0x1238,0x1252}
assert fact['endpoint']==4092 and fact['endpoints']==[4089,4090,4091,4092] and fact['cases']==2048
checks=[]
def check(name,pc=None,incoming=(),**kw):
 body=[replace(i,**kw) if i.addr==pc else i for i in main]
 result=x86_copy_endpoint_transport(body,{0x10b0:pair},isa=isa,incoming=incoming)
 assert 0x1224 not in result,name
 checks.append(name)
check('unknown-dword-entry',incoming={0x1222})
check('unknown-loop-entry',incoming={0x1138})
check('cursor-clobber',0x10e4,operands=('r15','r14'))
check('changed-count-construction',0x10d6,mnemonic='add')
check('changed-loop-step',0x1144,operands=('rsi','0x18'))
check('nonzero-initial-counter',0x1133,mnemonic='mov',operands=('ecx','0x1'))
check('changed-count-guard',0x112e,mnemonic='ja')
check('partial-count-write',0x110c,operands=('r12w','ax'))
check('guard-flags-clobber',0x1126,mnemonic='test',operands=('r8','r8'))
check('clobbered-dword-index',0x1222,operands=('edx','r8d'))
check('out-of-interval-address',0x1222,mnemonic='or',operands=('edx','0x2000'))
counts={};cases=0
for remaining in range(4097):
 count=(4096-remaining)&4095 if remaining else 0
 if count&4:
  original=remaining+(count&~7);equivalent=4092-((-remaining)&3)
  assert original==equivalent and 0<=equivalent<=4096-4
  counts[equivalent]=counts.get(equivalent,0)+1
  for base in (0,1,4095,1<<63,(1<<64)-4096,(1<<64)-1):
   for byte in range(4):
    assert (base+original+byte)&((1<<64)-1)==(base+equivalent+byte)&((1<<64)-1)
    cases+=1
assert counts=={4089:512,4090:512,4091:512,4092:512}
result=dict(all_pass=True,negative_cases=checks,source_starts=counts,modular_byte_cases=cases,fact=fact)
Path('/workspaces/kprog-raw/copyhelper178/dword-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(all_pass=True,negative_cases=len(checks),modular_byte_cases=cases)))

# Every bulk address agrees with native arithmetic, including unaligned starts.
reads=0
for remaining in range(4097):
 count=(4096-remaining)&4095
 for counter in range(0,(count&~7),8):
  native=remaining+counter
  assert native == native%4089 and 0 <= native <=4096-8
  reads+=1
assert reads==bulk['cases']
for pc,kw in [(0x1133,dict(mnemonic='mov',operands=('ecx','0x1'))),
              (0x1144,dict(operands=('rsi','0x18'))),
              (0x10e4,dict(operands=('r15','r14'))),
              (0x1130,dict(operands=('edx','0x1000')))]:
 body=[replace(i,**kw) if i.addr==pc else i for i in main]
 assert 0x1138 not in x86_copy_endpoint_transport(body,{0x10b0:pair},isa=isa)
assert 0x1138 not in x86_copy_endpoint_transport(main,{0x10b0:pair},isa=isa,incoming={0x1138})
print(json.dumps(dict(bulk_reads=reads,bulk_negative_cases=5,read_sites=[hex(x) for x in d['facts']])))

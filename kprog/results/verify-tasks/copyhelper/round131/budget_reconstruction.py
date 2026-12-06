"""Check origin-sensitive reconstruction at continuation and exhaustion exits."""
import json,sys,itertools
from pathlib import Path
M=(1<<64)-1
rows=json.loads(Path(sys.argv[1]).read_text());by={int(r['P'],16):r for r in rows}
# Check the zero-sentinel branch occurs before subtraction in all four regions.
regions=[(0x4287,0x428d,0x4293,0x4298,0x429a,0x429f,0x42a1,0x42a6),(0x4474,0x447a,0x4480,0x4485,0x4487,0x448c,0x448e,0x4493),(0x4648,0x464e,0x4650,0x4655,0x4657,0x465c,0x465e,0x4663),(0x47da,0x47e0,0x47e2,0x47e7,0x47e9,0x47ee,0x47f0,0x47f5)]
for cmp,zero,sub,cont,exhausted,clear,store,nextpc in regions:
 assert by[cmp]['op']=='cmp' and by[cmp]['args']==['QWORD PTR [rsp+0x28]','0x0']
 assert by[zero]['op']=='je' and int(by[zero]['args'][0].split()[0],16)==clear
 assert by[sub]['op']=='sub' and by[sub]['args'][0]=='QWORD PTR [rsp+0x28]'
 assert by[cont]['op']=='jne' and int(by[cont]['args'][0].split()[0],16)==nextpc
 assert by[exhausted]['op']=='jmp' and int(by[exhausted]['args'][0].split()[0],16)==0x62c
 assert (by[clear]['op'],by[clear]['args'])==('xor',['eax','eax'])
 assert (by[store]['op'],by[store]['args'])==('mov',['QWORD PTR [rsp+0x28]','rax'])
# Each native stage adds its selected length; a nonzero budget is decremented.
counts=dict(continuation=0,exhausted=0,sentinel=0)
for t0,b0,declared in itertools.product((0,1,M-4094,M), (0,1,2,8,4094,8188,M), itertools.product((0,1,2,7,8,4093,4094),repeat=4)):
 total=t0;budget=b0;progress=0
 for size in declared:
  length=min(size,budget) if budget else size
  prior=total;total=(total+length)&M;progress+=length
  old_budget=budget
  if budget:budget-=length
  # This is a representation theorem conditional on retaining the origin values.
  reconstructed=(t0+(b0-budget if b0 else progress))&M
  assert reconstructed==total
  # Raw pre-ADD register and its original ADD input must remain available.
  assert ((reconstructed-length)&M)==prior
  if old_budget and not budget:
   counts['exhausted']+=1;assert progress==b0;break
  counts['sentinel' if not b0 else 'continuation']+=1
# Current zero budget is compatible with two distinct exit histories.
example=[dict(origin_budget=0,current_budget=0,progress=7,exit='continuation'),dict(origin_budget=7,current_budget=0,progress=7,exit='exhausted')]
report=dict(cases=counts,regions=[[hex(p) for p in r] for r in regions],reconstruction={'nonzero_origin':'T0 + B0 - current_budget modulo 2^64','zero_sentinel_origin':'T0 + accumulated_selected_lengths modulo 2^64'},zero_budget_histories=example,scope='Scalar representation lemma; native origin capture and preserved storage are not established.',production_transformation=False)
Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(counts,sort_keys=True))

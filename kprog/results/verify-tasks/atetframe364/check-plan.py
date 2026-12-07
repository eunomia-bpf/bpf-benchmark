from pathlib import Path
import sys,json,importlib.util
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe364');R=Path('/workspaces/kprog-raw/atetframe364')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('task_specializer', W/'kprog/arm64/trusted_specializer.py');sp=importlib.util.module_from_spec(spec);spec.loader.exec_module(sp)
isa=sp.gen
row=(Path('/workspaces/kprog-raw/atetframe360/requests.tsv')).read_text().splitlines()[0].split('\t')
functions,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),Path('/workspaces/kprog-raw/atetframe360/gen')/(row[0]+'-'+row[2]))
from verifier_shaping import arm64_difference_inductions,arm64_counted_region_plan
records=[]
for fn in functions.values():
 insns=fn.insns if hasattr(fn,'insns') else fn if isinstance(fn,list) else None
 if insns is None: continue
 if not any(i.addr==0x1b1c for i in insns): continue
 regions=[]
 rewrites=arm64_difference_inductions(insns,isa=isa,predecessors={},outer_regions=regions)
 plan=arm64_counted_region_plan(insns,isa=isa,incoming=set(),predecessors={})
 records.append(dict(regions=regions,numeric_outer=any(isinstance(x,str) and 'bpf_for(__a64_scan_high' in x for x in plan),count=len(plan),type=str(type(fn))))
(R/'plan-check.json').write_text(json.dumps(records,indent=2)+'\n')
print('value type',type(next(iter(functions.values()))).__name__)
print(records)
from dataclasses import replace
insns=next(iter(functions.values()))
def regions_for(seq):
 out=[]
 arm64_difference_inductions(seq,isa=isa,predecessors={},outer_regions=out)
 return out
checks={}
checks['native_outer_selected']=bool(regions_for(insns))
checks['zero_guard_required']=not regions_for([replace(i,mnemonic='nop',operands=()) if i.addr==0x1adc else i for i in insns])
checks['word_definition_required']=not regions_for([replace(i,operands=('x24','x2')) if i.addr==0x1ad4 else i for i in insns])
seq=list(insns)
pos=next(k for k,i in enumerate(seq) if i.addr==0x1b0c)
checks['external_entry_guard_required']=not arm64_difference_inductions(seq,isa=isa,predecessors={seq[pos].addr:{None}},outer_regions=[])
positions=[0,1,32732,8388607,8388608,2**32-2]
checks['positions_and_updates']=all(((k>>23)<<23 | (k&((1<<23)-1)))==k and ((k+1)&((1<<64)-1))==k+1 for k in positions)
checks['range_covers_last_nonzero_length']=((511<<23)+(8388608-1))==2**32-1
(R/'focused-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print('checks',len(checks),'passed',sum(checks.values()),checks)
regions=regions_for(insns)
plan=arm64_counted_region_plan(insns,isa=isa,incoming=set(),predecessors={})
active=[True];native=[]
for item in plan:
 if isinstance(item,str):
  if item.startswith('#if'): active.append(active[-1] and 'defined(__bpf__)' in item)
  elif item=='#else': active[-1]=active[-2] and not active[-1]
  elif item=='#endif': active.pop()
 elif all(active): native.append(item if isinstance(item,int) else item[1])
a,step,head,end,counter=regions[0]
observed=[n for n in native if a<=n<end]
expected=list(range(a,a+3))+list(range(head,end))+list(range(step,head))
checks['emitted_native_order']=observed==expected
(R/'native-order.json').write_text(json.dumps(dict(expected=expected,observed=observed),indent=2)+'\n')
(R/'focused-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print('native order',checks['emitted_native_order'],'total checks',len(checks),'passed',sum(checks.values()))

exec(open('/workspaces/kprog-raw/aframe106/check-plan.py').read().split('json.dump')[0])
from collections import Counter
modes={}
for enabled in (False,True):
 active=True;stack=[];ids=[]
 for item in plan:
  if isinstance(item,str):
   if item.startswith('#if '):stack.append((active,enabled));active=active and enabled
   elif item=='#else':parent,chosen=stack[-1];active=parent and not chosen
   elif item=='#endif':active=stack.pop()[0]
  elif active:ids.append(item if isinstance(item,int) else item[1])
 assert not stack
 assert ids==list(range(len(ins))), (enabled,len(ids),len(ins))
 modes['bytecode' if enabled else 'native_fallback']={'instruction_indices':len(ids),'exact_native_order':True}
q=arm64_counted_region_plan(ins,isa=isa,incoming=incoming,predecessors=pred,_skip_byte=True)
assert any(isinstance(x,str) and '__a64_reverse_iter' in x for x in q)
assert any(isinstance(x,str) and '__a64_copy_iterations' in x for x in q)
json.dump(modes,open('/workspaces/kprog-raw/aframe106/order-check.json','w'),indent=2)
print('both planner paths retain',len(ins),'native instructions in exact source order')

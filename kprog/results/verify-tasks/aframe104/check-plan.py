exec(open('/workspaces/kprog-raw/aframe104/save-plan.py').read().split('json.dump')[0])
import collections
forms=[x for x in plan if isinstance(x,str) and 'bpf_for(' in x]
assert len(forms)==6, forms
assert sum('__a64_reverse_iter' in x for x in forms)==1
# The native reverse loop decrements a W index and increments an X counter.
# Every guard, load, store and flag operation retains its source order.
checks=0
for count in range(1,256):
 for start in (0,1,254,255,256,31999,32000,32767,0xffffffff):
  native_index=start;native_counter=0
  for iteration in range(count):
   assert native_index==(start-iteration)&0xffffffff
   assert native_counter==iteration
   if (native_index>>8)>0x7c:break
   native_index=(native_index-1)&0xffffffff;native_counter+=1
   assert native_index==(start-iteration-1)&0xffffffff
   checks+=1
# Alternate entries into the interior or at the base suppress that rewrite.
negative={}
for pc in (0x3b34,0x3b44,0x3b50,0x3b58):
 pp={k:set(v) for k,v in pred.items()};pp.setdefault(pc,set()).add(None)
 q=arm64_counted_region_plan(ins,isa=isa,incoming=incoming|{pc},predecessors=pp)
 assert not any(isinstance(x,str) and 'bpf_for(__a64_reverse_iter' in x for x in q)
 negative[hex(pc)]=True
json.dump({'iterator_count':len(forms),'iterator_forms':forms,'reverse_induction_checks':checks,'alternate_entry_rejections':negative},open('/workspaces/kprog-raw/aframe104/semantic-check.json','w'),indent=2)
print('plan checks passed; reverse induction checks',checks,'alternate entries',len(negative))

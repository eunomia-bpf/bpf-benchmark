"""Check the guarded budget equations and zero-sentinel information boundary."""
import json,sys
from pathlib import Path
MASK=(1<<64)-1
rows=json.loads(Path(sys.argv[1]).read_text());by={int(r['P'],16):r for r in rows}
# Every budget update is guarded; zero is a sentinel, not a byte limit.
expected={0x4284:('add',['r13','r14']),0x4293:('sub',['QWORD PTR [rsp+0x28]','rax']),0x42a1:('mov',['QWORD PTR [rsp+0x28]','rax']),0x446f:('add',['r13','QWORD PTR [rsp+0x20]']),0x4480:('sub',['QWORD PTR [rsp+0x28]','rax']),0x448e:('mov',['QWORD PTR [rsp+0x28]','rax']),0x4644:('add',['r13','QWORD PTR [rsp]']),0x4650:('sub',['QWORD PTR [rsp+0x28]','rbp']),0x465e:('mov',['QWORD PTR [rsp+0x28]','rax']),0x47d5:('add',['r13','QWORD PTR [rsp+0x20]']),0x47e2:('sub',['QWORD PTR [rsp+0x28]','rbp']),0x47f0:('mov',['QWORD PTR [rsp+0x28]','rax'])}
for p,(op,args) in expected.items():assert (by[p]['op'],by[p]['args'])==(op,args)

def stage(total,budget,declared):
 length=min(declared,budget) if budget else declared
 if length>4094:return None
 new_total=(total+length)&MASK
 new_budget=budget-length if budget else 0
 return new_total,new_budget,length,bool(budget and not new_budget)

cases=sentinel=exhaustion=declined=0
for total in (0,100,MASK):
 for budget in (0,1,2,7,8,31,4094,MASK):
  for length in range(4096):
   result=stage(total,budget,length)
   if result is None:declined+=1;continue
   t,b,n,exited=result
   if budget:assert (t+b)&MASK==(total+budget)&MASK
   else:assert b==0 and t==(total+length)&MASK;sentinel+=1
   if exited:assert b==0 and n==budget;exhaustion+=1
   cases+=1
# The assignments follow the region's scalar selection/exit conditions.
# They do not assert reachability from a complete source program.
anchor=1234;initial_total=100;next_count=5
states=[]
for first_length in (0,8):
 total,budget,_,exited=stage(initial_total,0,first_length)
 assert not exited
 for length in (3,7):
  total,budget,_,exited=stage(total,budget,length)
  assert not exited
 states.append(dict(root_anchor=anchor,budget=budget,current_count=next_count,R13=total,R14=(anchor+total)&MASK))
assert states[0]['R13']!=states[1]['R13'] and states[0]['R14']!=states[1]['R14']
assert states[0]['budget']==states[1]['budget']==0
assert states[0]['current_count']==states[1]['current_count']
print(json.dumps(dict(cases=cases,zero_sentinel=sentinel,exhaustion=exhaustion,length_guard_declines=declined,zero_sentinel_states=states),sort_keys=True))

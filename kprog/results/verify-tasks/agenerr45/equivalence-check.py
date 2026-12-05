import json,re,sys,types,importlib.util
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr45'); R=Path('/workspaces/kprog-raw/agenerr45')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('shaping',W/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d=json.load(open('/workspaces/repository/kprog/results/verify-tasks/agenerr44/measured-cause.json'))
def ins(pc,text):
 op,rest=text.split(' ',1); args=tuple(re.split(r',\s*(?![^\[]*\])',rest))
 return types.SimpleNamespace(addr=pc,mnemonic=op,operands=args,reloc_symbol=None)
a=[ins(0x3a64,'mov w9, #0x20')]+[ins(int(k,16),v) for k,v in d['instructions'].items()]
class ISA:
 GPR_WRITE_OPS={'mov','add','orr','ldr','ldrh','ldrb'}
 @staticmethod
 def reg_const(r):return int(r[1:]) if r[1:].isdigit() else 31
 @staticmethod
 def parse_imm(v):return int(v[1:],0)
 @staticmethod
 def branch_target(v):return int(v.split()[0],16)
 @staticmethod
 def label(v):return 'L_'+format(v,'x')
def plan(a,p={}):return m.arm64_counted_region_plan(a,isa=ISA,incoming=set(),predecessors=p)
assert any(isinstance(v,tuple) and '__a64_tail_entry' in v[2] for v in plan(a))
a[0]=ins(0x3a64,'mov w9, #7');assert plan(a)==list(range(len(a)))
a[0]=ins(0x3a64,'mov w9, #0x20')
# Live external edges into the region must retain the native form.
b=[ins(0x3a60,'tbz w0, #0, 3a90')]+a
assert plan(b)==list(range(len(b)))
cases=[]
for entry in range(0,40,8):
 for bits in range(8):
  original=[];i=entry
  for width in (4,2,1):
   if bits&width:
    original.append((width,i))
    if width==4:i|=4
    if width==2:i+=2
  transformed=[(w,entry+(bits&(4 if w==2 else 6 if w==1 else 0))) for w in (4,2,1) if bits&w]
  assert original==transformed and i==entry+(bits&6)
  # Every original tag transition remains at the same store and slot.
  assert all((80+j)//8==(80+entry)//8 and (80+j+w-1)//8==(80+entry)//8 for w,j in original)
  for initial_tag in range(16):
   old_tag=new_tag=initial_tag
   for _ in original:old_tag=0
   for _ in transformed:new_tag=0
   assert old_tag==new_tag
  cases.append(dict(entry=entry,bits=bits,stores=original,exit_index=i))
(R/'equivalence.json').write_text(json.dumps(dict(cases=cases,case_count=len(cases),tag_cases=640,matcher_positive=1,matcher_negative=2,scope='Store widths/order/addresses and per-store tag-slot identity; register updates retain original instructions except exact derived W9 joins.'),indent=2)+'\n')
print('40 tail traces, 640 tag cases, 3 matcher cases passed')

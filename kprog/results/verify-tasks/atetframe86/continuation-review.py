from pathlib import Path
import sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe86')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64')]
from test_word_copy_induction import WordCopyInduction,isa
from verifier_shaping import arm64_counted_region_plan
fixture=WordCopyInduction(); outcomes=[]
def planned(code):return arm64_counted_region_plan(code,isa=isa,incoming=set(),predecessors={})
def lowered(plan):return any(isinstance(x,str) and x.startswith('bpf_for(') for x in plan)
def check(name,condition):
 assert condition,name
 outcomes.append({'case':name,'status':'passed'})
# Check the upper-mask iteration calculation outside the original 12-bit test.
for mask in [1,7,8,15,16,17,31,63,255,4088,4096,8191]:
 code=fixture.code()
 code[0]=isa.NativeInsn(0,'and',('w2','w8','#'+hex(mask)),'',None)
 p=planned(code);check('mask-'+str(mask),lowered(p) and f'bpf_for(__a64_path_iter, 0, {max(1,mask//8)}) {{' in p)
 for bound in {0,mask,mask&~7,mask&15}:
  native=[];counter=0
  while True:
   native.append(counter);temp=counter+16;counter+=8
   if temp>bound:break
  target=[]
  for index in range(max(1,mask//8)):
   target.append(index*8);other_temp=index*8+16;other_counter=index*8+8
   if other_temp>bound:break
  assert (target,other_temp,other_counter)==(native,temp,counter)
# A branch that skips the defining mask must retain the source loop.
base=fixture.code()
# Rebuild without depending on optional relocation attributes.
shift=[isa.NativeInsn(i.addr+4,i.mnemonic,('0x10',) if i.mnemonic=='b.ls' else i.operands,'',None) for i in base]
code=[isa.NativeInsn(0,'cbz',('w1','0x8'),'',None)]+shift
check('mask-bypass-retains-native',not lowered(planned(code)))
# A helper between the mask and entry invalidates the bounded-register premise.
shift=[isa.NativeInsn(i.addr+4,i.mnemonic,('0x10',) if i.mnemonic=='b.ls' else i.operands,'',None) for i in base[1:]]
code=[base[0],isa.NativeInsn(4,'bl',('0x100',),'helper',None)]+shift
check('helper-clobber-retains-native',not lowered(planned(code)))
# Nonzero initial values do not match the zero-based induction.
code=fixture.code();code[1]=isa.NativeInsn(4,'mov',('x10','#0x8'),'',None)
check('nonzero-start-retains-native',not lowered(planned(code)))
R=Path('/workspaces/kprog-raw/atetframe86');(R/'continuation-review.json').write_text(json.dumps({'source_commit':'5bf92eb910','cases':outcomes},indent=2)+'\n')
print('Additional induction checks:',len(outcomes),'passed; zero generation or guest loads')

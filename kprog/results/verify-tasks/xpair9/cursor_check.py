exec(open('/workspaces/kprog-raw/xpair9/trace_counts.py').read().split('regions=[]')[0])
from dataclasses import replace
from verifier_shaping import x86_scalar_facts
facts=isa.x86_guarded_sum_cursors(insns,isa=isa)
for pc in (0x167a,0x216a):
 f=facts[pc];assert f['no_wrap'] and f['cursor_range']==(1,32000) and f['count_range']==(1,110),f
assert 0x216a not in isa.x86_guarded_sum_cursors(insns,isa=isa,incoming={0x215f})
bad=[replace(i,operands=('rax','[rcx+0x2]')) if i.addr==0x2150 else i for i in insns]
assert 0x216a not in isa.x86_guarded_sum_cursors(bad,isa=isa)
# Removing the affine native range condition must lose the no-wrap proof.
bad=[replace(i,mnemonic='jb') if i.addr in {0x150e,0x1ffe} else i for i in insns]
f=isa.x86_guarded_sum_cursors(bad,isa=isa)
assert not f[0x167a]['no_wrap'] and not f[0x216a]['no_wrap']
# A second predecessor entering CMP cannot establish its temporary definition.
bad=[replace(i,mnemonic='jmp',operands=('150b',)) if i.addr==0x1618 else i for i in insns]
assert not isa.x86_guarded_sum_cursors(bad,isa=isa)[0x167a]['no_wrap']
# A full-width unknown load cannot acquire a zero high word from a low-word guard.
bad=[replace(i,operands=('rbp','QWORD PTR [rdx+rcx*4]')) if i.addr==0x14fd else i for i in insns]
assert not isa.x86_guarded_sum_cursors(bad,isa=isa)[0x167a]['no_wrap']
# An empty count range does not justify changing modular arithmetic.
bad=[replace(i,operands=('eax','0xffffff93')) if i.addr==0x150b else i for i in insns]
assert not isa.x86_guarded_sum_cursors(bad,isa=isa)[0x167a]['no_wrap']
cases=0
for cursor in range(1,32001):
 for count in (1,8,16,28,109,110):
  native=(cursor+count)&0xffffffff
  assert native==cursor+count and (native>32000)==(cursor+count>32000)
  cases+=1
for count in [0,1,2,16,28,109,110,111,112,2**31,2**32-1]:
 assert (((count-111)&0xffffffff)>=0xffffff92)==(1<=count<=110)
result={'facts':{hex(pc):f for pc,f in facts.items()},'guard_identity_cases':cases,'affine_boundary_cases':11,'negative_cases':6}
Path('/workspaces/kprog-raw/xpair9/subset-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print('Passed',cases,'sum/branch identities, 11 affine boundaries and 6 negative cases')
for pc in (0x167a,0x216a):print(hex(pc),facts[pc]['cursor_range'],facts[pc]['count_range'])

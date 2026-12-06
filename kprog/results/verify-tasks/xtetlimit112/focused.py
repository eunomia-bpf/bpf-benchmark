import ast,itertools,json,pathlib,struct
R=pathlib.Path('/workspaces/kprog-raw/xtetlimit112')
facts=[ast.literal_eval(line[5:]) for line in (R/'proof.log').read_text().splitlines() if line.startswith('FOLD ')]
f=facts[0]; assert f['publication']==0x1d30 and f['deferred_result_stores']
assert f['indexed_store_base']==-216 and not facts[1]['deferred_result_stores']
count=0
for mode_bits in (0,5,6,7,0xffffffff,0x100000006,0xfffffffF00000006):
 mode = mode_bits & 0xffffffff
 for n in range(5):
  for values in itertools.product((0,1),repeat=n):
   native=[int(mode==6)]*4; packed=15 if mode==6 else 0; fold=2 if mode==6 else 0
   for lane,value in enumerate(values):
    native[lane]=value; packed=(packed & ~(1<<lane)) | (value<<lane)
    fold |= value ^ (fold>>1)
   restored=[(packed>>j)&1 for j in range(4)]
   assert native==restored
   assert struct.pack("<4I",*native)==struct.pack("<4I",*restored)
   expected=int(all(native)) if mode==6 else int(any(native))
   assert expected==((fold^(fold>>1))&1)
   assert expected==int(packed==15 if mode==6 else packed!=0)
   count+=1
text=pathlib.Path('/var/tmp/kprog-tmp/xtetlimit112/render.c').read_text(); pub=text.index('/* 0x1d30: packed Boolean publication.')
assert 'STACK_WRITE' not in text[pub:text.index('}',pub)]
assert '__x86_boolean_fold' not in text[pub:text.index('x86_l_1d34:',pub)]
assert '__mode == 6U ? __x86_boolean_lanes == 15U : __x86_boolean_lanes != 0U' in text
assert text.count('X86_SIM_L_STACK_WRITE(-216, X86_WIDTH_32, (__x86_boolean_lanes >> 0) & 1U);')==1
update_cases=0
for packed,lane,value in itertools.product(range(16),range(4),range(2)):
 before=[(packed>>j)&1 for j in range(4)];before[lane]=value
 masked_value=value&1
 result=((packed&~(1<<lane))|(masked_value<<lane))&15
 assert [(result>>j)&1 for j in range(4)]==before
 assert 0<=result<=15
 update_cases+=1
assert '__asm__("%0 &= 1"' in text
assert '__asm__("%0 &= 15"' in text
summary=dict(identity_mask_update_cases=update_cases,cases=count,lane_bytes_preserved=True,fold_equivalent=True,publication=hex(f['publication']),proof=f)
(R/'focused-cases.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(dict(prefix_cases=count,identity_mask_update_cases=update_cases,status='passed')))

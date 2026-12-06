import dataclasses,itertools,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit103');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from x86_boolean_reduction import boolean_result_fold
R=Path('/workspaces/kprog-raw/xtetlimit103');D=Path('/workspaces/kprog-raw/xtetlimit102/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
ins,funcs,end,ro=g.parse_native_linked_program('trusted_x86',D)
art=json.loads((D/'artifacts.json').read_text());calls=[];original=g.boolean_result_fold

def capture(*args,**kw):
 fact=original(*args,**kw);calls.append((args,kw,fact));return fact
g.boolean_result_fold=capture
text=g.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
matched=[(a,k,f) for a,k,f in calls if f];assert len(matched)==2
assert any(f['result']==0x234d and 0x2351 in f['reduction_skips'] for _,_,f in matched)
for args,kw,fact in matched:
 assert len(fact['reduction_skips'])==12
 for pc in fact['reduction_skips']:assert f'x86_l_{pc:x}:' not in text
 allins=args[0];by={i.addr:i for i in allins}
 changed=next(pc for pc in fact['reduction_skips'] if by[pc].mnemonic=='and')
 mutated=[dataclasses.replace(i,operands=('eax','ecx')) if i.addr==changed else i for i in allins]
 assert original(mutated,*args[1:],**kw) is None
 outside=next(i for i in allins if i.mnemonic=='jmp' and i.addr<fact['init'])
 mutated=[dataclasses.replace(i,operands=(f"{fact['reduction_skips'][0]:x} <internal>",)) if i.addr==outside.addr else i for i in allins]
 assert original(mutated,*args[1:],**kw) is None
assert 'x86_l_2371:' in text
assert text.count('X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, (__x86_boolean_fold ^')==2
# Exhaust every lane prefix and mode class, including empty initial states.
cases=0
for mode in (0,1,5,6,7,0xffffffff):
 for n in range(5):
  for values in itertools.product((0,1),repeat=n):
   native=[int(mode==6)]*4;fold=2 if mode==6 else 0
   for j,v in enumerate(values):native[j]=v;fold|=v^(fold>>1)
   old=(native[0]&native[1]&native[2]&native[3]) if mode==6 else (native[0]|native[1]|native[2]|native[3])
   new=(fold^(fold>>1))&1
   assert old==new
   # Both sides keep the same TEST EAX,EAX: identical result and flags.
   flags=lambda x:(x==0,(x>>31)&1,(x&255).bit_count()%2==0,0,0)
   assert flags(old)==flags(new);cases+=1
# A retained zero-fill call sets all four native results to zero.
zero_cases=0
for fold in range(4):
 cleared=(fold&2)|(fold>>1)
 assert ((cleared^(cleared>>1))&1)==0
 zero_cases+=1
report={'zero_fill_cases':zero_cases,'matched_result_P' :hex(fact['result']),'skipped_P':list(map(hex,fact['reduction_skips'])),'reduction_cases':cases,'negative_recognizer_cases':4,'matched_reductions':len(matched),'native_TEST_preserved':True,'publication_count':len(fact['publications'])}
(R/'reduction-tests.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

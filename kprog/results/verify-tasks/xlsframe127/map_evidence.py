from pathlib import Path
import sys,json,subprocess,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe127')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86')]
import trusted_specializer as t
from verifier_shaping import x86_dead_reload_upper_bits
R=Path('/workspaces/kprog-raw/xlsframe127')
O=Path('/workspaces/kprog-raw/xlsframe126/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins,functions,end,ro=t.gen.parse_native_linked_program('trusted_x86',O)
low=x86_dead_reload_upper_bits(ins,isa=t.gen)
i=next(i for i in ins if i.addr==0x293f)
rows=json.loads((R/'btf-evidence.json').read_text())
source=Path('/var/tmp/kprog-tmp/xlsframe127/candidate.c').read_text().splitlines()
x=dict(request='post-LSEu4v',application='tracee',source_commit='afb28a73408214ff5de122451a04645b2a7a6c96',verdict='refused',processed=16777217,first_refusal_B=205435,instruction='r1 = -248',encoding=rows['encoding'],nearest_BTF=next(r for r in rows['near'] if r['B']==205432),native_P=hex(i.addr),native_instruction=i.raw,upper_word_unobserved=i.addr in low,raw_interval_before=[0,2**64-1],live_low_word_interval=[0,2**32-1],stack_bytes=504,rounded_chain=512,existing_load_count=1,new_load_count=0,mapping_scope='B205435 is within B205432 source range; native label from reconstructed source matches the BTF source line.',source_excerpt=[dict(line=n+1,text=source[n]) for n in range(10622,10639)],diagnosis='The checker reports its global processing limit, with no type or value-interval error at this instruction. The next lowering preserves observed scalar bits after proving the upper word dead, and retains pointer tags and read order.')
assert x['upper_word_unobserved']
(R/'instruction-evidence.json').write_text(json.dumps(x,indent=2)+'\n')
print(json.dumps({k:x[k] for k in ['native_P','native_instruction','upper_word_unobserved','processed','first_refusal_B']}))

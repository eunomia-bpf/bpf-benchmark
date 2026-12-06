import sys,json
from pathlib import Path
W=Path(__import__('os').environ['KPROG_PROOF_ROOT']);sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from trusted_service import normalize
P=Path('/workspaces/kprog-raw/xtetlimit66/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,functions,end,ro=g.parse_native_linked_program('trusted_x86',P)
row=Path('/workspaces/kprog-raw/xtetlimit66/requests.tsv').read_text().split('\t');m=normalize(json.load(open(row[5])))
s=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
counts=dict(declaration=s.count('__u32 __x86_boolean_fold = 0;'),initialization=s.count('__x86_boolean_fold = (X86_SIM_L_READ_REG_WIDTH_SHIFT'),publication=s.count('__x86_boolean_fold = (__x86_boolean_fold & 2U)'),final_loads=s.count('__x86_boolean_fold & 1U, X86_WIDTH_32);'))
assert counts==dict(declaration=1,initialization=2,publication=5,final_loads=8),counts
import re
g.boolean_result_fold=lambda *args,**kwargs:None
baseline=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
def blocks(text):
    return dict(re.findall(r'(?ms)^(x86_l_[0-9a-f]+:)(.*?)(?=^x86_l_[0-9a-f]+:|\Z)',text))
a,b=blocks(baseline),blocks(s)
expected={'x86_l_165b:','x86_l_1d30:','x86_l_2137:','x86_l_213b:','x86_l_213f:','x86_l_2143:'}
expected |= {f'x86_l_{pc:x}:' for pc in (0x21d7,0x227b,0x22c2,0x230a,0x2349,0x2224,0x234d,0x2351,0x2355,0x2359)}
changed={label for label in a if a[label]!=b[label]}
assert changed==expected, changed
assert a['x86_l_1d30:'] in b['x86_l_1d30:']
counts['unchanged_instruction_blocks']=len(a)-len(changed)
counts['changed_blocks']=sorted(changed)
counts['native_publication_retained']=True
print(json.dumps(counts))

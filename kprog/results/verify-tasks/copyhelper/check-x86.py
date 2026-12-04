from pathlib import Path
import sys,json,subprocess
sys.path[:0]=['kprog','kprog/x86/micro-prog']
import generate_micro_sim_proofs as isa
from verifier_shaping import x86_bounded_fill_calls
R=Path('/workspaces/kprog-raw/copyhelper')
for name,value in [('zero','0'),('nonzero','7')]:
 seq=[('mov',('rdx','4096')),('mov',('rsi',value)),('call',('0',))]
 ins=[isa.NativeInsn(j*5,op+' '+', '.join(args),op,args,reloc_symbol='memset' if op=='call' else None,effects=isa.NativeEffects((),((isa.canonical_reg(args[0]),64),) if op=='mov' else (),0,0)) for j,(op,args) in enumerate(seq)]
 # NativeInsn includes decoder-specific fields; report the selected native form.
 calls=x86_bounded_fill_calls(ins,isa=isa)
 assert calls
 code=next(iter(calls.values()))
 assert ('bpf_probe_read_kernel' in code)==(name=='zero')
 (R/(name+'-x86-render.txt')).write_text(code+'\n')
print('x86 zero/nonzero fill selection passed')

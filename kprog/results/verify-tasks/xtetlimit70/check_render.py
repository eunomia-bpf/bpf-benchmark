import sys,json,os
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit70');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
P=Path('/workspaces/kprog-raw/xtetlimit69/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,functions,end,ro=g.parse_native_linked_program('trusted_x86',P)
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/xtetlimit69/requests.tsv').read_text().split('\t');m=normalize(json.load(open(row[5])))
s=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])



import re,collections,types,subprocess,dataclasses
base=types.ModuleType('xtetlimit70_baseline');base.__file__=str(W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');sys.modules[base.__name__]=base
exec(compile(subprocess.check_output(['git','show','b9bf81bc69:kprog/x86/micro-prog/generate_micro_sim_proofs.py'],cwd=W),base.__file__,'exec'),base.__dict__)
old=base.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])
def blocks(src):
 pieces=re.split(r'(?m)^(x86_l_[0-9a-f]+):',src);return dict(zip(pieces[1::2],pieces[2::2]))
a,b=blocks(old),blocks(s);assert a.keys()==b.keys()
changed=[k for k in a if a[k]!=b[k]]
D={i.addr:i for i in I};selected=g.x86_scalar_condition_values(I,isa=g)
uses={i.end_addr for i in I if i.addr in selected}
assert all(int(k[6:],16) in uses for k in changed)
assert len(changed)==13,len(changed)
assert any(k=='x86_l_232f' for k in changed)
for k in changed:
 i=D[int(k[6:],16)];assert i.mnemonic in {'sete','setz','setne','setnz'}
 assert 'X86_SIM_L_WRITE_REG_WIDTH_SHIFT' in b[k]
 if i.mnemonic in {'setne','setnz'}:assert 'x86_sim_bpf_invert_flag(__x86_zf)' in b[k]
 else:assert ', __x86_zf,' in b[k]
report=dict(changed_blocks=len(changed),unchanged_blocks=len(a)-len(changed),changed_P=[hex(int(k[6:],16)) for k in changed],matched_scalar_producers=len(selected))
R=Path('/workspaces/kprog-raw/xtetlimit70');(R/'render-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

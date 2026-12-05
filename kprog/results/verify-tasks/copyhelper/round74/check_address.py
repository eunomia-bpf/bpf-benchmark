from pathlib import Path
from types import SimpleNamespace
import sys,json
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper69');sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86')]
import trusted_specializer as t
import verifier_shaping as v
rows=[]
for base,disp,reg in [('rsp',32,'ecx'),('rbp',-16,'edx')]:
 i=SimpleNamespace(operands=[reg,f'DWORD PTR [{base}{disp:+d}]'])
 lines=[];v.append_x86_stack_reload_compare(lines,i,4095,isa=t.gen)
 rhs=next(x for x in lines if '__x86_l_rhs = ' in x)
 assert 'X86_MEM_AUX(X86_REG_NONE, 0)' in rhs
 assert f'{disp & ((1<<64)-1)}ULL' in rhs
 rows.append(dict(base=base,displacement=disp,index='none',pass_=True))
Path('/workspaces/kprog-raw/copyhelper74/address-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows))

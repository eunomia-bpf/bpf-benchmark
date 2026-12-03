from pathlib import Path
import sys,json,subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-atetcopy23')
R=Path('/workspaces/kprog-raw/atetcopy23')
M=Path('/workspaces/repository')
sys.path.insert(0,str(W/'kprog'))
from arm64 import trusted_specializer as t
row=(M/'kprog/results/verify-tasks/atetcopy/continuation22-requests.tsv').read_text().strip().split('\t')
G=Path('/workspaces/kprog-raw/atetcopy19/gen')/(row[0]+'-'+row[2])
functions,ro=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64',row[3],'raw'),G)
by={i.addr:i for f in functions.values() for i in f}
out=[]
for a,b in ((0x148,0x1b4),(0x0,0x148)):
 for i in by.values():
  if a<=i.addr<b:
   out.append(f'{i.addr:#x}: {i.mnemonic} {", ".join(i.operands)}' + (' [relocation]' if i.reloc_symbol else ''))
(R/'entry-context.txt').write_text('\n'.join(out)+'\n')
print('\n'.join(out[:28]))
print('function_count',len(functions))
print('function_ranges',[(hex(f[0].addr),hex(f[-1].addr),len(f)) for f in functions.values()])
(R/'parsed.json').write_text(json.dumps([dict(address=i.addr,op=i.mnemonic,args=i.operands,reloc=i.reloc_symbol) for f in functions.values() for i in f]))

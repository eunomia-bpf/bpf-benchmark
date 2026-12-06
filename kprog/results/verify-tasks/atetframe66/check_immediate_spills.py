from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe64/kprog')
import verifier_shaping as v
header="name: test\nstack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\nbody:             |\n"
records=[]
for op,load in [('STD_imm','LDD'),('STW_imm','LDW32')]:
 for value in [0,-1,42]:
  store=f'{op} {value}, %stack.0, 0'
  text=header+f'  bb.0:\n    {store}\n    $r0 = {load} %stack.0, 0\n    RET implicit $r0\n'
  output,rows=v.split_physical_spill_components(text)
  assert len(rows)==1 and rows[0]['scalar'] and store in output, rows
  records.append(dict(store=store,scalar=rows[0]['scalar'],width=rows[0]['width']))
for setup,expected in [('',False),('    $r1 = MOV_ri 42\n',True)]:
 text=header+'  bb.0:\n'+setup+'    STD $r1, %stack.0, 0\n    $r0 = LDD %stack.0, 0\n    RET implicit $r0\n'
 output,rows=v.split_physical_spill_components(text)
 assert len(rows)==1 and rows[0]['scalar']==expected,rows
 records.append(dict(source='entry register' if not setup else 'constant register',scalar=expected))
Path('/workspaces/kprog-raw/atetframe66/immediate-spill-checks.json').write_text(json.dumps(records,indent=2)+'\n')
print(f'{len(records)} spill-source checks passed')

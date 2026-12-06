import runpy,json
from pathlib import Path
r=Path('/workspaces/kprog-raw/xlsframe90')
u=runpy.run_path(str(r/'unit_checks.py'));d=runpy.run_path(str(r/'discriminator_checks.py'))
rows=[]
for name in ['cross_block','caller_saved','callee_saved','loop']:
 body,want=d['cases'][name]
 body=body.replace('  bb.0:\n','  bb.0:\n    $w4 = MOV_ri_32 0\n    STW32 $w4, %stack.0, 0\n',1)
 out,reports=u['layout_scalar_payloads']([u['head']+body],u['machine_blocks'],u['register_effects'])
 count=sum(x['discriminator_components'] for x in reports)
 assert bool(count)==want,(name,reports)
 if want:
  assert ' = LDD %stack.' in out[0],name
  assert 'STD $r4, %stack.' in out[0],name
 rows.append(dict(case=name,protected=count,passed=True))
(r/'layout-checks.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows),'integrated discriminator layout checks passed')

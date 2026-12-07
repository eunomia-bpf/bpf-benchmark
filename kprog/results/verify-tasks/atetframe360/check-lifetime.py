from pathlib import Path
import importlib.util, json, re, sys
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe360')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('candidate',W/'kprog/verifier_shaping.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
head="""stack:
  - { id: 104, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
def run(body): return m.end_private_spill_lifetimes(head+body)
num='    $r7 = LDD %stack.104, 0, debug-location !7'
inline='    $r7 = LDD %stack.104, 0, debug-location !DILocation(line: 0, scope: !387110)'
base='  bb.0:\n    STD $r8, %stack.104, 0\n{load}\n    RET\n'
checks=[]
a,ar=run(base.format(load=num)); b,br=run(base.format(load=inline))
assert ar==br and any(x['slot']==104 for x in br)
assert b.replace(inline,num)==a
checks.append('inline and numbered metadata have identical lifetime decisions')
escape=base.format(load=inline).replace('    RET','    $r2 = MOV_rr %stack.104\n    RET')
assert run(escape)==(head+escape,[])
checks.append('address-forming reference retains original cell')
for qualifier in ['volatile','atomic','undef']:
 body=base.format(load=inline+' :: ('+qualifier+')')
 assert run(body)==(head+body,[])
 checks.append(qualifier+' reference retains original cell')
body='  bb.0:\n    successors: %bb.1, %bb.2\n    STD $r8, %stack.104, 0\n    JEQ_ri $r1, 0, %bb.1\n    JMP %bb.2\n  bb.1:\n'+inline+'\n    RET\n  bb.2:\n    STD $r9, %stack.104, 0\n'+inline+'\n    RET\n'
out,records=run(body)
assert 'STD $r8, %stack.104, 0' in out and 'STD $r9, %stack.104, 0' in out
checks.append('join paths retain values used before overwrite')
body='  bb.0:\n    successors: %bb.1\n    STD $r8, %stack.104, 0\n    JMP %bb.1\n  bb.1:\n    successors: %bb.1, %bb.2\n'+inline+'\n    JEQ_ri $r1, 0, %bb.1\n    JMP %bb.2\n  bb.2:\n    RET\n'
out,records=run(body)
assert not any(x.get('block')==1 and x.get('kind')!='dead_entry' for x in records)
checks.append('loop reads preserve live cell across back edge')
e=json.load(open('/workspaces/kprog-raw/atetframe360/frame-object-evidence.json'))
doc=Path(e['mir']).read_text().split('\n---\n')[e['objects'][0]['document']]
out,records=m.end_private_spill_lifetimes(doc)
actual=[x for x in records if x['slot']==104]
assert actual
checks.append('measured MIR object receives lifetime endings')
Path('/workspaces/kprog-raw/atetframe360/focused-checks.json').write_text(json.dumps(dict(passed=len(checks),checks=checks,measured_slot_104_records=actual),indent=2)+'\n')
print(json.dumps(dict(passed=len(checks),measured_slot_104_endings=len(actual))))

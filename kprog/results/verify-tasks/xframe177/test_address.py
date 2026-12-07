import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe177/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/xframe177')
head='--- |\n---\nname: test\nstack:\n  - { id: 0, name: "", type: spill-slot, offset: 0, size: 8, alignment: 8, }\nbody:             |\n'
store='    $w1 = MOV_rr_32 $w2\n    STD $r1, %stack.0, 0\n'
load='    $r3 = LDD %stack.0, 0\n'
cases=[]
for flags in ['nuw nsw ', 'nuw ', 'nsw ']:
 for debug in ['', '    DBG_LABEL !1\n']:
  body='  bb.0:\n'+store+load+debug+'    $r4 = '+flags+'ADD_ri killed $r3, 144\n'
  text,rr=v.split_zero_extended_private_stores(head+body)
  assert not rr and 'STD $r1' in text and '$r3 = LDD' in text
  cases.append(dict(flags=flags,debug=bool(debug),whole=True))
for addition in ['    $r4 = ADD_ri killed $r3, 144\n','    $r4 = nuw nsw ADD_ri killed $r5, 144\n']:
 text,rr=v.split_zero_extended_private_stores(head+'  bb.0:\n'+store+load+addition)
 assert any(x.get('split_u32_store') for x in rr)
 cases.append(dict(unrelated=True,split=True))
(R/'address-tests.json').write_text(json.dumps(cases,indent=2)+'\n')
print('address spill cases:',len(cases),'passed')

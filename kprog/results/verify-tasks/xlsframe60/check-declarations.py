from pathlib import Path
import sys,json,subprocess
sys.path.insert(0,'kprog/x86')
from packed_tag_cells import pack_tag_cells
r=Path('/workspaces/kprog-raw/xlsframe60')
old={};exec(subprocess.check_output(['git','show','b2812cfb46:kprog/x86/packed_tag_cells.py'],stdin=subprocess.DEVNULL,text=True),old)
decl=lambda i,t,s: "  - { id: %d, name: '', type: %s, offset: 0, size: %d, alignment: %d,\n      stack-id: default }\n"%(i,t,s,s)
head='stack:\n'+''.join(decl(i,'default' if i%2==0 else 'spill-slot',1) for i in range(8))+decl(8,'spill-slot',8)
body='body:             |\n  bb.0:\n'+''.join('    STB32 $w5, %%stack.%d, 0\n    $w6 = LDB32 %%stack.%d, 0\n'%(i,i) for i in range(8))+'    STD $r5, %stack.8, 0\n'
doc,report=pack_tag_cells(head+body,range(8))
expected,old_report=old['pack_tag_cells'](head.replace('type: default','type: spill-slot')+body,range(8))
assert doc==expected and report==old_report
assert report['stores']==8 and report['loads']==8 and report['scratch']==[]
assert decl(8,'spill-slot',8) in doc and 'STD $r5, %stack.8, 0' in doc
try:pack_tag_cells(head.replace('size: 1, alignment: 1','size: 8, alignment: 8',1)+body,range(8))
except ValueError:pass
else:raise AssertionError('non-byte selected local accepted')
(r/'declaration-check.json').write_text(json.dumps(dict(mixed_default_and_spill='passed',prior_proof_fixture_emission='identical',untouched_local='passed',byte_offsets=list(range(8)),non_byte_refused=True),indent=2)+'\n')
print('mixed declarations: same emitted operations as prior eight-offset proof; width rejection passed')

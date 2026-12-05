import importlib.util,json,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-achain6')
sys.path.insert(0,str(w/'kprog'))
sp=importlib.util.spec_from_file_location('shaping',w/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
head='stack:\n  - { id: 0, name: byte, type: default, offset: 0, size: 1, alignment: 1,\n      stack-id: default }\n  - { id: 1, name: spill, type: spill-slot, offset: 0, size: 4, alignment: 8,\n      stack-id: default }\nbody:             |\n'
store='    STW32 $w1, %stack.1, 0\n';load='    $w2 = LDW32 %stack.1, 0\n';byte='    STB_imm 0, %stack.0, 0\n    $w3 = LDB32 %stack.0, 0\n'
cases={
 'dead_spill':('  bb.0:\n'+store+load+byte,True),
 'live_spill':('  bb.0:\n'+store+byte+load,False),
 'successor_live':('  bb.0:\n    successors: %bb.1\n'+store+byte+'  bb.1:\n'+load,False),
 'helper_live':('  bb.0:\n'+byte+store+'    JAL @helper\n'+load,False)}
results={}
for name,(body,want) in cases.items():
 shaped,cells=m.pack_byte_frame_storage(head+body);assert bool(cells)==want,(name,cells);results[name]='passed'
Path('/workspaces/kprog-raw/achain8/checks.json').write_text(json.dumps(results,indent=2)+'\n')
print('spill packing checks:',len(results),'passed')

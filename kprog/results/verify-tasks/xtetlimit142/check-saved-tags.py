import sys,json
from pathlib import Path
from types import SimpleNamespace as N
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit142')
sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/x86/micro-prog'))
from x86_boolean_reduction import reaching_frame_save_tags
extent=frozenset(range(-16,-8));regs=['R'];checks=[]
isa=N(is_mem=lambda x:x=='memory',reg_info=lambda x:('R',64,0) if x=='source' else None)
def check(tags,expected,partial=False,parents=None):
 i=N(effects=True,mnemonic='mov',operands=['memory','source'],reloc_symbol=None)
 result=reaching_frame_save_tags(2,extent,instructions={1:i},predecessors=parents or {2:[1]},contexts={1:[N(tags=[tags])]},stack_bytes=lambda i,d:extent if not partial else frozenset([-16]),regs=regs,isa=isa)
 assert bool(result)==expected,(tags,expected,result)
 if result:assert result['tags']==tags and result['writers']==(1,)
 checks.append(dict(tags=tags,partial=partial,selected=expected))
# Detect accepting unsupported architectural tags and dropping pure supported saves.
for mask in range(128):check(mask,mask in (1,64,65))
check(1,False,partial=True)
check(64,False,partial=True)
Path('/workspaces/kprog-raw/xtetlimit142/saved-tag-checks.json').write_text(json.dumps({'cases':len(checks),'passed':True},indent=2)+'\n')
print('saved-tag cases',len(checks),'passed')

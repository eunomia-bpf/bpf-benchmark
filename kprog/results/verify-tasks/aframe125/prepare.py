from pathlib import Path
import json,subprocess
old=Path('/workspaces/kprog-raw/aframe123');r=Path('/workspaces/kprog-raw/aframe125');w=Path('/var/tmp/kprog-worktrees/kprog-aframe125')
c=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL).strip()
for n in ('context.json','package.py','load-driver.template.py','load-server.py','load-next.py','postprocess.py','generate.sh'):
 s=(old/n).read_text()
 if n!='context.json':s=s.replace('aframe123','aframe125').replace('batch-123','batch-125').replace("'123'","'125'").replace('19623','19625').replace('b611f168498f49f3d6ba391fb044ea66700fb4b2',c)
 if n=='load-next.py':s=s.replace('/workspaces/kprog-raw/aframe120/gen-specialized','/workspaces/kprog-raw/aframe123/gen-specialized')
 (r/n).write_text(s)
(r/'candidate.json').write_text(json.dumps({'source_commit':c,'verification_tool_commit':c,'recovery_commit':'b718f1210d','restored_through':'b611f16849','parent_master':subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD~2'],text=True).strip()},indent=2)+'\n')
print('prepared one-request generation, comparison and claimed load')

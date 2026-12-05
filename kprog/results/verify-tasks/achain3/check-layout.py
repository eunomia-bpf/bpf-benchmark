from pathlib import Path
import re,sys,json,subprocess
sys.path.insert(0,'kprog');import verifier_shaping as v
r=Path('/var/tmp/kprog-tmp/achain3');src=Path('/var/tmp/kprog-tmp/achain2/candidate.mir')
normal=[];text,changes=v.automatic(src,normal)
out=r/'packed.mir';out.write_text(text)
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(out),'-o',str(r/'packed-allocated.mir')]
p=subprocess.run(cmd,capture_output=True,text=True);(Path('/workspaces/kprog-raw/achain3')/'layout.log').write_text(p.stdout+p.stderr)
report=dict(rc=p.returncode,normalizations=normal,packing=changes)
if p.returncode==0:report['frames']=list(map(int,re.findall(r'^  stackSize: +(\d+)$',(r/'packed-allocated.mir').read_text(),re.M)))
Path('/workspaces/kprog-raw/achain3/layout-evidence.json').write_text(json.dumps(report,indent=2)+chr(10))
print('packing',p.returncode,'frames',report.get('frames'),'pairs',len(changes),'normalizations',len(normal))

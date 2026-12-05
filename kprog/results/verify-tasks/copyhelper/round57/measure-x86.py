import json,re,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/copyhelper57');d=Path('/var/tmp/kprog-tmp/copyhelper57/3EJcuD');s=d/'trusted_x86.bpf.packed.mir';correct=d/'actual-section.mir';correct.write_text(s.read_text().replace('kprobe/trusted','raw_tracepoint/trusted'));records=[]
for kind,out in [('frame',d/'actual-section.frame.mir'),('object',d/'actual-section.o')]:
 c=['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog']
 c+=['-stop-after=prologepilog'] if kind=='frame' else ['-filetype=obj']
 c += [str(correct),'-o',str(out)];p=subprocess.run(c,capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/('x86-'+kind+'.log')).write_text(p.stdout+p.stderr);p.check_returncode()
 if kind=='frame':
  for doc in out.read_text().split('\n---\n'):
   if 'body:             |' not in doc:continue
   name=re.search(r'^name: +(.*)',doc,re.M)[1];frame=int(re.search(r'^  stackSize: +(\d+)',doc,re.M)[1]);peaks=[]
   for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*offset: (-?\d+), size: (\d+)',doc.split('body:             |')[0],re.M):
    slot,offset,size=map(int,m.groups())
    if offset<=-480:peaks.append(dict(slot=slot,offset=offset,size=size))
   records.append(dict(function=name,bytes=frame,peak_slots=peaks));print(name,'frame',frame,'peak slots',peaks,flush=True)
  (raw/'x86-frame-slots.json').write_text(json.dumps(records,indent=2)+'\n')
old=next((raw/'gen-x86').glob('*post-3EJcuD/trusted_x86.bpf.o'));p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(d/'actual-section.o')],capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/'x86-reconstruction-comparison.txt').write_text(p.stdout+p.stderr);print('reconstruction',p.stdout.strip(),flush=True)
(raw/'measure-x86.done').write_text('done\n')

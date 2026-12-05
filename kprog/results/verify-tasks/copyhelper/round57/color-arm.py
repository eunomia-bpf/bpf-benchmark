import inspect,sys,json,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper57/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/copyhelper57');scratch=Path('/var/tmp/kprog-tmp/copyhelper57/arm64');original=Path('/var/tmp/kprog-tmp/copyhelper56/rLjXt6/trusted_arm64.bpf.before.mir').read_text(); source=inspect.getsource(v.reuse_frame_storage);old='for i in sorted(range(len(slots)),key=lambda i:(-neighbors[i].bit_count(),i)):';records=[]
for mode in ('dsatur','wide-dsatur','reverse-dsatur'):
 tie={'dsatur':'-j','wide-dsatur':'sizes[slots[j]],-j','reverse-dsatur':'j'}[mode]
 replacement='while len(colors)<len(slots):\n        i=max((j for j in range(len(slots)) if j not in colors), key=lambda j:(len({colors[k] for k in colors if neighbors[j] & (1<<k)}), neighbors[j].bit_count(), '+tie+'))'
 namespace=dict(v.__dict__);exec(source.replace(old,replacement),namespace);docs=original.split('\n---\n');notes=[]
 for i,doc in enumerate(docs):
  if 'body:             |' not in doc:continue
  docs[i],changes=namespace['reuse_frame_storage'](doc);notes.append(dict(document=i,reused=changes))
 text='\n---\n'.join(docs);candidate=scratch/(mode+'.mir');candidate.write_text(text);main=next(d for d in docs if 'body:             |' in d);size=sum(map(int,re.findall(r'^  - \{ id: \d+,[^\n]*size: (\d+)',main.split('body:             |')[0],re.M)))
 record=dict(mode=mode,declared_main_bytes=size,notes=notes);records.append(record);print(mode,'declared main bytes',size,flush=True)
 if size<528:
  out=scratch/(mode+'.frame.mir');c=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(candidate),'-o',str(out)];p=subprocess.run(c,capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/(mode+'.llc.log')).write_text(p.stdout+p.stderr);record['rc']=p.returncode
  if p.returncode==0:record['frames']=list(map(int,re.findall(r'^  stackSize: +(\d+)',out.read_text(),re.M)));print(mode,'frames',record['frames'],flush=True)
 (raw/'color-arm.json').write_text(json.dumps(records,indent=2)+'\n')
(raw/'color-arm.done').write_text('done\n')

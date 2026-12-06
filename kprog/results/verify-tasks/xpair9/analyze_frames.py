import json,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xpair9/kprog');import verifier_shaping as s
R=Path('/workspaces/kprog-raw/xpair9');out=[]
for p in Path('/var/tmp/kprog-tmp/xpair9').glob('*/cache/*/generated/trusted_x86.bpf.packed.mir'):
 dest=p.with_name('final-frame.mir')
 subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(dest)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
 before=p.with_name('trusted_x86.bpf.before.mir');changes=[]
 for index,document in enumerate(before.read_text().split('\n---\n')):
  if 'body:             |' not in document:continue
  document,remat=s.rematerialize_frame_values(document);_,reuse=s.reuse_frame_storage(document)
  changes.append({'document':index,'rematerialized':remat,'reused':reuse})
 funcs=[]
 for doc in dest.read_text().split('\n---\n'):
  if 'body:             |' not in doc:continue
  head=doc.split('body:             |',1)[0];frame=int(re.search(r'^  stackSize: +(\d+)$',head,re.M)[1])
  funcs.append({'function':re.search(r'^name: +(.+)$',head,re.M)[1],'frame_bytes':frame,'slots_below_512':[{'id':int(m[1]),'kind':m[2],'offset':int(m[3]),'bytes':int(m[4])} for m in re.finditer(r'^  - \{ id: (\d+), name: .*?, type: (.*?), offset: (-?\d+), size: (\d+), alignment:',head,re.M) if int(m[3]) < -512]})
 out.append({'request':p.parents[3].name,'choices':json.loads(p.with_name('trusted_x86.bpf.frame-choice.json').read_text()),'final_functions':funcs,'transforms':changes})
(R/'frame-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for d in out:print(d['request'],'frames',[f['frame_bytes'] for f in d['final_functions']],'rematerialized',sum(len(t['rematerialized']) for t in d['transforms']),'reused',sum(len(t['reused']) for t in d['transforms']))

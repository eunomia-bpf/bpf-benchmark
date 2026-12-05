import inspect,sys,re,json,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper58/kprog');import verifier_shaping as v
from webs import split_webs
raw=Path('/workspaces/kprog-raw/copyhelper58');scratch=Path('/var/tmp/kprog-tmp/copyhelper58');source=Path('/var/tmp/kprog-tmp/copyhelper56/rLjXt6/trusted_arm64.bpf.ordered.mir').read_text();records=[];reuse=inspect.getsource(v.reuse_frame_storage)
for mode in ('dsatur','wide-dsatur','reverse-dsatur'):
 tie={'dsatur':'-j','wide-dsatur':'sizes[slots[j]],-j','reverse-dsatur':'j'}[mode]
 replacement='while len(colors)<len(slots):\n        i=max((j for j in range(len(slots)) if j not in colors), key=lambda j:(len({colors[k] for k in colors if neighbors[j] & (1<<k)}), neighbors[j].bit_count(), '+tie+'))'
 ns=dict(v.__dict__);exec(reuse.replace('for i in sorted(range(len(slots)),key=lambda i:(-neighbors[i].bit_count(),i)):',replacement),ns)
 docs=source.split('\n---\n')
 for i,doc in enumerate(docs):
  if 'body:             |' not in doc:continue
  doc,_=split_webs(doc,v);doc,_=v.split_scalar_storage(doc);doc,_=v.narrow_scalar_storage(doc);doc,_=ns['reuse_frame_storage'](doc);docs[i]=doc
 p=scratch/(mode+'.mir');p.write_text('\n---\n'.join(docs));text,_=v.automatic(p);p.write_text(text);out=scratch/(mode+'.frame.mir')
 c=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(out)]
 r=subprocess.run(c,capture_output=True,text=True,stdin=subprocess.DEVNULL);(raw/(mode+'.llc.log')).write_text(r.stdout+r.stderr);frames=list(map(int,re.findall(r'^  stackSize: +(\d+)',out.read_text(),re.M))) if r.returncode==0 else []
 records.append(dict(mode=mode,rc=r.returncode,frames=frames));print(mode,frames,flush=True)
 (raw/'color.json').write_text(json.dumps(records,indent=2)+'\n')

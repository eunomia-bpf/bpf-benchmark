from pathlib import Path
import re,sys,json,subprocess
sys.path.insert(0,'kprog');import verifier_shaping as v
source=Path('/var/tmp/kprog-tmp/achain1/retained/trusted_arm64.bpf.before.mir')
docs=source.read_text().split('\n---\n');rows=[]
for i,d in enumerate(docs):
 if 'body:             |' not in d:continue
 d,z=v.fold_zero_frame_storage(d);d,r=v.reuse_frame_storage(d);docs[i]=d
 rows.append(dict(name=re.search(r'^name: +(.*)$',d,re.M)[1],zero_cells=z,reused=r))
out=Path('/var/tmp/kprog-tmp/achain2/candidate.mir');out.write_text(v.compact_mir_debug('\n---\n'.join(docs)))
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(out),'-o','/var/tmp/kprog-tmp/achain2/candidate-allocated.mir']
p=subprocess.run(cmd,capture_output=True,text=True);assert not p.returncode,p.stderr[:200]
frames=list(map(int,re.findall(r'^  stackSize: +(\d+)$',Path(cmd[-1]).read_text(),re.M)))
for r,n in zip(rows,frames):r['frame']=n
Path('/workspaces/kprog-raw/achain2/frame-analysis.json').write_text(json.dumps(rows,indent=2)+'\n')
print('frame summary',[(r['name'],r['zero_cells'],r['frame']) for r in rows])

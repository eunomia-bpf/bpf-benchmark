from pathlib import Path
import json,sys,subprocess,gzip,shutil
sys.path[:0]=['/var/tmp/kprog-worktrees/kprog-xlsframe59/kprog/x86']
from packed_tag_cells import pack_tag_cells
r=Path('/workspaces/kprog-raw/xlsframe59');s=Path('/var/tmp/kprog-tmp/xlsframe59')
j=json.loads((r/'byte-tags.json').read_text());mapping={d['slot']:d['storage'] for d in json.loads((r/'byte-reuse.json').read_text())};cells={mapping.get(x,x) for x in j['tags'].values()}
docs=(s/'LSEu4v.map-ext.mir').read_text().split('\n---\n');i=next(i for i,d in enumerate(docs) if 'body:             |' in d)
docs[i],report=pack_tag_cells(docs[i],cells);dest=s/'direct-byte.mir';dest.write_text('\n---\n'.join(docs));(r/'direct-byte.json').write_text(json.dumps(report,indent=2)+'\n')
with (r/'direct-byte.llc.log').open('w') as log:
 rc=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(dest),'-o',str(r/'direct-byte.bpf.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log).returncode
(r/'direct-byte.exit').write_text(str(rc)+'\n');print('direct-byte stores',report['stores'],'loads',report['loads'],'compile exit',rc,flush=True)
with dest.open('rb') as f,gzip.open(r/'direct-byte.mir.gz','wb') as o:shutil.copyfileobj(f,o)
sys.exit(rc)

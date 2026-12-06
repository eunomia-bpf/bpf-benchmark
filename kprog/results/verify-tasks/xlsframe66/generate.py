from pathlib import Path
import gzip,sys,json,subprocess,hashlib
w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe66');r=Path('/workspaces/kprog-raw/xlsframe66');s=Path('/var/tmp/kprog-tmp/xlsframe66');s.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(w/'kprog/x86'))
from packed_tag_cells import retain_tag_discriminator
source=Path('/workspaces/kprog-raw/xlsframe59/direct-byte.mir.gz');docs=gzip.open(source,'rt').read().split('\n---\n');i=next(i for i,d in enumerate(docs) if 'body:             |' in d)
docs[i],first=retain_tag_discriminator(docs[i],2309,1);docs[i],second=retain_tag_discriminator(docs[i],2309,3);docs[i],third=retain_tag_discriminator(docs[i],2309,2);docs[i],fourth=retain_tag_discriminator(docs[i],2309,4);docs[i],fifth=retain_tag_discriminator(docs[i],2309,6);report=[first,second,third,fourth,fifth];p=s/'word-tag.mir';p.write_text('\n---\n'.join(docs));(r/'word-tag.json').write_text(json.dumps(report,indent=2)+'\n');(r/'source-provenance.json').write_text(json.dumps(dict(candidate_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=w,text=True).strip(),retained_mir=str(source),retained_mir_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),mode='experimental composition of retained MIR with candidate lowering; not integrated into gen.py'),indent=2)+'\n')
with (r/'word-tag.llc.log').open('w') as log:
 rc=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(p),'-o',str(r/'word-tag.bpf.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log).returncode
(r/'generate.exit').write_text(str(rc)+'\n');print('compiler exit',rc,'mirror',report,flush=True)
sys.exit(rc)

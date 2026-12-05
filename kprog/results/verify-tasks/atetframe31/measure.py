from pathlib import Path
import sys,json,gzip,subprocess,struct,time
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe31/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/atetframe31');S=Path('/var/tmp/kprog-tmp/atetframe31');rows=[]
for req in ['BZEDvA','JJoagQ']:
 docs=gzip.decompress((Path('/workspaces/kprog-raw/atetframe26/mir')/(req+'.mir.gz')).read_bytes()).decode().split('\n---\n');changes=[]
 for i,d in enumerate(docs):
  if 'body:             |' not in d:continue
  d,narrow=v.narrow_scalar_storage(d);d,reused=v.reuse_frame_storage(d);docs[i],layout=v.prefer_loop_exit_fallthrough(d)
  changes.append(dict(document=i,narrowed=narrow,reused=reused))
 shaped=S/(req+'.mir');shaped.write_text(v.compact_mir_debug('\n---\n'.join(docs)))
 obj=R/(req+'.bpf.o')
 with (R/(req+'.llc.log')).open('w') as log:
  p=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(shaped),'-o',str(obj)],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 row=dict(request='post-'+req,exit_status=p.returncode,changes=changes,B=str(obj))
 if not p.returncode:
  with obj.open('rb') as f:
   ins=list(struct.iter_unpack('<BBhi',ELFFile(f).get_section_by_name('kprobe/trusted').data()))
  row.update(frame_bytes=max([-o for c,r,o,m in ins if c&7==1 and r>>4==10 or c&7 in (2,3) and r&15==10]+[0]),instructions=len(ins))
  old=next(Path('/workspaces/kprog-raw/atetframe28/measure-bytes').glob(req+'.bpf.o'))
  comp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  row['comparison']=dict(reference=str(old),exit_status=comp.returncode,result=comp.stdout.strip(),error=comp.stderr.strip())
 rows.append(row);(R/'measurements.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(req,'exit',p.returncode,'narrowed',len(changes[0]['narrowed']),'frame',row.get('frame_bytes'),flush=True)
(R/'measure.rc').write_text('0\n')

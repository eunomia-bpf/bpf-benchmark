from pathlib import Path
import subprocess,json,struct,sys,gzip,time
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe29/kprog');import verifier_shaping as v
base=Path('/workspaces/kprog-raw/atetframe29/measure');scratch=Path('/var/tmp/kprog-tmp/atetframe29');rows=[]
for req in ('BZEDvA','JJoagQ'):
 t=time.time();documents=gzip.decompress((Path('/workspaces/kprog-raw/atetframe26/mir')/(req+'.mir.gz')).read_bytes()).decode().split('\n---\n');changes=[]
 for i,doc in enumerate(documents):
  if 'body:             |' not in doc:continue
  doc,byte=v.recompute_frame_bytes(doc);print(req,'bytes',byte,flush=True)
  doc,rec=v.recompute_frame_values(doc);changes.append(dict(document=i,bytes=byte,recomputed=rec));doc,reused=v.reuse_frame_storage(doc);documents[i],layout=v.prefer_loop_exit_fallthrough(doc)
 shaped=scratch/(req+'.candidate.mir');shaped.write_text(v.compact_mir_debug('\n---\n'.join(documents)))
 (base/(req+'.transforms.json')).write_text(json.dumps(changes))
 obj=base/(req+'.bpf.o');log=base/(req+'.llc.log')
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(shaped),'-o',str(obj)]
 with log.open('w') as out:r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=out)
 row=dict(request=req,exit_status=r.returncode,changes=changes,B=str(obj),seconds=round(time.time()-t))
 if not r.returncode:
  with obj.open('rb') as f:
   e=ELFFile(f);ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
  row.update(frame_bytes=max([-o for c,r,o,m in ins if (c&7==1 and r>>4==10 or c&7 in (2,3) and r&15==10)]+[0]),instructions=len(ins))
 rows.append(row);(base/'measurements.json').write_text(json.dumps(rows,indent=2)+'\n');print(req,'exit',r.returncode,'frame',row.get('frame_bytes'),'seconds',row['seconds'],flush=True)

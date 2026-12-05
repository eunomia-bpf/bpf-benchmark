from pathlib import Path
import subprocess,json,struct,sys,time
from elftools.elf.elffile import ELFFile
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe28/kprog');import verifier_shaping as v
base=Path('/workspaces/kprog-raw/atetframe28/measure-bytes');base.mkdir(exist_ok=True);scratch=Path('/var/tmp/kprog-tmp/atetframe28');rows=[]
for p in sorted((scratch/'mir').glob('*.mir')):
 documents=p.read_text().split('\n---\n');changes=[]
 for i,doc in enumerate(documents):
  if 'body:             |' not in doc:continue
  doc,rec=v.recompute_frame_values(doc);changes.append(dict(document=i,recomputed=rec));doc,reused=v.reuse_frame_storage(doc);documents[i],layout=v.prefer_loop_exit_fallthrough(doc)
 shaped=scratch/(p.stem+'.candidate.mir');shaped.write_text(v.compact_mir_debug('\n---\n'.join(documents)))
 (base/(p.stem+'.transforms.json')).write_text(json.dumps(changes))
 obj=base/(p.stem+'.bpf.o');log=base/(p.stem+'.llc.log')
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(shaped),'-o',str(obj)]
 with log.open('w') as out:r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=out)
 row=dict(request=p.stem,exit_status=r.returncode,changes=changes,B=str(obj))
 if not r.returncode:
  with obj.open('rb') as f:
   e=ELFFile(f);ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
  row.update(frame_bytes=max([-o for c,r,o,m in ins if (c&7==1 and r>>4==10 or c&7 in (2,3) and r&15==10)]+[0]),instructions=len(ins))
 rows.append(row);(base/'measurements.json').write_text(json.dumps(rows,indent=2)+'\n');print(p.stem,'exit',r.returncode,'frame',row.get('frame_bytes'),'changes',changes,flush=True)

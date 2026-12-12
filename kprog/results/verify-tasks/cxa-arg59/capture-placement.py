import datetime,gzip,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg57');raw=Path('/workspaces/kprog-raw/cxa-arg57');scratch=Path('/var/tmp/kprog-tmp/cxa-arg57/mir')
sys.path[:0]=[str(work/'kprog'),str(work/'kprog/arm64/micro-prog')]
import verifier_shaping as s
from arm64_frame_layout import compact_large_frame,compact_arm64_mir_locations,frame_measurement_mir
key='arm64_qemu_corpus_19700101_000003_665543-post-7Jk1zZ';source=scratch/'argument.bpf.c';before=source.with_suffix('.before.mir');shaped=source.with_suffix('.ordered.mir');changes=[]
if not before.exists():
 with gzip.open(Path('/workspaces/kprog-raw/cxa-arg51/compiler-captures')/key/'trusted_arm64.bpf.before.mir.gz','rb')as f,before.open('wb')as out:shutil.copyfileobj(f,out)
# The cached input's own frame exceeds 512 bytes and selects the same
# compaction branch, which starts from before rather than shaped.
shutil.copyfile(before, shaped)
command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295']
def tool(args,output):
 started=time.monotonic()
 (raw/'diagnostic-graph-stage.json').write_text(json.dumps(dict(status='compiling frame',input=str(args[-3]),time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
 with(raw/'mir-graph-commands.log').open('a')as log:
  log.write(json.dumps([str(x)for x in args])+'\n');log.flush();subprocess.run([str(x)for x in args],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
 (raw/'diagnostic-graph-stage.json').write_text(json.dumps(dict(status='frame compile complete',seconds=time.monotonic()-started,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
import frame_webs
base_place=frame_webs.place_frame_webs
counter=0
def capture(webs,neighbors):
 global counter
 counter+=1
 result=base_place(webs,neighbors)
 path=raw/('placement-graph-'+str(counter)+'.json')
 path.write_text(json.dumps(dict(webs=webs,neighbors=[sorted(neighbors[i])for i in range(len(webs))],extent=result[0],positions=result[1],source_commit='9f1af90001'))+'\n')
 print('graph',counter,'webs',len(webs),'extent',result[0],flush=True)
 return result
frame_webs.place_frame_webs=capture
compact_large_frame(source,before,shaped,command,tool,changes)
print('placement graph capture complete',flush=True)

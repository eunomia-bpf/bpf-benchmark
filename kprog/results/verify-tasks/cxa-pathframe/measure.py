import csv,json,re,subprocess,sys
from pathlib import Path
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-pathloop')
sys.path[:0]=[str(work/'kprog'),str(work/'kprog/arm64/micro-prog')]
from arm64_frame_layout import frame_measurement_mir
raw=Path('/workspaces/kprog-raw/cxa-pathframe'); scratch=Path('/var/tmp/kprog-tmp/cxa-pathframe')
records=[]
for row in csv.reader(Path('/workspaces/kprog-raw/cxa-pathloop/requests.tsv').open(),delimiter='\t'):
 key=row[0]+'-'+row[2]
 source=Path('/var/tmp/kprog-tmp/cxa-pathloop/generation/retained')/key/'trusted_arm64.bpf.ordered.mir'
 inp=scratch/'input.mir';out=scratch/'frame.mir'
 inp.write_text(frame_measurement_mir(source.read_text()))
 with (raw/(row[2]+'.log')).open('w') as f:
  subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(inp),'-o',str(out)],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
 functions={}
 for doc in out.read_text().split('\n---\n'):
  size=re.search(r'^  stackSize: +(\d+)$',doc,re.M);name=re.search(r'^name: +(\S+)',doc,re.M)
  if size and name:
   calls=set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)',doc.split('body:             |',1)[-1]));functions[name[1].strip('"')]=(int(size[1]),calls)
 def depth(name,path=frozenset()):
  if name in path:raise ValueError('recursive frame graph')
  size,calls=functions[name]
  return ((size+31)//32)*32+max((depth(c,path|{name}) for c in calls if c in functions),default=0)
 art=json.loads((Path('/workspaces/kprog-raw/cxa-pathloop/gen')/key/'artifacts.json').read_text())
 result=dict(request=key,sizes={n:s for n,(s,c) in functions.items()},combined_bytes=depth(art['simulator_program']))
 records.append(result);(raw/'frames.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(result),flush=True)
 inp.unlink();out.unlink()

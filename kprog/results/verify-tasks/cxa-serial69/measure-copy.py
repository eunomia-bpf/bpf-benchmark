"""Measure the generated counted-copy call-chain frame."""
import json,re,subprocess,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/cxa-count15');S=Path('/var/tmp/kprog-tmp/cxa-count15-copy');W=Path('/var/tmp/kprog-worktrees/kprog-cxa-ret66')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64/micro-prog')]
from arm64_frame_layout import frame_measurement_mir
row=(R/'copy-next.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];d=R/'gen-copy-next'/key
info=json.loads((d/'gen.json').read_text())
if info['status']!='generated':
 (R/'copy-frame-result.json').write_text(json.dumps(dict(status=info['status'],source_commit=info['source_commit']),indent=2)+'\n');raise SystemExit(0)
retained=S/'cache'/key/'trusted_arm64.bpf.ordered.mir';inp=S/'measurement.mir';out=S/'frame.mir';inp.write_text(frame_measurement_mir(retained.read_text()))
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(inp),'-o',str(out)]
with (R/'copy-frame.log').open('w') as log:subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
functions={}
for doc in out.read_text().split('\n---\n'):
 size=re.search(r'^  stackSize: +(\d+)$',doc,re.M);name=re.search(r'^name: +(\S+)',doc,re.M)
 if size and name:functions[name[1].strip('"')]=(int(size[1]),set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)',doc.split('body:             |',1)[-1])))
def depth(name,seen=frozenset()):
 if name in seen:raise ValueError('recursive frame graph')
 size,calls=functions[name];return ((size+31)//32)*32+max((depth(c,seen|{name}) for c in calls if c in functions),default=0)
art=json.loads((d/'artifacts.json').read_text());result=dict(request=key,source_commit=info['source_commit'],sizes=[f[0] for f in functions.values()],combined_bytes=depth(art['simulator_program']))
(R/'copy-frame-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

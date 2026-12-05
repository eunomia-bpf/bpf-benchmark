from pathlib import Path
import gzip,shutil,subprocess,re,json,datetime
r=Path('/workspaces/kprog-raw/xframe68');s=Path('/var/tmp/kprog-tmp/xframe68/layout');s.mkdir(parents=True,exist_ok=True)
p=next(Path('/workspaces/kprog-raw/xframe67/mir').glob('*/*.packed.mir.gz'))
with gzip.open(p,'rb') as src,(s/'input.mir').open('wb') as dst:shutil.copyfileobj(src,dst)
cmd=['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(s/'input.mir'),'-o',str(s/'layout.mir')]
with (r/'layout-compiler.log').open('w') as log:q=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
(r/'layout.exit').write_text(str(q.returncode)+'\n')
if q.returncode:raise SystemExit(q.returncode)
text=(s/'layout.mir').read_text();cells=[]
for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: ([\w-]+), offset: (-?\d+), size: (\d+), alignment: (\d+),',text,re.M):
 cells.append(dict(slot=int(m[1]),kind=m[2],offset=int(m[3]),size=int(m[4]),alignment=int(m[5])))
(r/'allocated-cells.json').write_text(json.dumps(cells,indent=2)+'\n')
(r/'layout-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
shutil.rmtree(s)
(r/'layout.finished').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')

from pathlib import Path
import json,time,subprocess,shutil,os
R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';ROOT=Path('/workspaces/repository')
while not (P/'generate.rc').exists():time.sleep(30)
rows=[]
for line in (P/'requests.tsv').read_text().splitlines():
 f=line.split('\t');k=f[0]+'-'+f[2];d=P/'gen'/k;p=d/'gen.json'
 if p.exists() and json.loads(p.read_text())['status']=='error':
  target=R/'failed-generation'/k;target.parent.mkdir(exist_ok=True)
  assert not target.exists();shutil.move(str(d),str(target));rows.append(line)
(R/'retry.tsv').write_text('\n'.join(rows)+('\n' if rows else ''))
if rows:
 env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin',PYTHONDONTWRITEBYTECODE='1')
 with (R/'retry-generation.log').open('w') as f:
  p=subprocess.Popen(['taskset','-c','8-19','python3',str(ROOT/'kprog/verify/gen.py'),str(R/'retry.tsv'),str(P/'gen'),'/var/tmp/kprog-tmp/acensus23-retry','1'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT);(R/'retry-generation.pid').write_text(str(p.pid)+'\n');rc=p.wait()
 (R/'retry.rc').write_text(str(rc)+'\n')
(R/'retry.done').write_text('complete\n')

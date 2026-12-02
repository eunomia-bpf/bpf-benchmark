"""Check each completed B once while the host generation batch runs."""
import concurrent.futures,json,os,subprocess,time
from pathlib import Path
D=Path('/workspaces/kprog-raw/verify-fix-min-20261202')
rows=[s.split('\t') for s in (D/'requests-all-vfmin4.tsv').read_text().splitlines()]
out=D/'verdicts-vfmin4';out.mkdir(exist_ok=True)
batch=0
while True:
    ready=[];done=0
    for r in rows:
        key=r[0]+'-'+r[2];g=D/'gen-vfmin4'/key/'gen.json'
        if (out/(key+'.json')).is_file():done+=1;continue
        if g.is_file():
            if json.loads(g.read_text())['status']=='generated':ready.append(r)
            else:done+=1
    if done==len(rows):break
    if ready:
        def check(slot):
            part=ready
            if not part:return
            req=D/f'vfmin4-check-{batch}-{slot}.tsv'
            req.write_text(''.join('\t'.join(r)+'\n' for r in part))
            env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',CPUS=str(15),VCPUS='1',MEM='2G')
            with (D/f'vfmin4-check-{batch}-{slot}.log').open('w') as log:
                p=subprocess.run(['sh','kprog/verify/run_guest.sh','1',str(D/'gen-vfmin4'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
            if p.returncode:raise RuntimeError(f'guest batch {batch}/{slot} rc={p.returncode}')
        with concurrent.futures.ThreadPoolExecutor(1) as pool:list(pool.map(check,range(1)))
        print('checked',len(ready),'previous',done,flush=True)
        batch+=1
    else:time.sleep(15)
print('finished',done,flush=True)

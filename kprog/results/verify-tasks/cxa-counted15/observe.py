import csv, hashlib, json, os, subprocess, sys, time, shutil
from pathlib import Path
base=Path('/workspaces/kprog-raw/cxa-counted15')
root=Path('/workspaces/repository')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context, load_inputs, add, INDEX
rows=[]
control_keys=set()
for name in ('requests.tsv','controls.tsv'):
    batch=list(csv.reader((base/name).open(),delimiter='\t'))
    rows.extend(batch)
    if name=='controls.tsv': control_keys.update(r[0]+'-'+r[2] for r in batch)
req=base/'all.tsv'
req.write_text(''.join('\t'.join(r)+'\n' for r in rows))
(base/'inner').mkdir(exist_ok=True)
for row in rows:
    key=row[0]+'-'+row[2]
    saved=Path('/workspaces/kprog-raw/amapadds2/inner')/(key+'.json')
    if saved.exists(): shutil.copyfile(saved,base/'inner'/saved.name)
subprocess.run([sys.executable,str(root/'kprog/verify/inner_shapes.py'),str(base/'controls.tsv'),str(base/'inner')],check=True)
verify=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
digest=hashlib.sha256(verify.read_bytes()).hexdigest()
index=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py')
env=dict(os.environ)
def serial_busy():
    for entry in Path('/proc').iterdir():
        if not entry.name.isdecimal(): continue
        try: argv=(entry/'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError,PermissionError,ProcessLookupError): continue
        if argv and (b'qemu-system-aarch64' in argv[0] or (entry.name=='299100' and any(b'finish-priority72.py' in a for a in argv))): return True
    return False
while serial_busy(): time.sleep(10)
selected=[]
observations=[]
for row in rows:
    key=row[0]+'-'+row[2]; generated=base/'gen'/key
    status=json.loads((generated/'gen.json').read_text())
    if status['status']!='generated':
        print(key,status['status'],flush=True); continue
    art=json.loads((generated/'artifacts.json').read_text())
    shapes=base/'inner'/(key+'.json')
    context=request_context(row,art,digest,json.loads(shapes.read_text()) if shapes.exists() else {})
    context['kernel_release']='7.0.0-rc2+'
    context_path=base/(key+'.context.json')
    context_path.write_text(json.dumps(context,indent=2)+'\n')
    obj=generated/'trusted_arm64.bpf.o'
    if key in control_keys:
        prior=subprocess.run([sys.executable,str(index),'lookup',str(obj),str(context_path)],capture_output=True,text=True)
        if prior.returncode==0:
            with (base/'retained-controls.jsonl').open('a') as stream: stream.write(prior.stdout)
            print(key,'retained control',flush=True); continue
        if prior.returncode not in (0,1): raise SystemExit(prior.stdout+prior.stderr)
    claimed=subprocess.run([sys.executable,str(index),'claim',str(obj),str(context_path),'cxa-counted15'],env=env,capture_output=True,text=True)
    with (base/'claims.log').open('a') as stream: stream.write(claimed.stdout+claimed.stderr)
    if claimed.returncode==1: selected.append(row)
    elif claimed.returncode in (0,3):
        print(key,'retained' if claimed.returncode==0 else 'busy',flush=True)
        if claimed.returncode==0:
            retained=json.loads(claimed.stdout)
            observations.append((row,context,retained['verdict'],retained['log']))
    else: raise SystemExit(claimed.stdout+claimed.stderr)
load=base/'load.tsv';load.write_text(''.join('\t'.join(r)+'\n' for r in selected))
if selected:
    runenv=dict(os.environ,REQ=str(load),INNER=str(base/'inner'),CPUS='8-11',VCPUS='1',MEM='16G')
    with (base/'guest.log').open('w') as log:
        run=subprocess.run([str(root/'kprog/verify/run_guest_arm64.sh'),'1',str(base/'gen'),str(base/'verdicts-linux-7.0-rc2')],env=runenv,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    print('guest exit',run.returncode,flush=True)
    for row in selected:
        key=row[0]+'-'+row[2];out=base/'verdicts-linux-7.0-rc2'
        verdict_path=out/(key+'.json')
        if not verdict_path.exists(): print(key,'no verdict',flush=True); continue
        verdict=json.loads(verdict_path.read_text())
        subprocess.run([sys.executable,str(index),'add',str(base/'gen'/key/'trusted_arm64.bpf.o'),str(base/(key+'.context.json')),verdict['status'],str(out/(key+'.log.gz')),'cxa-counted15'],env=env,check=True)
        context=json.loads((base/(key+'.context.json')).read_text())
        observations.append((row,context,verdict['status'],str(out/(key+'.log.gz'))))
        print(key,verdict['status'],flush=True)

accepted=[item for item in observations if item[2]=='accepted' and item[0][2] in {'post-5sOQk2','post-Z9ztjU'}]
worktree=Path('/var/tmp/kprog-worktrees/kprog-cxa-counted15')
if accepted and worktree.exists():
    with (base/'land.log').open('w') as stream:
        landed=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-counted15'],stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT)
    if landed.returncode==0:
        head=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
        (base/'landing.json').write_text(json.dumps(dict(commit=head))+'\n')
        cohort=list(csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(),delimiter='\t'))
        recorded=list(csv.DictReader(INDEX.open(),delimiter='\t'))
        harvested=[]
        for row,context,status,log in accepted:
            key=row[0]+'-'+row[2]
            directory=base/'gen'/key
            artifact=json.loads((directory/'artifacts.json').read_text())
            for twin in cohort:
                if twin[3]!=row[3] or Path(twin[4]).read_bytes()!=Path(row[4]).read_bytes() or Path(twin[5]).read_bytes()!=Path(row[5]).read_bytes(): continue
                twin_key=twin[0]+'-'+twin[2]
                previous=[entry for entry in recorded if entry['request']==twin_key]
                if not previous: continue
                reference=json.loads(previous[-1]['context'])
                candidate=request_context(twin,artifact,context['verify_b_sha256'],reference['inner_shapes'],context['globals'])
                if load_inputs(candidate)!=load_inputs(context): continue
                observation=add(directory/'trusted_arm64.bpf.o',candidate,'accepted',log,'cxa-counted15')
                harvested.append(dict(request=twin_key,record=observation))
        (base/'harvest.json').write_text(json.dumps(dict(landed_commit=head,records=harvested),indent=2)+'\n')
        print('landed',head,'harvested',len(harvested),flush=True)
    else:
        print('landing needs continuation',landed.returncode,flush=True)
elif accepted:
    print('acceptance retained; recreate saved candidate for landing',flush=True)

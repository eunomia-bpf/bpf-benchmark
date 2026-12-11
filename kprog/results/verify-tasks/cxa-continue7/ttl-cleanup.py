import datetime,json,subprocess,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-counted4');entries=[]
for name in ['cxa-counted4','cxa-spill5']:
    work=Path('/var/tmp/kprog-worktrees/kprog-'+name)
    if not work.exists():continue
    directory=Path(subprocess.check_output(['git','-C',str(work),'rev-parse','--git-dir'],text=True).strip())
    born=(directory/'commondir').stat().st_mtime
    entries.append(dict(task=name,worktree=str(work),registration=str(directory),born=born,cleanup_at=born+10200,status='scheduled'))
state=raw/'ttl-cleanup.json'
def save():state.write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),worktrees=entries),indent=2))
save()
for entry in sorted(entries,key=lambda x:x['cleanup_at']):
    while time.time()<entry['cleanup_at']:time.sleep(min(30,entry['cleanup_at']-time.time()))
    marker=Path(entry['registration'])/'commondir'
    if not Path(entry['worktree']).exists()or not marker.exists()or marker.stat().st_mtime!=entry['born']:
        entry['status']='original registration already removed';save();continue
    with(raw/(entry['task']+'.ttl-drop.log')).open('w')as log:
        rc=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop',entry['task']],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
    entry['status']='saved and dropped'if rc==0 else'drop failed';entry['exit']=rc;save()
    if rc:raise SystemExit(rc)

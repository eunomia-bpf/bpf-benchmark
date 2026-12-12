"""Complete the named serial generation and preserve compiler evidence."""
import datetime, importlib.util, json, shutil, subprocess, time
from pathlib import Path
RAW=Path('/workspaces/kprog-raw/cxa-argindex')
SCRATCH=Path('/var/tmp/kprog-tmp/cxa-argindex/gen')
WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-argindex')
seen={}
def active(pid):
    try:return (Path('/proc')/str(pid)/'stat').read_text().split()[2]!='Z'
    except FileNotFoundError:return False
def capture():
    for source in SCRATCH.glob('*/cache/.build-*/generated/*.mir'):
        if source.name not in ('trusted_arm64.bpf.before.mir','trusted_arm64.bpf.ordered.mir'):continue
        try:
            stat=source.stat();signature=(stat.st_size,stat.st_mtime_ns)
            if seen.get(str(source))==signature:continue
            target=SCRATCH/'retained'/source.relative_to(SCRATCH).parts[0]/source.name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target);seen[str(source)]=signature
        except FileNotFoundError:continue
pid=int((RAW/'generation.pid').read_text())
while active(pid):capture();time.sleep(.5)
with (RAW/'generation-next.log').open('w') as output:
    process=subprocess.Popen(['bash',str(RAW/'generate-next.sh')],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT)
    (RAW/'generation-next.pid').write_text(str(process.pid)+'\n')
    while process.poll() is None:capture();time.sleep(.5)
capture()
spec=importlib.util.spec_from_file_location('arm64_frame_observation','/workspaces/kprog-raw/cxa-loop76/finish.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.RAW=RAW;module.OUT=RAW;module.WORK=WORK;module.SCRATCH=SCRATCH
import csv
rows=[]
for name in ('requests.tsv','next-requests.tsv'):rows.extend(csv.reader((RAW/name).open(),delimiter='\t'))
for row in rows:
    path=RAW/'gen'/(row[0]+'-'+row[2])/'gen.json'
    if path.exists() and json.loads(path.read_text())['status']=='generated':module.frames(row)
(RAW/'generation-complete.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),next_returncode=process.returncode))+'\n')
# The complete source delta and committed producer identity are persistent.
with (RAW/'worktree-drop.log').open('w') as output:
    subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','cxa-argindex'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,check=True)

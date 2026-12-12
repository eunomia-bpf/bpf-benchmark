"""Complete the named serial generation and preserve compiler evidence."""
import datetime, gzip, importlib.util, json, shutil, subprocess, time
from pathlib import Path
RAW=Path('/workspaces/kprog-raw/cxa-argindex')
SCRATCH=Path('/var/tmp/kprog-tmp/cxa-argindex/gen')
WORK=Path('/var/tmp/kprog-worktrees/kprog-cxa-argindex')
seen={}
def active(pid):
    try:return (Path('/proc')/str(pid)/'stat').read_text().split()[2]!='Z'
    except FileNotFoundError:return False
def capture():
    sources = list(SCRATCH.glob('*/cache/.build-*/generated/*.mir')) + list(SCRATCH.glob('*/cache/.build-*/generated/commands.jsonl')) + list(SCRATCH.glob('*/cache/.build-*/generation.log'))
    for source in sources:
        if source.name not in ('trusted_arm64.bpf.before.mir','trusted_arm64.bpf.ordered.mir','commands.jsonl','generation.log'):continue
        try:
            stat=source.stat();signature=(stat.st_size,stat.st_mtime_ns)
            if seen.get(str(source))==signature:continue
            if source.suffix == '.mir':target=SCRATCH/'retained'/source.relative_to(SCRATCH).parts[0]/source.name
            else:target=RAW/'compiler-logs'/source.relative_to(SCRATCH).parts[0]/source.name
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
failures=[]
for row in rows:
    path=RAW/'gen'/(row[0]+'-'+row[2])/'gen.json'
    if path.exists() and json.loads(path.read_text())['status']=='generated':
        try:module.frames(row)
        except Exception as error:
            failures.append(dict(request=row[0]+'-'+row[2],error=repr(error)))
(RAW/'generation-complete.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),next_returncode=process.returncode,frame_failures=failures))+'\n')
# The complete source delta and committed producer identity are persistent.
with (RAW/'worktree-drop.log').open('w') as output:
    subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','cxa-argindex'],stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,check=True)

# Preserve MIR needed for the next source correction before removing products.
for source in (SCRATCH/'retained').glob('*/*.mir'):
    target=RAW/'compiler-captures'/source.parent.name/(source.name+'.gz')
    target.parent.mkdir(parents=True,exist_ok=True)
    with source.open('rb') as inp,gzip.open(target,'wb',compresslevel=3) as out:shutil.copyfileobj(inp,out)
products=[p for p in SCRATCH.parent.rglob('*') if p.is_file() and not p.is_symlink()]
cleanup=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),path=str(SCRATCH.parent),files=len(products),bytes=sum(p.stat().st_size for p in products),retained_compiler_captures=str(RAW/'compiler-captures'))
(RAW/'scratch-cleanup-final.json').write_text(json.dumps(cleanup,indent=2)+'\n')
shutil.rmtree(SCRATCH.parent)
ROOT=Path('/workspaces/repository');receipt=ROOT/'kprog/results/verify-tasks/cxa-argindex';receipt.mkdir(parents=True,exist_ok=True)
for source in (RAW/'gen').glob('*/gen.json'):
    target=receipt/'generations'/source.parent.name
    target.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target/'gen.json')
    for name in ('artifacts.json','cache.json','generation.log'):
        if (source.parent/name).exists():shutil.copyfile(source.parent/name,target/name)
for source in list(RAW.glob('*.frame.json'))+[RAW/'generation-complete.json',RAW/'scratch-cleanup-final.json',RAW/'worktree-drop.log']:
    shutil.copyfile(source,receipt/source.name)
with (ROOT/'kprog/docs/cleanup-log.md').open('a') as out:
    out.write('\n- '+cleanup['time']+' cxa-argindex: removed completed generation and frame-measurement products under '+str(SCRATCH.parent)+' after preserving before/ordered MIR in '+str(RAW/'compiler-captures')+'. Exact inventory: kprog/results/verify-tasks/cxa-argindex/scratch-cleanup-final.json. Compiler and verification logs remain persistent.\n')
with (receipt/'result.md').open('a') as out:
    out.write('\nSerial generation completed at '+cleanup['time']+'. Per-request outcomes are in generations/*/gen.json and frame measurements are adjacent JSON files. The complete source is saved, its worktree is dropped, and completed scratch is removed. First observations continue through the existing serial sequence.\n')
(RAW/'completion-message.txt').write_text('Record completed AArch64 serial generation and frame measurements\n')
paths=['kprog/docs/cleanup-log.md']+[str(p.relative_to(ROOT)) for p in sorted(receipt.rglob('*')) if p.is_file()]
subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','cxa-argindex',str(RAW/'completion-message.txt'),*paths],stdin=subprocess.DEVNULL,check=True)
if failures:raise RuntimeError('Frame measurement failures: '+json.dumps(failures))

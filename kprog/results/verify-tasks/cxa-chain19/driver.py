import csv,datetime,gzip,json,os,pathlib,shutil,subprocess,time
raw=pathlib.Path('/workspaces/kprog-raw/cxa-frame17/word-full')
pilot=raw.parent/'word-root-frame.json'
work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-frame17')
state=raw/'generation-state.json'
candidate=json.loads((raw/'candidate.json').read_text())['candidate']
def record(**values):
 state.write_text(json.dumps(dict(workers=1,candidate=candidate,tag_word_stride=4,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**values),indent=2)+'\n')
def pilot_active():
 try:return b'/workspaces/kprog-raw/cxa-frame17/word-trial.py' in pathlib.Path('/proc/70677/cmdline').read_bytes()
 except FileNotFoundError:return False
record(status='queued',after=str(pilot))
while not pilot.exists() or pilot_active():
 if not pilot.exists() and not pilot_active():record(status='pilot-error',reason='pilot ended without a frame result');raise SystemExit(1)
 time.sleep(5)
measurement=json.loads(pilot.read_text())
if measurement.get('exit')!=0:record(status='pilot-error',measurement=measurement);raise SystemExit(1)
# Retain the completed measurement before removing its rebuildable products.
archive=raw.parent/'word-captures';archive.mkdir(exist_ok=True)
scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-frame17/word-trial');removed=[]
for name in ['trial.ordered.mir','frame.mir']:
 source=scratch/name
 if source.exists():
  target=archive/(name+'.gz')
  with source.open('rb')as src,gzip.open(target,'xb',compresslevel=3)as dst:shutil.copyfileobj(src,dst)
  removed.append(dict(path=str(source),bytes=source.stat().st_size,archive=str(target)));source.unlink()
if scratch.exists():scratch.rmdir()
(raw.parent/'word-cleanup.json').write_text(json.dumps(dict(removed=removed,bytes=sum(x['bytes']for x in removed)),indent=2)+'\n')
sizes=measurement.get('stack_sizes',[])
if not sizes or max(sizes)>512:record(status='compaction-needed',measurement=measurement);raise SystemExit(0)
if not work.exists():record(status='source-unavailable',measurement=measurement);raise SystemExit(0)
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if head!=candidate:record(status='source-changed',head=head,measurement=measurement);raise SystemExit(1)
with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:
 accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
rows=[r for r in csv.reader((raw/'requests.tsv').open(),delimiter='\t')if r[0]+'-'+r[2]not in accepted]
(raw/'requests.tsv').write_text(''.join('\t'.join(r)+'\n'for r in rows))
if not rows:record(status='no-remaining-requests');raise SystemExit(0)
record(status='generating',measurement=measurement,requests=[r[0]+'-'+r[2]for r in rows])
env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'generation.log').open('x')as log:
 rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1"','generation',str(raw/'generate.py')],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
record(status='generated'if rc==0 else'generation-error',exit=rc,measurement=measurement)
if rc:raise SystemExit(rc)
# Guest execution is outside the generation memory limit and follows the
# existing filter load, so this lane has only one guest load at a time.
with(raw/'verification-driver.log').open('x')as log:
 rc=subprocess.run(['python3',str(raw/'verify.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
(raw/'driver-exit.json').write_text(json.dumps(dict(exit=rc))+'\n')
raise SystemExit(rc)

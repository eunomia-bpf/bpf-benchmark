import csv,datetime,json,os,pathlib,subprocess,time
raw=pathlib.Path('/workspaces/kprog-raw/cxa-copy23');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-event18');primary=pathlib.Path('/workspaces/kprog-raw/cxa-frame17/tag-live-once');state=raw/'generation-state.json';candidate=json.loads((raw/'candidate.json').read_text())['candidate']
def record(**values):state.write_text(json.dumps(dict(candidate=candidate,workers=1,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**values),indent=2)+'\n')
def primary_active():
 try:return str(primary/'driver.py').encode()in pathlib.Path('/proc/89389/cmdline').read_bytes()
 except FileNotFoundError:return False
record(status='queued',after=str(primary/'tag32-frames.json'))
# Both LLVM generation and its serial frame measurements finish before
# this lane starts its next generation process.
while primary_active()and not(primary/'tag32-frames.json').exists():time.sleep(5)
if not work.exists():record(status='source-saved');raise SystemExit(0)
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if head!=candidate:record(status='source-changed',head=head);raise SystemExit(1)
with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
rows=[r for r in csv.reader((raw/'requests.tsv').open(),delimiter='\t')if r[0]+'-'+r[2]not in accepted];(raw/'requests.tsv').write_text(''.join('\t'.join(r)+'\n'for r in rows))
if not rows:record(status='no-remaining-requests');raise SystemExit(0)
record(status='generating',requests=[r[0]+'-'+r[2]for r in rows]);env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'generation.log').open('x')as log:generation_rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1"','generation',str(raw/'generate.py')],env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
# Preserve per-request failures while verifying any B already produced.
record(status='generated',generation_exit=generation_rc)
with(raw/'verification-driver.log').open('x')as log:verification_rc=subprocess.run(['python3',str(raw/'verify.py')],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
rc=generation_rc or verification_rc
(raw/'driver-exit.json').write_text(json.dumps(dict(exit=rc,generation_exit=generation_rc,verification_exit=verification_rc))+'\n');raise SystemExit(rc)

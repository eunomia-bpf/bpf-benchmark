import csv,datetime,json,os,pathlib,subprocess,time
raw=pathlib.Path('/workspaces/kprog-raw/cxa-cpp26/packed');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-cpp26');state=raw/'generation-state.json';candidate=json.loads((raw/'candidate.json').read_text())['candidate']
parents=[(119247,pathlib.Path('/workspaces/kprog-raw/cxa-tagpack24')),(89389,pathlib.Path('/workspaces/kprog-raw/cxa-frame17/tag-live-once')),(110730,pathlib.Path('/workspaces/kprog-raw/cxa-copy23'))]
def active(pid,root):
 try:return str(root/'driver.py').encode()in pathlib.Path('/proc/'+str(pid)+'/cmdline').read_bytes()
 except FileNotFoundError:return False
def record(**values):state.write_text(json.dumps(dict(candidate=candidate,workers=1,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**values),indent=2)+'\n')
record(status='queued',after=[str(root/'tag32-frames.json')for _,root in parents])
for pid,root in parents:
 while active(pid,root)and not(root/'tag32-frames.json').exists():time.sleep(5)
if not work.exists():record(status='source-saved');raise SystemExit(0)
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if head!=candidate:record(status='source-changed',head=head);raise SystemExit(1)
with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
rows=[r for r in csv.reader((raw/'requests.tsv').open(),delimiter='\t')if r[0]+'-'+r[2]not in accepted];(raw/'requests.tsv').write_text(''.join('\t'.join(r)+'\n'for r in rows))
if not rows:record(status='no-remaining-requests');raise SystemExit(0)
record(status='generating',requests=[r[0]+'-'+r[2]for r in rows]);env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'generation.log').open('x')as log:generation_rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1"','generation',str(raw/'generate.py')],env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
record(status='generated',generation_exit=generation_rc)
with(raw/'verification-driver.log').open('x')as log:verification_rc=subprocess.run(['python3',str(raw/'verify.py')],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
rc=generation_rc or verification_rc
(raw/'driver-exit.json').write_text(json.dumps(dict(exit=rc,generation_exit=generation_rc,verification_exit=verification_rc))+'\n');raise SystemExit(rc)

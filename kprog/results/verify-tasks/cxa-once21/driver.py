import csv,datetime,json,os,pathlib,subprocess
raw=pathlib.Path('/workspaces/kprog-raw/cxa-frame17/tag-live-once');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-frame17');candidate=json.loads((raw/'candidate.json').read_text())['candidate'];state=raw/'generation-state.json'
def record(**values):state.write_text(json.dumps(dict(candidate=candidate,workers=1,tag_word_stride=4,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**values),indent=2)+'\n')
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if head!=candidate:record(status='source-changed',head=head);raise SystemExit(1)
with pathlib.Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
rows=[r for r in csv.reader((raw/'requests.tsv').open(),delimiter='\t')if r[0]+'-'+r[2]not in accepted];(raw/'requests.tsv').write_text(''.join('\t'.join(r)+'\n'for r in rows))
if not rows:record(status='no-remaining-requests');raise SystemExit(0)
record(status='generating',requests=[r[0]+'-'+r[2]for r in rows]);env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'generation.log').open('x')as log:rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1"','generation',str(raw/'generate.py')],env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
record(status='generated'if rc==0 else'generation-error',exit=rc)
if rc:raise SystemExit(rc)
with(raw/'verification-driver.log').open('x')as log:rc=subprocess.run(['python3',str(raw/'verify.py')],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
(raw/'driver-exit.json').write_text(json.dumps({'exit':rc})+'\n');raise SystemExit(rc)

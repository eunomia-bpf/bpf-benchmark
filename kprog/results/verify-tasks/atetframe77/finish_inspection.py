from pathlib import Path
import subprocess,time,json
raw=Path('/workspaces/kprog-raw/atetframe77')
while not (raw/'generate.rc').exists():time.sleep(2)
if (raw/'generate.rc').read_text().strip()!='0':raise SystemExit('generation failed; see generate.log')
root=Path('/var/tmp/kprog-tmp/atetframe77/captured')
if not (root/'trusted_arm64.bpf.ordered.mir').exists():raise SystemExit('ordered MIR not captured')
old='/workspaces/kprog-raw/atetframe75/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
new=str(raw/'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
with (raw/'inspection-bsame.txt').open('w') as log:
 subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old,new],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
rc=subprocess.run(['taskset','-c','8-10','python3',str(raw/'inspect_frame.py')],stdin=subprocess.DEVNULL).returncode
(raw/'inspection.rc').write_text(str(rc)+'\n')
raise SystemExit(rc)

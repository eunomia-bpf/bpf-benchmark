from pathlib import Path
import subprocess, json, tarfile, os, signal
R = Path('/workspaces/kprog-raw/aframe159')
request = 'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
out = R / 'result'
out.mkdir(exist_ok=True)
with tarfile.open(R / 'aframe159-batch-159-result.tar.gz') as archive:
    for member in archive:
        assert member.isfile() and '/' not in member.name
        (out / member.name).write_bytes(archive.extractfile(member).read())
result = json.loads((out / (request + '.json')).read_text())
assert result['status'] in ('accepted', 'refused'), result
log = out / (request + '.log.gz')
if not log.exists():
    log = out / (request + '.log')
command = ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
           'add', str(R / 'gen' / request / 'trusted_arm64.bpf.o'),
           str(R / 'context.json'), result['status'], str(log), 'aframe159']
p = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL)
(R / 'index-add.json').write_text(p.stdout)
(R / 'index-add.stderr').write_text(p.stderr)
p.check_returncode()
v = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', str(log)],
                   capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL)
(R / 'verdict-summary.txt').write_text(v.stdout)
(R / 'load-summary.json').write_text(json.dumps({'result': result, 'vlog': v.stdout}, indent=2) + '\n')
(R / 'postprocess.done').write_text('indexed; ready for instruction mapping and receipt\n')

with (R/'finalize.log').open('xb') as f:
    subprocess.run(['python3',str(R/'finalize.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)

from pathlib import Path
import subprocess,json,socket,datetime
R=Path('/workspaces/kprog-raw/atetframe277');O=Path('/workspaces/kprog-raw/atetframe273')
with socket.socket() as s:s.bind(('0.0.0.0',57277))
ip=subprocess.check_output(['hostname','-I'],text=True,stdin=subprocess.DEVNULL).split()[0]
for name in ['generate.sh','frame.py','prepare-candidate.py','load-server.py','load.py','collect.py','map-verdict.py','completion.py']:
 s=(O/name).read_text().replace('atetframe273','atetframe277').replace('57273','57277').replace('10.42.1.20',ip)
 if name=='prepare-candidate.py':s=s.replace("old=Path('/workspaces/kprog-raw/atetframe270/gen/","old=Path('/workspaces/kprog-raw/atetframe273/gen/")
 (R/name).write_text(s)
(R/'requests.tsv').write_bytes((O/'requests.tsv').read_bytes())
(R/'prior-instruction-evidence.json').write_bytes((O/'prior-instruction-evidence.json').read_bytes())
(R/'prior-vlog.txt').write_text('/workspaces/kprog-raw/atetframe270/results/atetframe270-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB15011\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=472\n')
(R/'baseline-source-evidence.json').write_text(json.dumps(json.loads((R/'diagnose.log').read_text()),indent=2)+'\n')
(R/'started-at.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
print('Scripts prepared; pod',ip,'port',57277)

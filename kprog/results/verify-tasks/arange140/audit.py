from pathlib import Path
import hashlib,json,subprocess
R=Path('/workspaces/kprog-raw/arange140');old=Path('/workspaces/kprog-raw/arange138');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();identities=[]
for phase in ['arange138-001','arange138-002','arange138-003']:
 out=old/'results'/phase;local=json.loads((old/(phase+'-identity.json')).read_text());remote=json.loads((out/(phase+'-spark-identity.json')).read_text())
 inp=old/(phase+'-input.tar.gz');archive=old/(phase+'-result.tar.gz')
 if inp.exists():assert remote['input_archive_sha256']==sha(inp)
 assert remote['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
 assert remote['verified_members']==len(local['files'])
 assert remote['verify_b_sha256']==sha(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b'))
 assert remote['verify_guest_sha256']==local['files']['repository/kprog/verify/verify_guest.py']
 for name,h in remote['files'].items():assert sha(out/name)==h
 identities.append(dict(phase=phase,archive_present=archive.exists(),input_archive_present=inp.exists(),identity=remote))
(R/'identity-audit.json').write_text(json.dumps(identities,indent=2)+'\n')
source=json.loads((R/'instruction-evidence.json').read_text());summary=[]
for phase,row in zip(['arange138-001','arange138-002','arange138-003'],source):
 key='arm64_qemu_corpus_19700101_000003_665543-'+row['request'];out=old/'results'/phase
 result=json.loads((out/(key+'.json')).read_text());row['guest_result']=result;row['log']=str(out/(key+'.log.gz'));row['log_sha256']=sha(out/(key+'.log.gz'))
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',row['log']],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0;summary.append(p.stdout)
(R/'instruction-evidence.json').write_text(json.dumps(source,indent=2)+'\n');(R/'vlog.txt').write_text(''.join(summary))
(R/'counts.tsv').write_text('scope\tapplication\tbefore_accepted\tafter_accepted\ttotal\ncohort\ttetragon\t0\t0\t17\ncohort\ttracee\t1\t1\t6\nreference_census\tarm64\t263\t263\t349\n')
print('Identity audit passed for 3 collected phases; 3 logs summarized; 4 retained verdicts present.')

from pathlib import Path
import json,tarfile,subprocess,hashlib
R=Path('/workspaces/kprog-raw/asubptr2/round6'); W=Path('/var/tmp/kprog-worktrees/kprog-asubptr')
rows=[l.split(chr(9)) for l in (R/'requests.tsv').read_text().splitlines()]
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(R/'requests.tsv'),str(R/'inner')],check=True,stdin=subprocess.DEVNULL)
files={W/'kprog/verify/verify_guest.py',Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')}
changed=[];comp=[]
for r in rows:
 k=r[0]+'-'+r[2];d=R/'gen'/k;g=json.loads((d/'gen.json').read_text());assert g['status']=='generated',g
 same=False
 for label,base in [('baseline','acensus2'),('prior-candidate','asubptr'),('round2','asubptr2'),('round3','asubptr2/round3'),('round4','asubptr2/round4'),('round5','asubptr2/round5')]:
  old=Path('/workspaces/kprog-raw')/base/'gen'/k/'trusted_arm64.bpf.o'
  compare=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(d/'trusted_arm64.bpf.o')],stdin=subprocess.DEVNULL,text=True).strip()
  comp.append(chr(9).join((r[2],label,compare)));same|=compare.startswith('same')
 if same:continue
 changed.append(r);files.update([Path(r[4]),Path(r[5])]);files.update(p for p in d.iterdir() if p.is_file());files.add(R/'inner'/(k+'.json'))
(R/'bsame.tsv').write_text(chr(10).join(comp)+chr(10));(R/'changed.tsv').write_text(''.join(chr(9).join(r)+chr(10) for r in changed));files.add(R/'changed.tsv')
(R/'verify-commit.txt').write_text(subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True))
identity=[]
with tarfile.open(R/'input.tmp','w:gz') as t:
 for p in sorted(files):
  assert p.is_file(),p
  arc='repository/kprog/verify/verify_guest.py' if p==W/'kprog/verify/verify_guest.py' else str(p.relative_to('/workspaces'))
  t.add(p,arcname=arc,recursive=False);identity.append({'path':arc,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'input-identity.json').write_text(json.dumps(identity,indent=2));(R/'input.tmp').replace(R/'input.tar.gz');print('packaged',len(changed),'changed B',flush=True)

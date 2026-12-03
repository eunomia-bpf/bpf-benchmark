from pathlib import Path
import json,hashlib,subprocess,tarfile,io,collections
R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';ROOT=Path('/workspaces/repository');state=json.loads((R/'comparisons.json').read_text());C=json.loads((R/'catalog.json').read_text());jobs=json.loads((R/'jobs.json').read_text()) if (R/'jobs.json').exists() else [];req={x.split('\t')[0]+'-'+x.split('\t')[2]:x for x in (P/'requests.tsv').read_text().splitlines()};TOOL='/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py'
def read(p):
 p=Path(p)
 return p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
sha=lambda b:hashlib.sha256(b).hexdigest()
waiting=[]
for k,s in state.items():
 if s['state']!='different':continue
 new=R/'gen'/k/'trusted_arm64.bpf.o';seen={x['old']['obj'] for x in s['comparisons']};matched=[]
 for g in C['generations'].get(k,[]):
  if g['path'] in seen:continue
  out=subprocess.check_output(['python3',TOOL,g['path'],str(new)],stdin=subprocess.DEVNULL,text=True).strip()
  if out.startswith('same '):matched.append(g['path'])
 if matched:s['state']='pending-existing-identical-B';s['unbound_identical_B']=matched;print('hold',k,matched,flush=True)
 else:waiting.append(k)
from cross import filter_waiting
waiting=filter_waiting(waiting,state,jobs)
for i in range(0,len(waiting),8):
 keys=waiting[i:i+8];phase='acensus23-%03d'%len(jobs);files={};phasepath=R/(phase+'.tsv');phasepath.write_text(''.join(req[k]+'\n' for k in keys));files[str(phasepath.relative_to('/workspaces'))]=(phasepath.read_bytes(),0o644)
 for k in keys:
  d=R/'gen'/k;s=state[k];assert json.loads((d/'gen.json').read_text())==s['generation'];assert sha((d/'trusted_arm64.bpf.o').read_bytes())==s['new_B_sha256'];art=json.loads((d/'artifacts.json').read_text());art['native_proof_object']=str(d/'trusted_arm64.proof.o');art['simulator_object']=str(d/'trusted_arm64.bpf.o');(d/'artifacts.json').write_text(json.dumps(art,indent=2)+'\n')
  for name in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:
   p=d/name;files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
  for name in req[k].split('\t')[4:6]:
   p=Path(name);files[str(p.relative_to('/workspaces'))]=(read(p),0o644)
  p=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json')
  if p.exists():files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
 for p,mode in [(ROOT/'kprog/verify/verify_guest.py',0o644),(Path('/workspaces/kprog-raw/azcopy4/bin/verify-b'),0o755)]:
  n='repository/kprog/verify/verify_guest.py' if mode==0o644 else 'kprog-raw/verify-arm64-20261202/bin/verify-b';files[n]=(p.read_bytes(),mode)
 ident=dict(phase=phase,keys=keys,verify_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),verify_guest_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify/verify_guest.py'],cwd=ROOT,text=True).strip(),verify_b_source_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify/verify_b.cpp'],cwd=ROOT,text=True).strip(),files={n:sha(v[0]) for n,v in files.items()})
 p=R/(phase+'-identity.json');p.write_text(json.dumps(ident,indent=2)+'\n');files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
 with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
  for n,(data,mode) in sorted(files.items()):m=tarfile.TarInfo(n);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
 jobs.append(dict(phase=phase,host=len(jobs)%2,keys=keys));print('packaged',phase,len(keys),flush=True)
 for k in keys:state[k]['state']='packaged';state[k]['phase']=phase
(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');(R/'comparisons.json').write_text(json.dumps(state,indent=2)+'\n')

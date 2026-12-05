from pathlib import Path
import json, tarfile, hashlib, subprocess, sys
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
R=Path('/workspaces/kprog-raw/aframe67'); W=Path('/var/tmp/kprog-worktrees/kprog-aframe58')
batch,source=sys.argv[1:3]; source=Path(source)
rows=[l.split('\t') for l in (Path('/workspaces/kprog-raw/aframe54/requests.tsv')).read_text().splitlines()]
base=Path('kprog-raw/aframe67/load'); stage=R/'transfer'/batch;stage.mkdir(parents=True,exist_ok=True); (R/'contexts').mkdir(exist_ok=True)
files={};records={};pending=[]
def data(text,dest):
 p=stage/dest;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);files[str(dest)]=p
binary=Path('/workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29');sha=hashlib.sha256(binary.read_bytes()).hexdigest()
for row in rows:
 key=row[0]+'-'+row[2];g=source/key;obj=g/'trusted_arm64.bpf.o';gen=json.loads((g/'gen.json').read_text());assert gen['status']=='generated',gen
 old=Path('/workspaces/kprog-raw/aframe64/gen-common-join')/key/'trusted_arm64.bpf.o'
 comparison=subprocess.check_output(['python3',str(vindex.BSAME),str(old),str(obj)],text=True,stdin=subprocess.DEVNULL).strip()
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json');art=json.loads((g/'artifacts.json').read_text())
 context=vindex.request_context(row,art,sha,json.loads(inner.read_text()) if inner.exists() else {});ctx=R/'contexts'/(key+'.json');ctx.write_text(json.dumps(context,indent=2)+'\n')
 r=subprocess.run(['python3',vindex.__file__,'lookup',str(obj),str(ctx)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode in [0,1,3],r.stderr
 if r.returncode==1:
  r=subprocess.run(['python3',vindex.__file__,'claim',str(obj),str(ctx),'aframe67'],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode in [0,1,3],r.stderr
 record=dict(request=row[2],app=row[1],B_object=str(obj),baseline_object=str(old),comparison=comparison,context=str(ctx),index_lookup=json.loads(r.stdout),source_commit=gen['source_commit'],verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip())
 if r.returncode==0:record.update(verdict=json.loads(r.stdout)['verdict'],result_log=json.loads(r.stdout)['log'],kind='retained-index')
 elif r.returncode==3:record.update(kind='reserved-other',reservation=json.loads(r.stdout))
 else:
  assert not comparison.startswith('same'),'same B missing retained index; inspect before load'
  pending.append(row);record.update(kind='new-B',batch=batch);dst=base/('gen-'+batch)/key
  for name in ['trusted_arm64.bpf.o','trusted_arm64.proof.o','gen.json']:files[str(dst/name)]=g/name
  art['native_proof_object']='/workspaces/'+str(dst/'trusted_arm64.proof.o');art['simulator_object']='/workspaces/'+str(dst/'trusted_arm64.bpf.o');data(json.dumps(art),dst/'artifacts.json')
  for raw in row[4:6]:files[str(Path(raw).relative_to('/workspaces'))]=Path(raw)
  if inner.exists():files[str(inner.relative_to('/workspaces'))]=inner
 records[key]=record
if pending:
 files[str(base/'verify-guest.py')]=W/'kprog/verify/verify_guest.py';files['kprog-raw/verify-arm64-20261202/bin/verify-b']=binary;data(''.join('\t'.join(row)+'\n' for row in pending),base/(batch+'.tsv'))
 with tarfile.open(R/(batch+'.tar.gz'),'w:gz',dereference=True) as t:
  for dest,src in sorted(files.items()):t.add(src,arcname=dest,recursive=False)
(R/(batch+'-manifest.json')).write_text(json.dumps(records,indent=2)+'\n');print(batch,'requests',len(records),'first loads',len(pending),flush=True)

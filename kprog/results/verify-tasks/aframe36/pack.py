from pathlib import Path
import json,tarfile,hashlib,subprocess,sys
R=Path('/workspaces/kprog-raw/aframe36');W=Path('/var/tmp/kprog-worktrees/kprog-aframe35');sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');import vindex
batch=sys.argv[1];source=R/sys.argv[2];req=R/sys.argv[3];base=Path('kprog-raw/aframe36/load');stage=R/'transfer'/batch;stage.mkdir(parents=True,exist_ok=True);(R/'contexts').mkdir(exist_ok=True)
sha=hashlib.sha256(Path('/workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29').read_bytes()).hexdigest();baselines={r['request']:r for r in json.loads((Path('/workspaces/kprog-raw/aframe32')/'baselines.json').read_text())};records={};files={};pending=[]
def data(text,dest):
 p=stage/dest;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);files[str(dest)]=p
rows=[l.split('\t') for l in req.read_text().splitlines()]
for row in rows:
 key=row[0]+'-'+row[2];g=source/key;obj=g/'trusted_arm64.bpf.o';gen=json.loads((g/'gen.json').read_text());assert gen['status']=='generated',gen
 prior=json.loads((Path('/workspaces/kprog-raw/aframe32/batch-012-manifest.json') if sys.argv[2]=='gen-recovered' else R/'recovered-manifest.json').read_text())[key]
 old=prior['B_object']
 comparison=subprocess.check_output(['python3',str(vindex.BSAME),str(old),str(obj)],text=True,stdin=subprocess.DEVNULL).strip()
 inner=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json');art=json.loads((g/'artifacts.json').read_text());context=vindex.request_context(row,art,sha,json.loads(inner.read_text()) if inner.exists() else {});ctx=R/'contexts'/(key+'.json');ctx.write_text(json.dumps(context,indent=2)+'\n')
 r=subprocess.run(['python3',vindex.__file__,'lookup',str(obj),str(ctx)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode in [0,1,3],r.stderr
 if r.returncode==1 and not comparison.startswith('same'):
  r=subprocess.run(['python3',vindex.__file__,'claim',str(obj),str(ctx),'aframe36'],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert r.returncode in [0,1,3],r.stderr
 record=dict(request=row[2],app=row[1],B_object=str(obj),baseline_object=str(old),comparison=comparison,context=str(ctx),index_lookup=json.loads(r.stdout),source_commit=gen['source_commit'])
 if r.returncode==0:record.update(verdict=json.loads(r.stdout)['verdict'],result_log=json.loads(r.stdout)['log'],kind='retained-index')
 elif r.returncode==3:
  record.update(kind='reserved-other',reservation=json.loads(r.stdout))
 elif comparison.startswith('same'):
  record.update(verdict=prior['verdict'],result_log=prior['result_log'],kind='retained-same')
 else:
  pending.append(row);record.update(kind='new-B',batch=batch);dst=base/('gen-'+batch)/key
  for name in ['trusted_arm64.bpf.o','trusted_arm64.proof.o','gen.json']:files[str(dst/name)]=g/name
  art['native_proof_object']='/workspaces/'+str(dst/'trusted_arm64.proof.o');art['simulator_object']='/workspaces/'+str(dst/'trusted_arm64.bpf.o');data(json.dumps(art),dst/'artifacts.json')
  for raw in row[4:6]:files[str(Path(raw).relative_to('/workspaces'))]=Path(raw)
  if inner.exists():files[str(inner.relative_to('/workspaces'))]=inner
 records[key]=record
if pending:
 files[str(base/'verify-guest.py')]=W/'kprog/verify/verify_guest.py';files['kprog-raw/verify-arm64-20261202/bin/verify-b']=Path('/workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29');data(''.join('\t'.join(row)+'\n' for row in pending),base/(batch+'.tsv'))
 with tarfile.open(R/(batch+'.tar.gz'),'w:gz',dereference=True) as t:
  for dest,src in sorted(files.items()):t.add(src,arcname=dest,recursive=False)
(R/(batch+'-manifest.json')).write_text(json.dumps(records,indent=2)+'\n');print(batch,'requests',len(records),'first loads',len(pending),flush=True)

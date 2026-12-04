from pathlib import Path
import json,subprocess,hashlib,sys,time
R=Path('/workspaces/kprog-raw/aframe36');O=Path('/workspaces/kprog-raw/aframe32');sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');import vindex
old=json.loads((O/'batch-012-manifest.json').read_text());rows=[l.split('\t') for l in (O/'scalar32.tsv').read_text().splitlines()];records={};sha=hashlib.sha256(Path('/workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29').read_bytes()).hexdigest();(R/'contexts').mkdir(exist_ok=True)
while len(records)<len(rows):
 for row in rows:
  key=row[0]+'-'+row[2];g=R/'gen-recovered'/key
  if key in records or not (g/'gen.json').exists():continue
  gen=json.loads((g/'gen.json').read_text())
  if gen['status']!='generated':records[key]={'status':'error',**gen};continue
  obj=g/'trusted_arm64.bpf.o';b=old[key];cmp=subprocess.check_output(['python3',str(vindex.BSAME),b['B_object'],str(obj)],text=True,stdin=subprocess.DEVNULL).strip()
  shapes=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json');ctx=vindex.request_context(row,json.loads((g/'artifacts.json').read_text()),sha,json.loads(shapes.read_text()) if shapes.exists() else {});c=R/'contexts'/(key+'.json');c.write_text(json.dumps(ctx,indent=2)+'\n')
  lookup=subprocess.run(['python3',vindex.__file__,'lookup',str(obj),str(c)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert lookup.returncode in [0,1],lookup.stderr
  r=dict(request=row[2],app=row[1],source_commit=gen['source_commit'],B_object=str(obj),baseline_object=b['B_object'],comparison=cmp,context=str(c),index_lookup=json.loads(lookup.stdout))
  if lookup.returncode==0:r.update(verdict=r['index_lookup']['verdict'],result_log=r['index_lookup']['log'],kind='retained-index')
  elif cmp.startswith('same'):r.update(verdict=b['verdict'],result_log=b['result_log'],kind='retained-same')
  else:r.update(kind='needs-first-load')
  records[key]=r;print(row[2],cmp,r['kind'],r.get('verdict','pending'),flush=True)
  (R/'recovered-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
 time.sleep(2)

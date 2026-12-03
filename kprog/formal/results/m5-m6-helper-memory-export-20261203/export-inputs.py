from pathlib import Path
import hashlib,json,subprocess,datetime
R=Path('/workspaces/repository');F=R/'kprog/formal';D=Path('/workspaces/kprog-raw/formal73')
inputs={};profiles=[]
for p in sorted((F/'build').glob('clight-*.d')):
 line=p.read_text().replace('\\\n','').splitlines()[0]
 if ':' not in line:continue
 target,names=line.split(':',1);targetPath=F/target.strip()
 if not targetPath.exists():continue
 deps=names.split()+['Makefile','external/clean/clightgen']
 if targetPath.read_text().startswith('import KProgFormal.Clight.'):
  deps+=['tools/package_clight_export.py'] if p.name!='clight-Arm64CiliumCaller.d' else ['results/m5-cilium-caller-export/package_export.py']
 rows=[]
 for name in dict.fromkeys(deps):
  path=Path(name) if name.startswith('/') else F/name
  if not path.is_file():raise FileNotFoundError(path)
  key=str(path.resolve())
  if key not in inputs:inputs[key]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
  rows.append(dict(path=key,sha256=inputs[key]['sha256'],newer_than_export=path.stat().st_mtime_ns>targetPath.stat().st_mtime_ns))
 profiles.append(dict(dependency_file=str(p.relative_to(F)),export=str(targetPath.relative_to(F)),export_sha256=hashlib.sha256(targetPath.read_bytes()).hexdigest(),inputs=rows))
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
(D/'export-inputs.json').write_text(json.dumps(dict(observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=head,profiles=profiles,unique_inputs=inputs),indent=2)+'\n')
print('profiles',len(profiles),'unique inputs',len(inputs),'inputs newer than export',sum(x['newer_than_export'] for p in profiles for x in p['inputs']))

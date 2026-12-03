from pathlib import Path
import csv,json,time,subprocess,hashlib,tarfile,io,traceback
R=Path('/workspaces/kprog-raw/acensus2/acensus22');ROOT=Path('/workspaces/repository');B=json.loads((R/'before.json').read_text());rows={r['key']:r for r in B['rows']};req={x.split('\t')[0]+'-'+x.split('\t')[2]:x for x in (R/'requests.tsv').read_text().splitlines()};state={};jobs=[]
def read(p):
 p=Path(p)
 if p.exists():return p.read_bytes()
 return subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
def sha(b):return hashlib.sha256(b).hexdigest()
def compare(k):
 d=R/'gen'/k;g=json.loads((d/'gen.json').read_text())
 if 'source_commit_end' not in g:return
 if g['status']!='generated':state[k]=dict(state='generation-error',generation=g);return
 old=rows[k];ident=B['identities'][k];paths=[Path(ident['records_dir'])/'trusted_arm64.bpf.o',R.parent/'gen'/k/'trusted_arm64.bpf.o']
 for p in paths:
  if (p.exists() or Path(str(p)+'.zst').exists()) and sha(read(p))==old['B_sha256']:break
 else:raise RuntimeError('retained B missing '+k)
 o=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(p),str(d/'trusted_arm64.bpf.o')],text=True,stdin=subprocess.DEVNULL).strip()
 if json.loads((d/'gen.json').read_text())!=g:return
 state[k]=dict(state='same' if o.startswith('same ') else 'different',comparison=o,old_B=str(p),old_B_sha256=old['B_sha256'],new_B_sha256=sha((d/'trusted_arm64.bpf.o').read_bytes()),generation=g)
 print(k,o,flush=True)
def package(keys):
 phase='acensus22-%03d'%len(jobs);files={};phasepath=R/(phase+'.tsv');phasepath.write_text(''.join(req[k]+'\n' for k in keys));files[str(phasepath.relative_to('/workspaces'))]=(phasepath.read_bytes(),0o644)
 for k in keys:
  row=req[k].split('\t');d=R/'gen'/k
  for p in d.iterdir():
   if p.is_file() and p.name in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
  for name in (row[4],row[5]):
   p=Path(name);files[str(p.relative_to('/workspaces'))]=(read(p),0o644)
  p=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json')
  if p.exists():files[str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o644)
 for p,mode in [(ROOT/'kprog/verify/verify_guest.py',0o644),(Path('/workspaces/kprog-raw/azcopy4/bin/verify-b'),0o755)]:
  name='repository/kprog/verify/verify_guest.py' if mode==0o644 else 'kprog-raw/verify-arm64-20261202/bin/verify-b';files[name]=(p.read_bytes(),mode)
 identity=dict(phase=phase,keys=keys,verify_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),verify_guest_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify/verify_guest.py'],cwd=ROOT,text=True).strip(),verify_b_source_commit=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify/verify_b.cpp'],cwd=ROOT,text=True).strip(),files={n:sha(v[0]) for n,v in files.items()})
 (R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n');files['kprog-raw/acensus2/acensus22/'+phase+'-identity.json']=((R/(phase+'-identity.json')).read_bytes(),0o644)
 with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
  for n,(data,mode) in sorted(files.items()):m=tarfile.TarInfo(n);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
 jobs.append(dict(phase=phase,host=len(jobs)%2,keys=keys));(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
 for k in keys:state[k]['state']='packaged';state[k]['phase']=phase
 print('packaged',phase,len(keys),flush=True)
while True:
 try:
  for k in B['selected']:
   if k not in state and (R/'gen'/k/'gen.json').exists():compare(k)
  waiting=[k for k,v in state.items() if v['state']=='different']
  for i in range(0,len(waiting),8):package(waiting[i:i+8])
  (R/'comparisons.json').write_text(json.dumps(state,indent=2)+'\n')
  if (R/'generate.rc').exists():break
 except Exception:traceback.print_exc()
 time.sleep(20)
(R/'schedule.done').write_text('complete\n')

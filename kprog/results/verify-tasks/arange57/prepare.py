from pathlib import Path
import json,subprocess,tarfile,io,hashlib,shutil
R=Path('/workspaces/kprog-raw/arange57');P=Path('/workspaces/kprog-raw/arange56/next');W=Path('/var/tmp/kprog-worktrees/kprog-arange51');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
shutil.copy2(P/'requests.tsv',R/'requests.tsv');shutil.copy2(P/'candidate-comparison.json',R/'candidate-comparison.json')
records=json.loads((R/'candidate-comparison.json').read_text());rows={r[0]+'-'+r[2]:r for r in (l.split('\t') for l in (R/'requests.tsv').read_text().splitlines())};jobs=[]
for host,x in enumerate(records,1):
 assert x['frame_fits']
 if x['lookup_rc']==0 or x['comparison'].startswith('same'):continue
 key=x['request'];b=P/'gen'/key/'trusted_arm64.bpf.o'
 p=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(b),x['context'],'arange57'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 x['claim_rc']=p.returncode;x['claim']=p.stdout.strip();assert p.returncode in [0,1,3],p.stdout+p.stderr
 (R/'load-records.json').write_text(json.dumps(records,indent=2)+'\n')
 if p.returncode!=1:print(key.rsplit('-',1)[1],'claim',p.returncode);continue
 phase='arange57-'+str(host).zfill(3);files={}
 def add(p,name=None):
  p=Path(p);data=p.read_bytes()
  if p.name=='artifacts.json':data=data.replace(b'/workspaces/kprog-raw/arange56/next/',b'/workspaces/kprog-raw/arange57/')
  files[name or str(p.relative_to('/workspaces'))]=(data,0o755 if p.name=='verify-b' else 0o644)
 for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(P/'gen'/key/n,'kprog-raw/arange57/gen/'+key+'/'+n)
 for n in rows[key][4:6]:add(n)
 ctx=json.loads(Path(x['context']).read_text());row=rows[key]+[str(ctx['prog_type']),str(ctx['expected_attach_type']),str(ctx['attach_btf_id'])]
 q=R/'inner'/(key+'.json');q.parent.mkdir(exist_ok=True);q.write_text(json.dumps(ctx['inner_shapes'])+'\n');add(q,'kprog-raw/verify-arm64-20261202/inner/'+key+'.json')
 q=R/(phase+'.tsv');q.write_text('\t'.join(row)+'\n');add(q);add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
 ident=dict(phase=phase,keys=[key],source_commit=x['source_commit'],files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()});ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
 with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
  for n,(data,mode) in files.items():
   m=tarfile.TarInfo(n);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
 jobs.append(dict(phase=phase,keys=[key],host=host));print(phase,key.rsplit('-',1)[1],'claimed; packaged')
(R/'jobs.json').write_text(json.dumps(jobs)+'\n');(R/'schedule.done').write_text('complete\n')

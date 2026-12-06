from pathlib import Path
import json,hashlib,subprocess,sys,shutil
R=Path('/workspaces/kprog-raw/atetframe70');OLD=Path('/workspaces/kprog-raw/atetframe66');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));from vindex import request_context
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()];run=[];reused=[]
prior={v['key']:v for v in json.loads((OLD/'load-results.json').read_text())}
source_commit=subprocess.check_output(['git','-C','/var/tmp/kprog-worktrees/kprog-atetframe70','rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()
(R/'inner').mkdir(exist_ok=True)
verify_sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
for row in rows:
 key=row[0]+'-'+row[2];short=row[2][5:];d=R/'gen'/key
 info=json.loads((d/'gen.json').read_text());assert info['status']=='generated',info
 b=d/'trusted_arm64.bpf.o';old=OLD/'gen'/key/b.name
 cp=subprocess.run(['python3',str(T/'bsame.py'),str(old),str(b)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(short+'.retained-comparison.txt')).write_text(cp.stdout+cp.stderr)
 assert cp.returncode in (0,1),(cp.returncode,cp.stderr)
 if cp.stdout.split()[:1]==['same']:
  v=dict(prior[key]);v.update(B=str(b),source_commit=source_commit,reused='bsame same');reused.append(v);print(short,'same; retained verdict',flush=True);continue
 shapes=json.loads((OLD/'inner'/(key+'.json')).read_text());shutil.copyfile(OLD/'inner'/(key+'.json'),R/'inner'/(key+'.json'))
 art=json.loads((d/'artifacts.json').read_text());context=request_context(row,art,verify_sha,shapes)
 context_path=R/(short+'.context.json');context_path.write_text(json.dumps(context)+'\n')
 claim=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(b),str(context_path),'atetframe70'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(short+'.claim.json')).write_text(claim.stdout+claim.stderr);print(short,'claim',claim.returncode,flush=True)
 if claim.returncode==1:run.append(row)
 elif claim.returncode in (0,3):
  indexed=json.loads(claim.stdout);reused.append(dict(key=key,app=row[1],entry=row[3],status=indexed.get('verdict','pending'),B=str(b),context=str(context_path),source_commit=source_commit,log=indexed.get('log'),index=indexed,reused='retained' if claim.returncode==0 else 'busy'))
 elif claim.returncode not in (0,3):raise RuntimeError(claim.stdout+claim.stderr)
(R/'load-requests.tsv').write_text(''.join('\t'.join(row)+'\n' for row in run));(R/'load-prepare.rc').write_text('0\n')

(R/'reuse-results.json').write_text(json.dumps(reused,indent=2)+'\n')
(R/'load-results.json').write_text(json.dumps(reused,indent=2)+'\n')

import csv,hashlib,importlib.util,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit144'); RAW=Path('/workspaces/kprog-raw/xtetlimit144')
TOOLS=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
spec=importlib.util.spec_from_file_location('vindex',TOOLS/'vindex.py');vi=importlib.util.module_from_spec(spec);spec.loader.exec_module(vi)
rows=list(csv.reader((RAW/'pair-requests.tsv').open(),delimiter='\t'))
if len(sys.argv)>1: rows=[row for row in rows if row[2]==sys.argv[1]]
if len(sys.argv)>1 and (RAW/('load-'+sys.argv[1]+'.exit')).is_file():
 print((RAW/('candidate-load-results-'+sys.argv[1]+'.json')).read_text());sys.exit(0)
assert all(json.loads((Path('/workspaces/kprog-raw/xtetlimit144/candidate-gen')/(row[0]+'-'+row[2])/'gen.json').read_text())['status']=='generated' for row in rows)
assert all((RAW/'inner'/(row[0]+'-'+row[2]+'.json')).is_file() for row in rows)
subprocess.run(['python3',str(RAW/'frames.py')],stdin=subprocess.DEVNULL,check=True)
frames=json.loads((RAW/'candidate-frames.json').read_text())
assert all(section['frame_bytes'] <= 512 for row in frames if row['request'] in {item[2] for item in rows} for section in row['sections'].values()), frames
identity={'candidate_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'launcher_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'guest_verify_commit':subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify/verify_guest.py'],cwd='/workspaces/repository',text=True).strip(),'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'kprog/verify/run_guest.sh',Path('/workspaces/repository/kprog/verify/verify_guest.py'),Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')]}}
(RAW/'verify-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
oldroot=Path('/workspaces/kprog-raw/xtetlimit142/candidate-gen')
results=[]
(RAW/'candidate-load-results-all.json').write_text('[]\n')
for row in rows:
 key=row[0]+'-'+row[2];short=row[2];old=str(oldroot/key/'trusted_x86.bpf.o');dst=Path('/workspaces/kprog-raw/xtetlimit144/candidate-gen')/key;b=dst/'trusted_x86.bpf.o'
 compare=subprocess.run(['python3',str(TOOLS/'bsame.py'),old,str(b)],text=True,capture_output=True,stdin=subprocess.DEVNULL)
 (RAW/(short+'-comparison.txt')).write_text(compare.stdout+compare.stderr)
 assert compare.returncode in (0,1),compare.stderr
 if compare.stdout.startswith('same '):
  results.append({'request':short,'status':'refused','action':'same-retained'});(RAW/'candidate-load-results-all.json').write_text(json.dumps(results,indent=2)+'\n');continue
 art=json.loads((dst/'artifacts.json').read_text());shape=json.loads((RAW/'inner'/(key+'.json')).read_text())
 binary_hash=identity['sha256']['/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b']
 context=vi.request_context(row,art,binary_hash,shape);cp=RAW/(short+'-context.json');cp.write_text(json.dumps(context,indent=2)+'\n')
 lookup=subprocess.run(['python3',str(TOOLS/'vindex.py'),'lookup',str(b),str(cp)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (RAW/(short+'-lookup.json')).write_text(lookup.stdout+lookup.stderr)
 claim=subprocess.run(['python3',str(TOOLS/'vindex.py'),'claim',str(b),str(cp),'xtetlimit144'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (RAW/(short+'-claim.json')).write_text(claim.stdout+claim.stderr)
 if claim.returncode==0:
  results.append({'request':short,'status':json.loads(claim.stdout)['verdict'],'action':'retained'});(RAW/'candidate-load-results-all.json').write_text(json.dumps(results,indent=2)+'\n');continue
 if claim.returncode==3:
  results.append({'request':short,'status':'busy','action':'deferred'});(RAW/'candidate-load-results-all.json').write_text(json.dumps(results,indent=2)+'\n');continue
 assert claim.returncode==1,claim.stdout+claim.stderr
 req=RAW/(short+'-request.tsv');req.write_text('\t'.join(row)+'\n');out=RAW/('candidate-load-'+short)
 env=dict(os.environ,REQ=str(req),INNER=str(RAW/'inner'),CPUS='12-15')
 with (RAW/(short+'-guest.log')).open('w') as log:
  run=subprocess.run(['bash',str(ROOT/'kprog/verify/run_guest.sh'),'1',str(Path('/workspaces/kprog-raw/xtetlimit144/candidate-gen')),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 rec=json.loads((out/(key+'.json')).read_text());status=rec['status']
 loadlog=out/(key+'.log.gz')
 add=subprocess.run(['python3',str(TOOLS/'vindex.py'),'add',str(b),str(cp),status,str(loadlog),'xtetlimit144'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (RAW/(short+'-add.json')).write_text(add.stdout+add.stderr);assert add.returncode==0,add.stdout+add.stderr
 with (RAW/(short+'-vlog.txt')).open('w') as log:
  subprocess.run(['python3',str(TOOLS/'vlog.py'),str(loadlog)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
 results.append({'request':short,'status':status,'action':'first-load','guest_exit':run.returncode,'log':str(loadlog)})
 (RAW/('candidate-load-results-'+(sys.argv[1] if len(sys.argv)>1 else 'all')+'.json')).write_text(json.dumps(results,indent=2)+'\n')
(RAW/('candidate-load-results-'+(sys.argv[1] if len(sys.argv)>1 else 'all')+'.json')).write_text(json.dumps(results,indent=2)+'\n');(RAW/('load-'+(sys.argv[1] if len(sys.argv)>1 else 'all')+'.exit')).write_text('0\n')
print(json.dumps(results))

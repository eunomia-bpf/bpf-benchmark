from pathlib import Path
import subprocess,json,hashlib,sys,shutil
R=Path('/workspaces/kprog-raw/atetframe40');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe40')
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()]
inner=R/'ext/inner';gen=R/'ext/gen';gen.mkdir(parents=True,exist_ok=True)
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(R/'requests.tsv'),str(inner)],stdin=subprocess.DEVNULL,check=True)
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');vsha=hashlib.sha256(binary.read_bytes()).hexdigest();run=[]
for row in rows:
 key=row[0]+'-'+row[2];req=row[2][5:];src=Path('/workspaces/kprog-raw/atetframe40')/(req+'.map-ext.bpf.o');prior=Path('/workspaces/kprog-raw/atetframe38/ext/gen')/key/'trusted_arm64.bpf.o'
 comp=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(prior),str(src)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(req+'.retained-comparison.txt')).write_text(comp.stdout+comp.stderr)
 if comp.stdout.split()[:1]==['same']:continue
 assert comp.returncode in (0,1),(comp.returncode,comp.stderr)
 original=Path('/workspaces/kprog-raw/atetframe40/packed/gen')/key;dst=gen/key;dst.mkdir(exist_ok=True)
 for name in ['artifacts.json','gen.json']:shutil.copyfile(original/name,dst/name)
 art=json.loads((dst/'artifacts.json').read_text());new=dst/'trusted_arm64.bpf.o';shutil.copyfile(src,new);art['simulator_object']=str(new)
 (dst/'artifacts.json').write_text(json.dumps(art))
 shapes=json.loads((inner/(key+'.json')).read_text());context=request_context(row,art,vsha,shapes);cp=R/(req+'.context.json');cp.write_text(json.dumps(context))
 claim=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','claim',str(new),str(cp),'atetframe40'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(req+'.claim.json')).write_text(claim.stdout+claim.stderr);print(row[2],'claim_exit',claim.returncode,flush=True)
 if claim.returncode==1:run.append(row)
 elif claim.returncode not in (0,3):raise RuntimeError(claim.stdout+claim.stderr)
(R/'load-requests.tsv').write_text(''.join('\t'.join(row)+'\n' for row in run))
(R/'load-prepare.rc').write_text('0\n')

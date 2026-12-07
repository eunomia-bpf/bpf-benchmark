"""Prepare one request's first indexed load after generation and frame review."""
import json,subprocess,sys,hashlib,csv
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe273');W=Path('/var/tmp/kprog-worktrees/kprog-aframe273');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T))
from vindex import request_context
row=Path('/workspaces/kprog-raw/aframe267/requests.tsv').read_text().strip().split('\t');key=row[0]+'-'+row[2];d=R/'generated-current'/key;g=json.loads((d/'gen.json').read_text());assert g['status']=='generated',g
assert g['source_content']==g['source_content_end'],'generation source changed'
b=d/'trusted_arm64.bpf.o';art=json.loads((d/'artifacts.json').read_text());shape=json.loads((R/'inner'/(key+'.json')).read_text());binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest()
frames=R/'request-frames.json';subprocess.run(['python3',str(R/'frames.py'),str(b),str(frames)],check=True,stdin=subprocess.DEVNULL);fr=json.loads(frames.read_text());assert fr['max_rounded_chain']<=512,'rounded call chain exceeds 512 B'
assert sum(x['name'].startswith('__kprog_frontend_') for x in fr['functions'])==0,'temporary frontend functions remain'
prior=[x for x in csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t') if x['request']==key]
def call(*args):return subprocess.run(['python3',str(T/args[0]),*map(str,args[1:])],capture_output=True,text=True,stdin=subprocess.DEVNULL)
if prior:
 old=max(prior,key=lambda x:x['time']);p=call('bsame.py',old['object'],b);assert p.returncode==0,p.stderr;comparison=p.stdout.strip()
 if comparison.startswith('same '):print(json.dumps(dict(mode='same-retained-B',prior=old)));sys.exit(0)
else:
 p=call('bsame.py','--digest',b);assert p.returncode==0,p.stderr;comparison='no retained B for exact request; '+p.stdout.strip()
ctx=request_context(row,art,bh,shape);cp=R/'request-context.json';cp.write_text(json.dumps(ctx,indent=2));p=call('vindex.py','claim',b,cp,'aframe273');assert p.returncode in (0,1,3),p.stdout+p.stderr
record=dict(request=key,source_commit=g['source_commit'],source_commit_end=g['source_commit_end'],comparison=comparison,context=str(cp),B=str(b),claim_rc=p.returncode,claim=p.stdout.strip(),verify_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),verify_b_sha256=bh)
(R/'load-decision.json').write_text(json.dumps(record,indent=2));print(json.dumps(dict(claim_rc=p.returncode,mode={0:'retained',1:'reserved',3:'busy'}[p.returncode])))

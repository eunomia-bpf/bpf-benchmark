import csv,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
raw=Path('/workspaces/kprog-raw/cxa-pathloop');out=Path('/workspaces/kprog-raw/cxa-pathframe')
index=list(csv.DictReader(vindex.INDEX.open(),delimiter='\t'))
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
records=[]
for row in csv.reader((raw/'requests.tsv').open(),delimiter='\t'):
 key=row[0]+'-'+row[2];d=raw/'gen'/key
 prior=[r for r in index if r['request']==key];ref=json.loads(prior[-1]['context'])
 art=json.loads((d/'artifacts.json').read_text())
 context=vindex.request_context(row,art,hashlib.sha256(binary.read_bytes()).hexdigest(),ref['inner_shapes'],ref['globals'])
 (out/(key+'.context.json')).write_text(json.dumps(context,indent=2)+'\n')
 result=vindex.lookup(d/'trusted_arm64.bpf.o',context)
 records.append(dict(request=key,lookup=result,generation=json.loads((d/'gen.json').read_text())['source_commit']))
 print(key, result.get('verdict','unseen'),flush=True)
(out/'lookups.json').write_text(json.dumps(records,indent=2)+'\n')

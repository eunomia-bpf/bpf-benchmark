from pathlib import Path
import json,hashlib,runpy,sys,collections,datetime
R=Path('/workspaces/kprog-raw/acensus2/acensus23');sys.argv=['bsame.py','--digest'];canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon'];req=json.loads((R/'all-requests.json').read_text());prior=json.loads((R/'cross-index.json').read_text());groups=collections.defaultdict(list);previous=collections.defaultdict(list)
for e in prior:previous[(e['digest'],e['context'])].append(e)
repeats=[]
for j in json.loads((R/'jobs.json').read_text()):
 for k in j['keys']:
  row=req[k];md=json.loads(Path(row[5]).read_text());p=Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(k+'.json');ct=hashlib.sha256(json.dumps(dict(prog_type=md['prog_type'],maps=md['maps'],globals=md.get('globals',{}),attach=row[7:9],inner=json.loads(p.read_text()) if p.exists() else {}),sort_keys=True).encode()).hexdigest();dg=canon(str(R/'gen'/k/'trusted_arm64.bpf.o'))[0];groups[(dg,ct)].append(k)
  if (dg,ct) in previous:repeats.append(dict(request=k,phase=j['phase'],previous=[dict(request=e['key'],log=e['log'],origin=e['origin']) for e in previous[(dg,ct)]]))
conflicts=[v for v in previous.values() if len({e['status'] for e in v})>1]
out=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),indexed_requests=len({e['key'] for e in prior}),dispatched_requests=sum(map(len,groups.values())),distinct_B_and_loader_contexts=len(groups),duplicates_in_session=[v for v in groups.values() if len(v)>1],prior_contradictory_identities=len(conflicts),prior_cross_request_redundant_loads=repeats);(R/'cross-load-audit.json').write_text(json.dumps(out,indent=2)+'\n');print('audit',out['dispatched_requests'],'dispatched',len(repeats),'prior cross-request repeats',len(out['duplicates_in_session']),'within-session repeats')

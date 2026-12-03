from pathlib import Path
import json,tarfile,hashlib
R=Path('/workspaces/kprog-raw/acensus16');P=R.parent/'acensus15'
f=json.loads((P/'fresh-identity.json').read_text());rows=[];phases=sorted({v['phase'] for v in f['per_program'].values() if v.get('phase','').startswith('acensus16')})
for phase in phases:
 inp=P/(phase+'-input.tar.gz');result=P/(phase+'-result.tar.gz')
 if not result.exists():continue
 expected={k:v for k,v in f['per_program'].items() if v['phase']==phase}
 seen=set();members=0
 with tarfile.open(inp) as t:
  for m in t:
   if not m.isfile():raise ValueError(m.name)
   h=hashlib.sha256(t.extractfile(m).read()).hexdigest();name='/workspaces/'+m.name
   if f['files'].get(name)!=h:raise ValueError('input hash mismatch '+name)
   members+=1
 with tarfile.open(result) as t:
  for m in t:
   if m.name.endswith('.json') and m.name[:-5] in expected:
    v=json.load(t.extractfile(m));assert v['key']==m.name[:-5];seen.add(v['key'])
   if m.name.endswith('-guest.log'):
    log=t.extractfile(m).read().decode(errors='replace')
    assert 'ACENSUS2_GUEST_STATUS:0' in log and 'Power down' in log
 assert set(expected)==seen,(phase,set(expected),seen)
 rows.append(dict(phase=phase,requests=len(seen),input_members=members,input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),result_sha256=hashlib.sha256(result.read_bytes()).hexdigest()))
(R/'transfer-audit.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))

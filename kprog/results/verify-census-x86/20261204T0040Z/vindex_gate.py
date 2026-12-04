from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,re
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/xcensus16')
TOOL='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
BINARY=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
def append(name,value):
 with (R/name).open('a') as f:
  f.write(json.dumps(value)+'\n');f.flush();os.fsync(f.fileno())
def context(d,reqs):
 row=reqs[d['post']].split('\t');g=Path(d['current_gen_json']).parent
 art=json.loads((g/'artifacts.json').read_text())
 shape=Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')/(d['key']+'.json')
 c=request_context(row,art,hashlib.sha256(BINARY.read_bytes()).hexdigest(),json.loads(shape.read_text()) if shape.exists() else {})
 path=R/'contexts'/(d['key']+'.json');path.parent.mkdir(exist_ok=True);path.write_text(json.dumps(c,indent=2))
 return g/'trusted_x86.bpf.o',path
def query(d,reqs):
 obj,ctx=context(d,reqs)
 p=subprocess.run(['python3',TOOL,'lookup',str(obj),str(ctx)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if p.returncode not in (0,1):raise RuntimeError(p.stderr or p.stdout)
 result=json.loads(p.stdout)
 append('vindex-lookups.jsonl',dict(post=d['post'],object=str(obj),context=str(ctx),rc=p.returncode,result=result,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 return result
def retained(d,hit):
 idx=json.loads((R/'retained-index.json').read_text())
 origins=[x for x in idx if x['verifier_log']==hit['log'] and x['source_commit'] and x['verify_commit']]
 # Actual first loads in this continuation have complete provenance in their attempt records.
 if not origins:
  for line in (R/'load-attempts.jsonl').read_text().splitlines():
   at=json.loads(line);lp=Path(at['verdict_dir'])/(at['key']+'.log.gz')
   if str(lp)==hit['log']:
    origins.append(dict(loader_json=str(lp.with_suffix('').with_suffix('.json')),verifier_log=str(lp),source_commit=at['source_commit'],verify_commit=at['verify_commit'],receipt=str(R),gen_json=str(Path(at['generation_dir'])/at['key']/'gen.json')))
 if not origins:
  obj=Path(hit['object']);gp=obj.parent/'gen.json';raw=obj.parent.parent.parent
  for name in ('verify-commit.txt','verification-commit.txt'):
   utility=raw/name
   if not gp.is_file() or not utility.is_file():continue
   g=json.loads(gp.read_text());u=utility.read_text().strip()
   if len(u)!=40 or any(c not in '0123456789abcdef' for c in u):continue
   lp=Path(hit['log']);vp=lp.with_suffix('').with_suffix('.json') if lp.suffix=='.gz' else lp.with_suffix('.json')
   if not vp.is_file():continue
   origins.append(dict(loader_json=str(vp),verifier_log=str(lp),source_commit=g['source_commit'],verify_commit=u,receipt=str(raw),gen_json=str(gp)))
   break
 if not origins:
  # Phase identity files explicitly bind the object and log to the verification utility.
  base=Path('/workspaces/repository/kprog/results/verify-tasks')/hit['task']
  for ip in sorted(base.glob('*identity.json')):
   identity=json.loads(ip.read_text())
   if not isinstance(identity,dict) or not identity.get('verify_commit'):continue
   for entry in identity.get('records',[]):
    if entry.get('B')!=hit['object'] or entry.get('log')!=hit['log']:continue
    gp=Path(hit['object']).parent/'gen.json';g=json.loads(gp.read_text());lp=Path(hit['log']);vp=lp.with_suffix('').with_suffix('.json')
    assert json.loads(vp.read_text())['status']==hit['verdict']
    assert identity['verify_b_sha256']==json.loads(hit['context'])['verify_b_sha256']
    origins.append(dict(loader_json=str(vp),verifier_log=str(lp),source_commit=g['source_commit'],verify_commit=identity['verify_commit'],receipt=str(base.relative_to('/workspaces/repository')),gen_json=str(gp),utility_evidence=str(ip.relative_to('/workspaces/repository'))))
    break
   if origins:break
 if not origins:
  readme=Path('/workspaces/repository/kprog/results/verify-tasks')/hit['task']/'README.md'
  if readme.is_file():
   text=' '.join(readme.read_text().split())
   utilities=re.findall(r'verification tool source is commit `([0-9a-f]{40})`',text)
   if len(set(utilities))==1:
    gp=Path(hit['object']).parent/'gen.json';g=json.loads(gp.read_text());lp=Path(hit['log']);vp=lp.with_suffix('').with_suffix('.json')
    assert json.loads(vp.read_text())['status']==hit['verdict']
    origins.append(dict(loader_json=str(vp),verifier_log=str(lp),source_commit=g['source_commit'],verify_commit=utilities[0],receipt=str(readme.parent.relative_to('/workspaces/repository')),gen_json=str(gp),utility_evidence=str(readme.relative_to('/workspaces/repository'))))
 if not origins:raise RuntimeError('retained hit requires source/utility provenance: '+json.dumps(hit))

 origin=origins[0]
 g=json.loads(Path(d['current_gen_json']).read_text())
 # The origin B source remains separate from the current equivalent generated B.
 rec=dict(post=d['post'],key=d['key'],object=str(Path(d['current_gen_json']).parent/'trusted_x86.bpf.o'),gen_json=d['current_gen_json'],loader_json=origin['loader_json'],verifier_log=hit['log'],status=hit['verdict'],verify_commit=origin['verify_commit'],source_commit=g['source_commit'],receipt=';'.join(sorted(set(origin['receipt'].split(';')+[str(R)]))),mtime=Path(hit['log']).stat().st_mtime,vindex_origin=hit,utility_evidence=origin.get('utility_evidence',origin['receipt']),loaded_source_commit=origin.get('loaded_source_commit',origin['source_commit']),loaded_gen_json=origin.get('loaded_gen_json',origin['gen_json']))
 append('vindex-retained.jsonl',rec)
def gate(candidates,reqs):
 selected=[];deferred=[];keys=set()
 for d in candidates:
  hit=query(d,reqs)
  if hit['match']:retained(d,hit)
  elif hit['key'] in keys:deferred.append(d)
  else:keys.add(hit['key']);selected.append(d)
 return selected,deferred
def record(ds,out,utility,reqs):
 for d in ds:
  p=out/(d['key']+'.json')
  if not p.exists():raise RuntimeError('load has no completed record: '+d['post'])
  result=json.loads(p.read_text())
  if result['status'] not in ('accepted','refused'):raise RuntimeError('load outcome: '+json.dumps(result))
  obj,ctx=context(d,reqs)
  c=json.loads(ctx.read_text())
  if result.get('resolved_globals'):
   c['globals'].update(result['resolved_globals']);ctx.write_text(json.dumps(c,indent=2))
  run=subprocess.run(['python3',TOOL,'add',str(obj),str(ctx),result['status'],str(out/(d['key']+'.log.gz')),'xcensus16'],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
  append('vindex-adds.jsonl',dict(post=d['post'],verify_commit=utility,result=json.loads(run.stdout)))
def reuse(ds,reqs):
 for d in ds:
  hit=query(d,reqs)
  if not hit['match']:raise RuntimeError('representative load did not provide deferred verdict: '+d['post'])
  retained(d,hit)

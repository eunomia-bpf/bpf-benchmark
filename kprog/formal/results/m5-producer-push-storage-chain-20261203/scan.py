from pathlib import Path
import sys,re,subprocess,os,time,json,hashlib
root=Path('/workspaces/repository/kprog/formal');os.chdir(root)
d=Path('/workspaces/repository/kprog/formal/results/m5-producer-push-storage-chain-20261203');os.sched_setaffinity(0,{16,17,18,19})
# run.py establishes the inherited overlay path and compiler resource guard.
overlay=Path('/var/tmp/kprog-tmp/formal68/lean')
state={};ordered=[]
def visit(module):
 if module in state:return
 p=root/(module.replace('.','/')+'.lean')
 if not p.exists():return
 state[module]=True
 for line in p.read_text().splitlines():
  if line.startswith('import '):
   for dep in line.split()[1:]:visit(dep)
 ordered.append((module,p))
for module in sys.argv[1:]:
 if not (root/(module.replace('.','/')+'.lean')).exists():raise FileNotFoundError(module)
 visit(module)
hashes={line.split('\t')[0]:line.split('\t')[1] for line in subprocess.check_output(['/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean','-j1','--run',str(d/'Hash.lean'),*[str(p) for _,p in ordered]],text=True).splitlines()}
cachePath=d/'direct-cache.json'
cache=json.loads(cachePath.read_text()) if cachePath.exists() else json.loads(Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/direct-cache.json').read_text())

# Successful retained compiler invocations bind the overlay artifacts to current source.
sha={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for _,p in ordered}
evidence={}
for rd in sorted((root/'results').glob('m5-*')):
 for rp in (rd/'logs').glob('*.json'):
  try: record=json.loads(rp.read_text())
  except (ValueError,OSError): continue
  if not isinstance(record,dict) or record.get('exit')!=0 or record.get('memory_cutoff'):continue
  for src,h in record.get('source_hashes',{}).items():
   rel=src.removeprefix(str(root)+'/')
   if sha.get(rel)==h:
    evidence[rel]=str(rp)
for module,p in ordered:
 rel=str(p.relative_to(root));out=overlay/p.relative_to(root).with_suffix('.olean')
 if rel in evidence and out.exists():
  cache[module]={'source_hash':hashes[str(p)],'mtime_ns':out.stat().st_mtime_ns,'size':out.stat().st_size}
(d/'scan-source-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')

for report in sorted((d/'logs').glob('topo-events-*.json')):
 data=json.loads(report.read_text())
 for event in data.get('builds',[]) if isinstance(data,dict) else []:
  if event['rc']!=0:continue
  module=event['module'];path=root/(module.replace('.','/')+'.lean')
  out=root/'.lake/build/lib/lean'/path.relative_to(root).with_suffix('.olean')
  if module not in cache and out.exists() and out.stat().st_mtime<=report.stat().st_mtime and event.get('source_hash')==hashes.get(str(path)):
   cache[module]={'source_hash':event['source_hash'],'mtime_ns':out.stat().st_mtime_ns,'size':out.stat().st_size}
stamp=time.strftime('%Y%m%dT%H%M%SZ',time.gmtime())
rebuilt=set();dirty=set();signatures={};failed=set();events=[];reused=[]
for module,p in ordered:
 out=overlay/p.relative_to(root).with_suffix('.olean')
 trace=root/'.lake/build/lib/lean'/p.relative_to(root).with_suffix('.trace');inputs=json.loads(trace.read_text()).get('inputs',[]) if trace.exists() else []
 sourceHash=next((v[1] for v in inputs if isinstance(v,list) and len(v)==2 and v[0]==str(p)),None)
 deps=[dep for line in p.read_text().splitlines() if line.startswith('import ') for dep in line.split()[1:]]
 if any(dep in failed for dep in deps):
  failed.add(module);print('BLOCKED '+module,flush=True);continue
 cached=cache.get(module,{})
 if sourceHash!=hashes[str(p)] or any(dep in dirty for dep in deps):dirty.add(module)
 fingerprint=hashlib.sha256((hashes[str(p)]+'|'+','.join(signatures.get(dep,'pinned-external:'+dep) for dep in deps)).encode()).hexdigest()
 signatures[module]=fingerprint
 contentMatch=sourceHash==hashes[str(p)] and module not in dirty
 directMatch=out.exists() and cached.get('source_hash')==hashes[str(p)] and cached.get('mtime_ns')==out.stat().st_mtime_ns and cached.get('size')==out.stat().st_size
 dependencyTimes=[]
 for dep in deps:
  artifact=overlay/(dep.replace('.','/')+'.olean')
  if artifact.exists():dependencyTimes.append(artifact.stat().st_mtime_ns)
 directMatch=directMatch and (cached.get('signature')==fingerprint or out.stat().st_mtime_ns>=max(dependencyTimes,default=0))
 if out.exists() and (contentMatch or directMatch) and not any(dep in rebuilt for dep in deps):
  cache[module]={'source_hash':hashes[str(p)],'mtime_ns':out.stat().st_mtime_ns,'size':out.stat().st_size,'signature':fingerprint}
  reused.append({'module':module,'source_hash':hashes[str(p)],'trace':str(trace),'signature':fingerprint});continue
 out.parent.mkdir(parents=True,exist_ok=True)
 if out.is_symlink():out.unlink()
 log=d/'logs'/('topo-'+stamp+'-'+module.replace('.','_')+'.log')

 attempt=0
 while True:
  suffix='' if attempt==0 else '-retry'+str(attempt)
  label='library-'+stamp+'-'+module.replace('.','_')+suffix
  log=d/'logs'/('topo-'+stamp+'-'+module.replace('.','_')+suffix+'.log')
  print('BUILD '+module+suffix,flush=True);start=time.monotonic()
  with log.open('w') as f:
   rc=subprocess.run([sys.executable,str(d/'run.py'),label,'/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean','-j2',str(p),'-o',str(out)],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT).returncode
  compilerLog=d/'logs'/(label+'.log')
  events.append({'compiler_receipt':str(d/'logs'/(label+'.json')),'compiler_log':str(compilerLog),'module':module,'rc':rc,'seconds':time.monotonic()-start,'log':str(log),'source_hash':hashes[str(p)]})
  (d/'logs'/('topo-events-'+stamp+'.json')).write_text(json.dumps({'builds':events,'reused':reused},indent=2)+'\n')
  if not rc:break
  lines=p.read_text().splitlines(True);changes=[]
  for line in sorted(set(map(int,re.findall(r'\.lean:(\d+):\d+: error\(lean.dependsOnNoncomputable\)',compilerLog.read_text())))):
   if re.match(r'(?:private |protected )?def ',lines[line-1]):
    changes.append({'line':line,'declaration':lines[line-1].strip()})
    lines[line-1]=lines[line-1].replace('def ','noncomputable def ',1)
  if not changes:break
  p.write_text(''.join(lines))
  (d/'logs'/(label+'-migration.json')).write_text(json.dumps({'module':module,'changes':changes},indent=2)+'\n')
  print('MIGRATE_NONCOMPUTABLE '+module+' '+str(len(changes)),flush=True)
  hashes[str(p)]=subprocess.check_output(['/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean','-j1','--run',str(d/'Hash.lean'),str(p)],text=True,stdin=subprocess.DEVNULL).split('\t')[1].strip()
  fingerprint=hashlib.sha256((hashes[str(p)]+'|'+','.join(signatures.get(dep,'pinned-external:'+dep) for dep in deps)).encode()).hexdigest()
  signatures[module]=fingerprint;dirty.add(module);attempt+=1

 if rc:
  print('FAIL '+module+' '+str(rc),flush=True);failed.add(module);continue
 cache[module]={'source_hash':hashes[str(p)],'mtime_ns':out.stat().st_mtime_ns,'size':out.stat().st_size,'signature':fingerprint}
 cachePath.write_text(json.dumps(cache,indent=2)+'\n')
 rebuilt.add(module)
 print('PASS '+module,flush=True)
(d/'scan-summary.json').write_text(json.dumps({'total':len(ordered),'builds':events,'reused':reused,'failed_or_blocked':sorted(failed)},indent=2)+'\n')
print('COMPLETE '+str(len(events))+' builds; '+str(len(reused))+' content-matched local dependency modules; '+str(len(failed))+' failed or blocked',flush=True)

cachePath.write_text(json.dumps(cache,indent=2)+'\n')
if failed:sys.exit(1)

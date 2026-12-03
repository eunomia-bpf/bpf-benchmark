from pathlib import Path
import json,subprocess,hashlib,shutil,time,collections
R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';TOOL='/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py'
def load(p):return json.loads(p.read_text())
known=load(R/'known.json');issues=load(R/'known-issues.json');state=load(R/'comparisons.json') if (R/'comparisons.json').exists() else {};selected=load(P/'before.json')['selected']
for k in selected:
 if k in state and state[k]['state'] in ['same','same-cross-request','different','packaged','loaded']:continue
 d=P/'gen'/k;gp=d/'gen.json'
 if not gp.exists():continue
 try:g=load(gp)
 except ValueError:continue
 if 'source_commit_end' not in g:continue
 if g.get('attempt')==1 and (g['source_commit']!=g['source_commit_end'] or g.get('source_diff','')!=g.get('source_diff_end','')):continue
 if g['status']!='generated':state[k]=dict(state='generation-error',generation=g);continue
 new=d/'trusted_arm64.bpf.o';comparisons=[];match=None
 seen=set()
 for old in sorted(known[k],key=lambda x:x['mtime'],reverse=True):
  if old['B_sha256'] in seen:continue
  seen.add(old['B_sha256'])
  result=subprocess.check_output(['python3',TOOL,old['obj'],str(new)],stdin=subprocess.DEVNULL,text=True).strip();comparisons.append(dict(old=old,comparison=result))
  if result.startswith('same '):match=old;break
 if load(gp)!=g:continue
 h=hashlib.sha256(new.read_bytes()).hexdigest()
 if match:s='same'
 elif k in issues:s='pending-latest-association'
 else:s='different'
 if s in ['same','different']:
  target=R/'gen'/k;target.mkdir(parents=True,exist_ok=True)
  for name in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:
   p=d/name
   if p.exists():shutil.copyfile(p,target/name)
  assert load(target/'gen.json')==g and hashlib.sha256((target/'trusted_arm64.bpf.o').read_bytes()).hexdigest()==h
 state[k]=dict(state=s,generation=g,new_B_sha256=h,comparisons=comparisons,retained=match or max(known[k],key=lambda x:x['mtime']),comparison=comparisons[0]['comparison'],timestamp=time.time())
 print(k.split('-post-')[-1],s,match['status'] if match else '',flush=True)
tmp=R/'comparisons.json.tmp';tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(R/'comparisons.json');print(collections.Counter(x['state'] for x in state.values()))
